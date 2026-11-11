---
date: 2026-11-11
project: agentic-streaming-videoqa
topic: OneStreamer の評価で使っているプロンプト（公式コードから）
tags: [onestreamer, prompt, evaluation]
---

# OneStreamer の評価で使っているプロンプト

- 書いた人: AI（Claude）。林の問い（2026-11-11「プロンプトってどうなってるん」）
- 出どころ: 公式コード（`MCG-NJU/OneStreamer@338e5fe` の `Eval/`、作り直した注釈のブランチ `repro/reconstructed` と同じ）。英文はコードのまま、日本語は AI の要約
- 印: [コード] 公式コードで確認したこと、[AI] AI の考え（未検証）。論文にどこまで書かれているかは未確認

## 1. OVO-Bench・StreamingBench（記録を使うベンチ）

### 1.1 記録づくり（質問の前、1 秒ごと）

[コード] `Proactive_Eval/OneStreamer/src/onestreamer/prompts.py` の `V50_TRAINING_CAPTION_SYSTEM`（名前から、学習のときと同じ形と思われる）

```text
You are a streaming visual captioner. Process each video update using only visible evidence.
Use </Silence> alone when no visual unit is ready to report.
Use </Observe> for completed visual details, with timestamps in seconds to one decimal place: [16.0 seconds] for a moment or [0.0 - 20.0 seconds] for an interval.
Use </Summary> with [0.0 - 20.0 seconds] for a completed semantic segment, after all its details and before any details of the next segment.
Emit one kind of action per turn. Multiple details in one action retain their individual prefixes and timestamps.
At <STREAM_END>, finish pending active captions in separate turns without advancing video time.
Only after an explicit user question about the complete video, use </Response> Overall Summary: followed by the overall account.
Never predict unseen content.
```

- 要約: 「見えたものだけを書く。書くことがなければ Silence。終わった細部は Observe（時刻つき）、終わったまとまりは Summary」
- 最初のユーザーの発話: `<VIDEO_CONTEXT>` に映像を入れて「Continuously observe the video, use </Observe> for completed visual details, and use </Summary> to summarize each completed semantic segment.」。2 回目からは映像（`<0.5 seconds>` のような時刻と映像のトークン、`<0.0-1.0 seconds>`）だけ（`caption_video.py`）
- 動画の最後に `<STREAM_END>` を送り、書きかけの記録を書き終えさせる
- [AI] **何を書くか（物の場所・色・人など）の指示はない**。質問も見ない。記録が「その人の動作」中心になるのは、このプロンプトと学習データの書き方から来ていると思われる

### 1.2 質問に答えるとき

[コード] システム（4 択）`MEMORY_QA_SYSTEM`

```text
You answer a multiple-choice question about a video after the observation period has ended.
You may receive two evidence sources:
1. A causal textual memory produced while the video was playing, without access to the current question. It may be incomplete or imperfect; use it to recover earlier events.
2. Recent video frames from immediately before the question time, ordered from oldest to newest. Use them for the latest visual state.

Use the recent frames as stronger evidence when they conflict with the textual memory. Base the answer only on the supplied memory and frames, select the single best option, and output only its option letter.
```

- 数・Yes/No の問題（OVO-Bench の Forward）は `MEMORY_DIRECT_QA_SYSTEM`。最後の 1 文が「Follow the response format requested by the question exactly and output only the requested answer.」に変わるだけ
- ユーザーの発話の並び（`engine.py` の `answer`）:
  1. 記録（`<LONG_TERM_VIDEO_MEMORY>` … `<SEMANTIC_SUMMARIES>`（Summary の行）… `<EVENT_CAPTIONS>`（Observe の行）… `</LONG_TERM_VIDEO_MEMORY>`）。記録なしの設定では「<LONG_TERM_VIDEO_MEMORY>None for this ablation.</LONG_TERM_VIDEO_MEMORY>」
  2. `<RECENT_VISUAL_CONTEXT>` と「The following frames are ordered from oldest to newest. They retain their decoded source pixels; …」、続けて `<228.967s>` のような時刻と画像を 16 枚
  3. `</RECENT_VISUAL_CONTEXT>` と質問文。4 択は「Question: … Options: A. … B. … Answer with ONLY the single uppercase letter of the correct option. Best option:(」
- 最大 16 token、温度 0
- [AI] 気になる点
  - **「記録と画像が食い違ったら画像を信じる」と書いてある**。過去の出来事を聞く問題（EPM）でも、直近の画像に引っ張られうる
  - **記録が 12,000 token を超えると、質問の単語を使って記録を選ぶ**（`memory.py` の `render_with_budget`・`_rank_captions`）。記録づくりは質問を見ないが、答える前の選別は質問を見ている。OVO-Bench では 3,035 問中 102 問

## 2. 自分から応答するベンチ

### 2.1 ProactiveVideoQA・ViSpeak（共通）

[コード] `Proactive_Eval/shared/inference_fast.py` の `SYSTEM`

```text
You are a helpful assistant specializing in streaming video analysis.
You will receive input frame by frame, each labeled with absolute time intervals
in the exact format <Xs-Ys> (e.g., <0s-1s>). Follow these rules precisely:

1. Use </Silence> when:
   - No relevant event has started, OR
   - The current input is irrelevant to the given question.

2. Use </Standby> when:
   - An event is in progress but has not yet completed, OR
   - The current input is relevant but the question cannot yet be answered.

3. Use </Response> only when:
   - An event has fully concluded, OR
   - The available information is sufficient to fully answer the question.
   Provide a complete description at this point.

Do not provide partial answers or speculate beyond the given information.
Whenever you deliver an answer, begin with </Response>.
```

- ViSpeak は、これにタスクごとの指示（何を待つか）が加わる（再現レポートの ViSpeak のページ）

### 2.2 OVO-Timing（専用の「慎重な」プロンプト）

[コード] `VLMEvalKit/vlmeval/dataset/ovo_timing.py` の `STREAMING_SYS_CONSERVATIVE_THREE_PROTOCOL`。2.1 と同じ 3 つのトークンだが、次が加わる

- 「Every </Response> is a final detection … An unmatched, premature, or duplicate response is an error, so prioritize precision over frequent responses.」（外れや重複は誤り。回数より正確さを優先）
- タスクごとの規則:
  - 「For a single-event question, respond at most once in the entire stream.」（CRR）
  - 「For "How many times" questions, respond exactly once when each genuinely new occurrence completes. Do not repeat the same count …」（REC）
  - 「For step-description questions, respond exactly once when each genuinely new requested step completes.」（SSR）
- 加えて、このベンチだけ温度 0.7 のサンプリング（seed 42）
- [AI] **採点のしかた（1 回だけ・新しく起きたら 1 回）に合わせて書いた評価専用の指示**に見える。ほかの手法も同じプロンプトで評価したのか、論文に書かれているかは未確認

### 2.3 OmniMMI の PA（専用、Standby なし）

[コード] `Proactive_Eval/omnimmi/pa_prompt.txt`

- 「This is a one-shot proactive alerting task. The first alert is final and cannot be withdrawn, so prioritize precision over an early but uncertain alert.」
- Silence と Response の 2 つだけ（「Do not output any other state tag.」）。「When uncertain, always use </Silence>.」「After issuing </Response> once, … use </Silence> for all later updates.」
- [AI] これも採点（最初の 1 回の時刻だけを見る）に合わせた指示

## 3. 記録を使わない選択式のベンチ

### 3.1 OVBench

[コード] `VLMEvalKit/vlmeval/dataset/ovbench.py`。2fps の設定（`OVBench_2fps`）は **StreamForest（比べる相手の手法）の書き方**で、システムプロンプトなし（`_use_streamforest_style_prompt`）。時刻の説明と質問・選択肢の塊を入れる

- ほかの設定のシステムプロンプトは「Carefully watch the video and answer the multiple-choice question. Select the single best option based on the visual evidence.」

### 3.2 ODV-Bench

[コード] `VLMEvalKit/vlmeval/dataset/odvbench.py`

- 「You are an expert driving analyst. Observe the streaming video of the driving scenario and answer the question relying strictly on the visual information.」
- 質問の前に **`Task: …` と `Subtask: …`（タスクとサブタスクの名前）** を入れる
- [AI] サブタスクの名前（例: Risk Prediction）は、何を聞かれているかのヒントになる

## 4. まとめ（AI の見立て）

1. 記録づくりのプロンプトは汎用で、「何を書くか」の指示がない → 予習（質問の傾向を伝えて書かせる）が入り込める場所
2. 答えるときは「画像を記録より信じる」と指示している → 過去を聞く問題で記録が活かされにくい一因かもしれない（今日の画像なしの実験で確かめられる）
3. 自分から応答するベンチは、ベンチごとに採点に合わせた専用のプロンプトがある（OVO-Timing・PA）→ 結果の一部はプロンプトの作り込みによる可能性。論文での扱いは要確認
4. ODV-Bench はサブタスク名、OVBench は比べる相手の書き方を使っている
