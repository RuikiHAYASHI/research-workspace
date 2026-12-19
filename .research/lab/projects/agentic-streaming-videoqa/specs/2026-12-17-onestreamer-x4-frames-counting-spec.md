---
date: 2026-12-17
project: agentic-streaming-videoqa
type: experiment-spec
status: implemented
topic: OneStreamer の答える段階で、映画の差し込みの 170 問だけ、直近 16 枚を x4 の判定の no → yes の秒のフレームに置き換える（文章の記録は残す）。本来の OneStreamer と比べる
---

# OneStreamer の直近 16 枚を、x4 の判定の no → yes のフレームに置き換える

## 1. 目的と経緯

- チートありの Counting では、1 秒 1 枚の映画か否かの判定（x4）で no → yes の秒を求め、回数に一番近い選択肢を機械的に選ぶと 155/170 になった。ただしこれは OneStreamer を介さない別の経路
- 林の方針（2026-12-17）: これまでの実験で選んだフレームを、OneStreamer の答える段階の入力（直近 16 枚）と置き換える。**目的は、OneStreamer に組み込んだ最終の形の点数を出すこと**
- 形は OneStreamer v2（[spec](2026-12-08-onestreamer-v2-counting-frame-select-spec.md)）と同じ。置き換えるフレームを、v2 のカットの切り替わりから x4 の no → yes に替える。12/11 の MTG の「変えるのはプロンプトとフレーム選択だけ」の範囲に入る
- 設計は 2026-12-17 に林と 1 つずつ話し合って決めた。経緯と根拠は [壁打ちメモ](../../../../secretary/notes/brainstorm/2026-12-13-counting-cheat-then-clean.md) の「選んだフレームを OneStreamer の直近 16 枚と置き換える（林、2026-12-17）」

## 2. 手法（決定事項）

1. **対象**: StreamingBench Real-Time の映画の差し込みの 170 問（sample_71〜103 の 33 本、質問は `How many times in total have movie clips been inserted during this person's explanation so far?`）だけ。ほかの Counting 23 問と、Counting 以外の 2,307 問は本来の OneStreamer の予測のまま（回さない）
2. **フレーム**: x4 の判定の実行（[§3](#3-データ)）で、質問の時刻より前に no → yes になった各秒 k のフレームを 1 枚ずつ、古い順に入れる。16 枚には揃えず、候補の数だけ入れる（0〜15 枚）。フレームは判定と同じ取り方（フレーム番号 floor(k × fps)、fps は cv2 の値）
3. **候補が 0 枚の 56 問**: 画像なしで OneStreamer に答えさせる。`<RECENT_VISUAL_CONTEXT>` の枠と説明の文はそのまま残し、フレームを 1 枚も続けない（林: 説明の文に「枚数がありうる最大の数」とあるので、モデルが「フレームがないから最大は 0」と判断することを期待する）
4. **文章の記録**: 本来の OneStreamer（窓 32 秒、86.28 の実行）の `memory_text` をそのまま入れる（v2 と同じ。回し直しても 250/250 で同じだった）
5. **答えるモデルと設定**: OneStreamer-4B（86.28 の実行と同じ重み）、bf16、flash_attention_2、greedy、出力の上限 16 トークン、`recent_resize_policy='source_pixels'`（元の画素、パッチの格子に合わせる余白だけ）。採点は `score_prediction`
6. **プロンプト**（林が 2026-12-17 に承認）

   **system**（新しく `MOVIE_CANDIDATE_QA_SYSTEM` として足す）:

   ```text
   You answer a multiple-choice question about a video after the observation period has ended.
   You receive two evidence sources:
   1. A causal textual memory produced while the video was playing, without access to the current question. It may be incomplete or imperfect.
   2. Candidate frames kept while the video was playing, ordered from oldest to newest with timestamps. Each frame is one candidate insertion of a movie clip.

   The same movie may be inserted more than once. A frame counts as a separate insertion even if it shows the same movie as another frame.

   A movie scene is footage from a film: a photographed or animated shot in which actors or animated characters appear in the story world of the film, with cinematic framing and lighting. It is often shown in widescreen with black bars at the top and bottom.
   The lecture also inserts other material that is not a movie scene: pages of text (including a film script), notes, diagrams, title cards, photos of sets or of filmmaking, and recordings of people teaching or talking to the camera.

   Count the insertions from the candidate frames, not from the memory. Look at each frame on its own, without comparing it with the other frames. Count every frame, even if it shows the same movie as another frame. Leave out a frame only if you are sure it is one of the other materials listed above. If you are not sure, count it. Use the memory only to check details of a frame. Then choose the option closest to that count, and output only its option letter.
   ```

   - 土台は v2 の `KEY_FRAME_QA_SYSTEM`（証拠が 2 つあると説明する OneStreamer の書き方）。映画の定義の 2 段落と数え方の文は、s4（`2026_12_hayashi_streamingbench_counting` の `sbcount/vlm_choice.py` の `PROMPTS["s4"]`）の文をそのまま使う
   - 「同じ映画が 2 回以上〜」の 2 文（s2 で足した文）は、数え方に近いので system に置く
   - フレームの説明から v2 の「without access to the current question」は外す（x4 の判定は質問の中身に合わせて作ったので、事実と違うことを伝えない）。記録は本当に質問を知らないので、OneStreamer の文のまま

   **user**（組み立ては `engine.answer` のまま。変えるのは `<RECENT_VISUAL_CONTEXT>` の最初の説明の文だけ）:

   ```text
   <LONG_TERM_VIDEO_MEMORY> …本来の OneStreamer の記録… </LONG_TERM_VIDEO_MEMORY>
   <RECENT_VISUAL_CONTEXT>
   The following frames are candidates for movie clips inserted into this person's explanation, from the beginning of the video to the question time, ordered from oldest to newest. Each frame was taken at a moment when the video switched from the lecture to something else, so the number of frames is the largest possible number of insertions. They retain their decoded source pixels; only minimal border padding may be added to align them to the model patch grid.
   <20.979s>[画像]
   <49.967s>[画像]
   …（候補 0 枚の問では、ここに何も入らない）
   </RECENT_VISUAL_CONTEXT>
   Question:
   How many times in total have movie clips been inserted during this person's explanation so far?
   Options:
   A. …
   B. …
   C. …
   D. …
   Answer with ONLY the single uppercase letter of the correct option.
   Best option:(
   ```

   - 説明の文の最初の 2 文を、新しく `MOVIE_CANDIDATE_DESCRIPTION` として足し、`recent_description` に渡す。3 文目（画素の説明）は `engine.answer` が今までどおり付ける
   - 各フレームの前の時刻は OneStreamer のまま（`<{フレーム番号 / fps:.3f}s>`）。k 秒のフレームなので、ほぼ k 秒（33 本は 29.97 fps が 27 本、23.976 fps が 6 本。例の sample_75 は 23.976 fps で、21 秒は `<20.979s>`）
   - 質問と選択肢の部分（`build_question_text`）は変えない

## 3. データ

- 判定: `2026_12_hayashi_streamingbench_counting` の x4 の実行 `outputs/2026-12-14_17-10-09_x4_all/answers.jsonl` の `rising_seconds`（問ごとの、質問の時刻より前の no → yes の秒）。判定はやり直さない
  - 170 問、候補 0 枚の問 56（正解はすべて 0）、1 問の最大は 15 枚。機械的に選ぶと 155/170
- 問・選択肢・正解・記録: 本来の OneStreamer の予測ファイル（v2 の `common.py` の `BASELINE_PREDICTIONS`、`merged-recon2-3-4-predictions.jsonl`）
- 画像の大きさ [データ]: 170 問のうち **119 問は 1920×1080 の動画**（1 枚 約 2,040 トークン）、51 問は 1280×720（1 枚 約 920 トークン）。元の画素で入れるので、VLM で選ぶ形（1280×704 に揃えた）とは大きさが違う
- 入力の大きさの見積もり: 一番大きいのは sample_77 の問（streamingbench-realtime-1216、1920×1080 で 12 枚、記録 2,593 トークン）で約 2.7 万トークン。本来の直近 16 枚は、170 問で最大 35,718 トークン。どの問も本来の入力より小さくなる見込み

## 4. 実装

### 4.1 リポジトリ

- OneStreamer の worktree `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window`、ブランチ `exp/frame-select`（基準 commit `51dd164`）。v2 の答える段階（`repro/framesel/answer.py`）に新しいモードを足す
- 139 で直して commit し、push する（`origin` = `RuikiHAYASHI/2026_11_hayashi_onestreamer`、非公開）。`exp/frame-select` はまだ push していないので、最初の push で上流を作る
- Python は `/mnt/HDD18TB/hayashi/envs/onestreamer-eval`

### 4.2 足すもの・変えるもの

```text
Eval/Proactive_Eval/OneStreamer/src/onestreamer/
  prompts.py     足す: MOVIE_CANDIDATE_QA_SYSTEM、MOVIE_CANDIDATE_DESCRIPTION（§2 の 6）
  engine.py      直す: generate_chat の記録用の image_grid_thw を、画像がないときも止まらないようにする（空の一覧を入れる）
repro/framesel/
  answer.py      足す: --mode x4（§4.3）
  run.sh         足す: STAGE に x4
  score_x4.py    新規: GPU なし。§5 の数字を出す
```

- 今あるモード（`v2`・`baseline16`）の動きは変えない。`engine.py` の直しは、画像があるときの値を変えない
- `prompts.py` の既存のプロンプト、`build_question_text`、`score_prediction`、記録の作り方（`caption_video.py` など）は変えない

### 4.3 `--mode x4` の約束

- 対象の問: Counting の 193 問のうち、質問が `MOVIE_QUESTION`（`common.py`）の 170 問
- フレーム: `--judge-answers`（既定は §3 の x4 の `answers.jsonl`）から `sample_id` ごとの `rising_seconds` を読み、`read_frames_at(動画, [float(k) for k in rising_seconds])` で取り出す（今の関数のまま。floor(k × fps)）。170 問すべての `sample_id` が見つからなければ止める
- `engine.answer(system=MOVIE_CANDIDATE_QA_SYSTEM, memory_text=row["memory_text"], recent_frames=フレーム, question_text=build_question_text(sample), max_tokens=16, recent_resize_policy="source_pixels", recent_description=MOVIE_CANDIDATE_DESCRIPTION)`
- 出力の項目は今の `answer.py` と同じ（`frame_count`・`frame_timestamps`・`frame_sizes`・トークン数・GPU メモリの最大・時間・`baseline_prediction`・`baseline_hit` など）に、`rising_seconds` と `judge_answers`（読んだファイル）を足す
- OOM は今と同じく記録して次の問へ進み、不正解として数える（見積もりでは起きない）

### 4.4 出力

- 1 回の実行の run-id は `<YYYY-MM-DD_HH-MM-SS>-x4frames` にする。出力は `Eval/outputs/OneStreamer-4B/streamingbench/<run-id>/answer/x4/shard-<k>-of-<n>.jsonl`（今の `answer.py` と同じ置き方。済んだ問は読み飛ばす）
- `score_x4.py` の出力は同じ run-id の `analysis/summary.md` と `analysis/summary.json`

## 5. 採点と比べ方

比べる相手は**本来の OneStreamer だけ**（記録＋直近 16 枚、窓 32 秒、86.28 の実行。映画の差し込み 170 問で 92/170）（林、2026-12-17）。

- 正答率（小数第 2 位）: 170 問、候補 0 枚の 56 問、候補 1 枚以上の 114 問、Counting 193 問（23 問は本来の予測）、Real-Time 2,500 問（170 問だけ本来の予測を置き換える）
- 問ごとの移り変わり（170 問）: 両方正解・本来だけ正解・今回だけ正解・両方不正解
- 答えた数 − 正解の分布（少ない・ちょうど・多い）。候補の枚数ごと（0 / 1〜4 / 5 枚以上）にも分ける。素の 4B で選ばせた s1 が 5 枚以上で必ず少なく選んだので、同じことが起きるかを見る
- 答えた数と候補の枚数の比べ（少ない・同じ・多い）
- 読めない答え（`parsed_output` が空）の数
- 入力トークン数、画像のトークン数、1 問の時間、GPU メモリの最大（本来の直近 16 枚の値と並べる）
- 参考として、同じ x4 の判定で機械的に選んだ答え（155/170）を問ごとの表に並べる。比べる相手としては扱わない

## 6. 成功条件

**実装の成功**（実装の段階で確かめる）

- `--mode baseline16` で数問回し、今までの予測と一致する（`engine.py` の直しで本来の動きが変わっていない）
- smoke（GPU 1 枚）で次の 2 問を回す
  - 入力が一番大きい問（streamingbench-realtime-1216、1920×1080 で 12 枚）: メモリに収まる、`frame_timestamps` が `rising_seconds` とほぼ同じ（差が 1 フレーム未満）、記号が読める
  - 候補 0 枚の問を 1 問: 画像なしで止まらずに答える、`visual_tokens` が 0、記号が読める
- 1 問ぶんの組み立てた会話の文（画像を除く）を出して、§2 の 6 の文面と一致することを目で確かめる
- diff で、§4.2 で変えないとしたものが変わっていないことを確かめる

**研究上の結果**（よし悪しの基準は置かない。上がっても下がっても報告する）

- §5 の数字を本来の OneStreamer と並べて報告する。そのうえで、プロンプトを直すかなどを林と決める

## 7. 実行の許可

- 回すもの: `baseline16` の数問 → §6 の smoke（2 問）→ 170 問 → `score_x4.py`
- 回す場所: **139 の RTX A6000 の空いている 1 枚**（林、2026-12-17）。理由: 143 には OneStreamer の worktree・重み・環境がない。119 問は 1920×1080 で、入力が最大で約 2.7 万トークンになり、A4000（16GB）には載らないおそれがある（本来の直近 16 枚は 3.3 万トークンで最大 17,712 MiB）。本来の 86.28 の実行も 139 の A6000 だった。回す前に `nvidia-smi` で空きを確かめ、tmux の中で回す
- 実行の許可: 林（2026-12-17）「139 の空いているところでいいよ、実験まで回して」。spec を承認し、実装から 170 問の実行と `score_x4.py` まで進めてよい

## 8. 対象外

- 判定（x4）・no → yes の求め方の変更、ほかの判定（m4・x1・x5）にかけること
- ほかの Counting 23 問と Counting 以外の問を回すこと
- 枚数を 16 枚に揃える・yes の続きを全部入れるなど、フレームの選び方の別の形
- 文章の記録を外す・作り直すこと
- 画像を縮めること
- OneStreamer の `local_runner.py`（公式の評価の流れ）への振り分けの組み込み。今回は v2 と同じく、既存の記録を問ごとに入れる repro のスクリプトで回す（同じ記録なので、組み込んだときと答えは同じになる）
- v2 や VLM で選ぶ形（s1〜s4）との比べ
- プロンプトの別の版（数え方の 1 文を質問の直前に足す、時刻を番号に替えるなど）。結果を見て、この spec に追記して林と決める

- 判定を元の画素でやり直すこと（林「後でやるか」、2026-12-17）。x4 の判定は 1 枚 100,352 画素が上限（1280×720 は 416×224）。今回は判定を変えない（§9 の 2）
- 一本の経路にまとめること（§10）。今回は v2 と同じく、既存の判定の出力と記録を読む repro のスクリプトで回す

## 9. 承認の前に林と決めたこと

1. **答える段階の画像は元の画素のまま**（林、2026-12-17。AI の案のまま）。会話の中で「元の 1280×720」と説明したのは誤りで、170 問のうち 1280×720 は 51 問だけ、119 問は 1920×1080 だった。本来の OneStreamer と同じく元の画素で入れる（最終の形の点数を出すので、本来の入力の作り方を崩さない）
2. **判定は x4 のまま**（林、2026-12-17）。林が「フレーム選択も元の画素でやった方がいいのでは」と問い、AI は今回は変えない案を出した。理由: 本来の OneStreamer も毎秒の記録は 1 枚 100,352 画素が上限で、元の画素は答える段階だけ（v2 のフレーム選択も同じ）。今の判定の間違いは映画ではない素材を yes と言うもので、大きさのせいに見えない（416×240 でも字幕は読めた。大きくして見分けが良くなるかは未確認）。判定を変えると渡すフレームも変わり、置き換えの効果と分けられない。1920×1080 のままだと 1 枚のトークンが約 20 倍になる。林は「後でやるか」として、今回は変えない
3. **回す場所**: 139 の A6000 の空いている 1 枚（林、2026-12-17。§7）

## 10. いずれ目指す形（林、2026-12-17。今回の実装の対象外）

林が気にしているのは、一本でできること。いずれそうする。

- OneStreamer に足した機能はモジュールにし、モードを変えるだけで今の実験（本来の OneStreamer、v2、今回の x4 の置き換えなど）とすぐ切り替えられる
- フレーム選択（判定）も同じ一本の経路でできる
- 1 回の実行で、フレーム選択と推論を両方回すか、どちらか片方だけを回すかを変えられる

今回の実装は、判定を `2026_12_hayashi_streamingbench_counting` で済ませた出力を読み、答える段階だけを OneStreamer の repro のスクリプトで回す。一本にまとめるときの設計は別の spec で決める

## 実装と実行の記録（2026-12-17）

- 実装: `exp/frame-select` の `0a4fa2f`（push 済み、`origin/exp/frame-select` を作った）。変えたのは §4.2 の 6 ファイル（`prompts.py`・`engine.py`・`answer.py`・`common.py`・`run.sh`・`score_x4.py`）。§4.2 で変えないとしたものは変わっていない
- §4.2 にない足し算: `answer.py` に、確かめ用に特定の問だけを回す `--sample-ids` を足した（§6 の `baseline16` の数問と smoke に使った）。`common.py` に x4 の判定の `answers.jsonl` の場所 `X4_JUDGE_ANSWERS` を置いた
- 組み立てた会話の文（画像を除く）を、モデルを呼ばずに出して §2 の 6 と一致することを確かめた
- `baseline16` の 3 問（realtime-1162・1164・1216）: 本来の予測と 3/3 一致、入力トークン数も同じ
- smoke: 1216（1920×1080 で 12 枚）は 27,261 トークン・GPU メモリの最大 15,136 MiB・時刻の差は最大 0.025 秒・答え `A`。1162（候補 0 枚）は画像のトークン 0・答え `D`
- 170 問: 139 の RTX A6000（GPU 0）、run-id `2026-12-17_17-31-01-x4frames`、終了コード 0、読めない答え 0、OOM 0。**92/170（本来の OneStreamer も 92/170）**。結果は [実験の記録](../experiments/2026-12-17-onestreamer-x4-frames-counting.md)

## 追記 1: 質問の直前に数え方の 1 文を足す版 p2（林が決定 2026-12-17）

最初の版（p1 とする。§2 の 6）は 92/170 で、候補 0 枚の 56 問のうち 15 問が 0 を避けて 0 の次に小さい選択肢を選び、候補 1〜4 枚の 43 問のうち 26 問が候補の数を超えて答えた（[記録](../experiments/2026-12-17-onestreamer-x4-frames-counting.md)）。AI の読みは、system の数え方の指示が長い記録と画像の前にあって質問から遠く、守られていない、というもの。§9 の 5 で「効いていないようなら B を試す」としていた手を取る。

- **版 p2** = p1 に、`</RECENT_VISUAL_CONTEXT>` の直後・`Question:` の直前に次の 1 文を足す。ほかは p1 と同じ

  ```text
  Count the candidate frames above as described in the system prompt, and choose the option closest to that count.
  ```

  （訳: 上の候補のフレームを system に書いたとおりに数え、その数に一番近い選択肢を選んでください）
- 「フレームがなければ 0」は書かない（林、2026-12-17。4 番で C を選んだ意図どおり、モデルに判断させる）
- **実装**: `answer.py` に `--x4-prompt {p1,p2}`（既定 p1。最初の実行と同じ）を足す。足す 1 文は `prompts.py` に `MOVIE_CANDIDATE_QUESTION_PREFIX` として置き、`build_question_text(sample)` の前に改行でつなぐ（`engine.py` は変えない）。出力の問ごとの項目に `x4_prompt` を足す
- **実行**: 139 の空いている A6000 1 枚で 170 問 → `score_x4.py`。run-id は `<日時>-x4frames-p2`
- **見方**: p1（92/170）と本来の OneStreamer（92/170）と並べる。特に候補 0 枚の問で 0 を選ぶか、候補 1〜4 枚の問で候補の数を超えるかが減るか
- 追記 1 の実行（2026-12-17）: `053b17b`（push 済み）、139 の RTX A6000（GPU 0）、run-id `2026-12-17_17-58-28-x4frames-p2`、終了コード 0、読めない答え 0、OOM 0。**107/170**（p1・本来 92/170）、Counting 62.69、Real-Time 86.88。候補 0 枚の問は 56/56 に戻ったが、候補 1〜4 枚の問で候補の数を超える癖は残った（27/43）。結果は [実験の記録](../experiments/2026-12-17-onestreamer-x4-frames-counting-p2.md)

## 追記 2: 候補のフレームの枚数を数字で答えさせる確かめ（林が決定 2026-12-17）

p2 の出力を読み直すと、候補 1〜3 枚では枚数によらず答えの中央値が 3 で、フレームが入ると一番大きい選択肢を選ぶ問が増えた（1〜4 枚: 本来 10 → p2 22/43、5 枚以上: 19 → 48/71）（[記録](../experiments/2026-12-17-onestreamer-x4-frames-counting-p2.md)の「候補 1〜4 枚で多く答える原因の調査」）。「数えられていない」のか「数えてはいるが選択肢を選ぶところで大きい方へ寄る」のかを分けるため、点数とは別の確かめとして、候補の枚数を数字で答えさせる。

- **版 count**: system・記録・説明の文・フレームの入れ方は p2 と同じ。`</RECENT_VISUAL_CONTEXT>` の後ろ（p2 の足した 1 文と `build_question_text` の質問・選択肢）を、次に置き換える

  ```text
  Question:
  How many candidate frames are shown above?
  Answer with ONLY the number of frames as digits, not an option letter.
  ```

  - system の最後の「選択肢の記号だけを出す」はそのまま（p2 と同じにするため）。質問の部分で数字で答えるよう書く（AI が決めた細部）
- **対象**: 候補が 1 枚以上の 114 問
- **読み方**: 出力の最初の整数を答えとする。整数がなければ読めない答えとして数える。正しいかどうかは、答え = 入れたフレームの枚数で見る（正解の選択肢では採点しない）
- **実装**: `answer.py` の `--x4-prompt` に `count` を足す（`count` のときは候補 0 枚の問を回さず、`score_prediction` の代わりに上の読み方で `parsed_output`（整数）と `hit` を書く）。質問の文は `prompts.py` に `MOVIE_CANDIDATE_COUNT_QUESTION` として置く。集計は `score_x4_count.py`（GPU なし）
- **実行**: 139 の空いている A6000 1 枚。run-id は `<日時>-x4frames-count`
- **見方**: 候補の枚数ごとに、答えた枚数が合うか・多いか・少ないか。p2 の答えと並べ、枚数が合っているのに p2 で記号を外した問がどれだけあるか（選ぶところの問題）、枚数自体が合わない問がどれだけあるか（数えるところの問題）
- 追記 2 の実行（2026-12-17）: `15f5aac`（push 済み）、139 の RTX A6000（GPU 0）、run-id `2026-12-17_18-30-29-x4frames-count`、終了コード 0、読めない答え 0。候補 1〜4 枚は枚数が 33/43 問で合い、そのうち 18 問は p2 で候補の数と違う選択肢を選んだ。候補 5 枚以上は 34/71 問で合い、7 枚あたりから少なく数える。結果は [実験の記録](../experiments/2026-12-17-onestreamer-x4-frames-count-check.md)

## 追記 3: 数を先に書かせてから記号を答えさせる確かめ（版 a4、林が決定 2026-12-17）

p2 の失点を分けると、候補 1 枚以上の 114 問で外した 63 問のうち 26 問は、追記 2 の確かめでは枚数が合っていたのに違う選択肢を選んでいた（多くは一番大きい選択肢）（[壁打ちメモ](../../../../secretary/notes/brainstorm/2026-12-13-counting-cheat-then-clean.md)の「x4 の置き換えで正答率が低い原因を絞る」）。林の決定で、選ぶところから分析する。その最初として、数を経由せずに記号を選んでいるのか（A4）、数と記号の結び付けが大きい方へずれるのか（A1）を分けるため、分析としての確かめを回す（林「一旦分析としてやってみて」）。点数の版ではない。

- **版 a4**: system・記録・説明の文・フレーム・p2 の足した 1 文・質問と選択肢は p2 と同じ。質問と選択肢の後ろの `Answer with ONLY the single uppercase letter of the correct option.` と `Best option:(` を、次に置き換える

  ```text
  First write the count as digits, then the letter of the option closest to that count, in exactly this format:
  Count: <number>
  Answer: <letter>
  ```

  - system の最後の「選択肢の記号だけを出す」はそのまま（p2 と同じにするため。追記 2 と同じ扱い、AI が決めた細部）
- **対象**: 候補が 1 枚以上の 114 問
- **読み方**: `Count:` の後ろの整数を書いた数、`Answer:` の後ろの記号を答えとする。どちらかが読めなければ読めない答えとして数える。出力の上限は p2 と同じ 16 トークン
- **見方**: 書いた数が候補の数と合うか × 記号が書いた数に一番近い選択肢か（同じ距離なら小さい方）。追記 2 の確かめで枚数が合った問、p2 で選ぶところで外した 26 問に分けても見る。記号の正答も p2 と並べる
  - 数も記号も合う → 数を経由させれば選べる（A4）／数は合うが記号が大きい方へずれる → 結び付けが崩れる（A1）／数がずれる → 選択肢を見て数え方が引っ張られる
- **実装**: `answer.py` の `--x4-prompt` に `a4` を足す（候補 0 枚の問は回さない）。置き換える文は `prompts.py` に `MOVIE_CANDIDATE_COUNT_THEN_ANSWER` として置く。質問と選択肢の行は `build_question_text` と同じ形で作る。集計は `score_x4_a4.py`（GPU なし）
- **実行**: 139 の空いている A6000 1 枚。run-id は `<日時>-x4frames-a4`
- 追記 3 の実行（2026-12-17）: `5ba5562`（push 済み）、139 の RTX A6000（GPU 0）、run-id `2026-12-17_19-00-20-x4frames-a4`、終了コード 0、読めない答え 0。記号は書いた数に一番近い選択肢と 113/114 問で一致。記号の正答は 114 問で p2 の 51 → 63。選ぶところで外した 26 問は 12 問が正解になり、残る 14 問は書いた数そのものがずれた。結果は [実験の記録](../experiments/2026-12-17-onestreamer-x4-frames-a4-check.md)

## 追記 4: 記録を外して p2 を回す確かめ（版 p2-nomem、林が決定 2026-12-17）

p2 の失点の大部分（候補 1 枚以上の 114 問で外した 63 問のうち 41 問）は、答えが候補の枚数（ありうる最大の数）を超えたもの（林の指摘）。林の決定で、上限を超える原因を分析する（林はプロンプトで抑えられると考えている）。記録に候補より多くの作品の行がある問では、上限を超える割合がおよそ 2 倍だった（p2 33/78 対 8/36）（[壁打ちメモ](../../../../secretary/notes/brainstorm/2026-12-13-counting-cheat-then-clean.md)の「上限を超える答え」）。記録が原因の中心かを確かめるため、プロンプトの文を考える前に、記録だけを外して回す（林「記録を外した確かめを回して」）。最終の形から記録を外すのではなく、原因を確かめるためだけ。点数の版ではない。

- **版 p2-nomem**: p2 と同じ（system・説明の文・フレーム・足した 1 文・質問と選択肢・答え方）。記録だけを外す。`memory_text` を渡さず、`engine.answer` が公式の記録なしと同じく `<LONG_TERM_VIDEO_MEMORY>None for this ablation.</LONG_TERM_VIDEO_MEMORY>` を入れる（11/12 の記録なしの実行と同じ形）
  - system の「証拠は 2 つ（1. 記録）」の文はそのまま（変えるのを記録だけにするため。AI が決めた細部）
- **対象**: 候補が 1 枚以上の 114 問
- **見方**: p2 と並べて、答えが候補を超えた問の数（1〜4 枚・5 枚以上、記録の作品の行が候補より多い問・そうでない問）、記号の正答、答え − 候補の分布。上限を超える問が大きく減れば記録が中心、減らなければ選択肢や数え方の文の方
- **実装**: `answer.py` の `--x4-prompt` に `p2-nomem` を足す（候補 0 枚の問は回さない）。集計は `score_x4_nomem.py`（GPU なし。記録の作品の行の数え方は壁打ちメモと同じ: EVENT_CAPTIONS の行のうち clip・film・movie・scene from・footage を含む行、「Film Teacher」の行は除く）
- **実行**: 139 の空いている A6000 1 枚。run-id は `<日時>-x4frames-p2-nomem`
- 追記 4 の実行（2026-12-17）: `8f30cea`（push 済み）、139 の RTX A6000（GPU 0）、run-id `2026-12-17_19-23-12-x4frames-p2-nomem`、終了コード 0、読めない答え 0。候補を超えた問は p2 の 41 → 10、記号の正答は 51 → 86（1〜4 枚 14 → 39、5 枚以上 37 → 47）。結果は [実験の記録](../experiments/2026-12-17-onestreamer-x4-frames-nomem-check.md)

## 追記 5: 記録を入れた条件で正答率を上げる版を全部試す（林が決定 2026-12-18）

記録を外すと候補を超えた問が 41 → 10 に減り、上限を超える原因の中心は記録だった（追記 4）。最終の形は記録を入れる（林）ので、記録を入れたまま正答率を上げる方法を考えた。AI が挙げた案（[壁打ちメモ](../../../../secretary/notes/brainstorm/2026-12-13-counting-cheat-then-clean.md)の「記録を入れた条件で正答率を上げる方法」）を、林の決定で全部試してから分析する（林「実行時間もそんなに使わないから全パターン試してみてから分析してみよう」）。

- **どの版も p2 から 1 か所だけを変える**（記録は入れる）。**170 問すべて**で回し、p2（107/170）・本来の OneStreamer（92/170）と並べる
- 文面と細部は AI の下書き（試す版として回し、結果を見て林と分析する）。カウンティング一般に通じるよう、映画に限らない書き方にした

| 版 | 案 | p2 から変えるところ |
|---|---|---|
| `mem-note` | P1 | p2 の足した 1 文を、次の文に置き換える |
| `mem-note-a4` | P2 | `mem-note` の文 ＋ 答え方を a4（`Count:`・`Answer:`、追記 3）にする |
| `interleave` | M1 | 記録の `EVENT_CAPTIONS` の行のうち、最初の候補のフレームより後に書かれた行を、記録の枠から外して、各候補のフレームの直後に置く（記録の行は全部入れたまま、並べ方だけ変える） |
| `mem-last` | M2 | 記録の枠を、`<RECENT_VISUAL_CONTEXT>` の後ろ・質問の前に移す |
| `frame-index` | N1 | 各フレームの前の時刻の後ろに `Frame i of n` を足す（`<20.979s> Frame 1 of 5`） |

- **`mem-note` の文**（p2 の `Count the candidate frames above as described in the system prompt, and choose the option closest to that count.` の代わり）

  ```text
  Count the candidate frames above as described in the system prompt. The memory describes shots and scenes one by one, and a single insertion often contains several films or scenes, so the number of memory entries is not the number of insertions. The count cannot be larger than the number of candidate frames. Choose the option closest to that count.
  ```

- **`interleave` の細部**
  - 記録の行の時刻は、行の最初の括弧（書いた時刻、例 `[173s-174s]` の 173 秒）で決める。候補のフレームの時刻 t_k 以上・次のフレームの時刻未満に書かれた行を、k 枚目の直後に置く（最後のフレームの後は質問の時刻まで）。最初のフレームより前に書かれた行と `SEMANTIC_SUMMARIES` は記録の枠に残す
  - フレームの直後に置く形: `<MEMORY_FROM_THIS_FRAME>` 〜 `</MEMORY_FROM_THIS_FRAME>` で囲む（行がなければ置かない）
  - 説明の文の最後（画素の文の前）に 1 文足す: `After each frame, the memory entries written from that frame until the next frame are listed; they can describe several shots of the same insertion and the lecture after it. `
- **`mem-note-a4` の読み方**: 追記 3 と同じ（`Count:` の整数と `Answer:` の記号。読めない答えは不正解として数える）
- **実装**: `answer.py` の `--x4-prompt` に 5 つの版を足す。`mem-note`・`mem-note-a4` は `engine.answer` に渡す質問の文だけを変える。`interleave`・`mem-last`・`frame-index` は、`engine.answer` と同じ会話を組み立てる関数を `repro/framesel/` に置き、そこで並べ方を変えて `engine.generate_chat` を呼ぶ。この関数は、変えない設定で `engine.answer` と同じ会話になることを確かめてから使う
- **比べ方**: 版ごとに `score_x4.py`（170 問）を出し、版を並べる集計 `compare_x4.py`（GPU なし）で、正答（170 問・候補 0 枚・1〜4 枚・5 枚以上）、答えが候補を超えた問、候補より少ない問、記録の作品の行が候補より多い問で超えた問を並べる。参考として、p2 の答えを候補の枚数で頭打ちにした値（O1、計算だけ）も並べる
- **実行**: 139 の空いている A6000（GPU 0・1 で 2 本ずつ）。run-id は `<日時>-x4frames-<版>`
- 5 枚以上で少なく数える方は `frame-index` だけが当たる。番号は枚数をほとんど教えることになり、機械的に選ぶ形に近づく（AI の注意。結果を見て扱いを話し合う）

- 追記 5 の実行（2026-12-18）: `765beb0`（push 済み）、139 の RTX A6000（GPU 0・1）、5 つの版とも終了コード 0、読めない答え 0、OOM 0。run-id は `2026-12-18_00-11-15-x4frames-mem-note`・`2026-12-18_00-14-22-x4frames-mem-note-a4`・`2026-12-18_00-17-52-x4frames-interleave`・`2026-12-18_00-21-00-x4frames-mem-last`・`2026-12-18_00-24-07-x4frames-frame-index`。170 問で mem-note 105、mem-note-a4 108、interleave 98、mem-last 92、**frame-index 146**（Counting 82.90、Real-Time 88.44）（p2 107、機械的 155）。候補を超えた問は frame-index だけが 41 → 8 に減り、ほかは 34〜48。frame-index の答えは機械的な答えと 105/114 問で一致。扱いは林と話し合う。結果は [実験の記録](../experiments/2026-12-18-onestreamer-x4-frames-memory-variants.md)
- **frame-index の扱い（林が決定 2026-12-18）**: frame-index は最終の形にせず、参考の値（146/170）として残す。プロンプトの変更が正当かどうかは、次の線で分ける（林「入力するフレームの扱いが違うなら必然的にプロンプトも変えないといけない」「フレームのインデックスを追加しました、は正当性がない」）
  - **正当な変更**: 入力が変わったので、それを説明する。フレームを直近 16 枚から「差し込みが始まった瞬間の候補を 1 回 1 枚」に替えたので、そのフレームが何で、どう数えるかを書き直す（p2 の説明の文と足した 1 文、mem-note の記録の説明など）
  - **正当でない変更**: 選んだ結果から、答えにつながる情報を新しく足す。`Frame i of n` はフレームの説明ではなく、選んだ枚数そのものを文字で渡すもので、本来の OneStreamer にない手がかり（時刻はもとからある）。モデルはそれを写して答えた（機械的な答えと 105/114 問で一致）

## 追記 6: p2-nomem を候補 0 枚の 56 問にも回す（林の依頼 2026-12-19）

追記 4 の p2-nomem は、候補が 1 枚以上の 114 問だけを回していた。林の依頼で、選んだフレームが 0 枚の 56 問も回し、170 問すべての正答率を出す。記録あり（p2）・記録なし（p2-nomem）を、候補 0 枚・1 枚以上・全体の 3 つで比べる。

- **条件**: 既存の p2-nomem と同じプロンプト・推論条件。記録なし、画像なし。候補 0 枚の問を機械的に 0 回と答える処理は加えない（林）
- **170 問**: 今回の 56 問と、追記 4 の 114 問（`2026-12-17_19-23-12-x4frames-p2-nomem`）を合わせて数える（林）
- **実装**: `answer.py` に `--x4-candidates zero|nonzero|all` を足す（指定しなければ今までと同じ）。`score_x4.py` に別の実行の答えを合わせる `--also-run-id` を、`compare_x4.py` に候補 1 枚以上の列を足す
- 追記 6 の実行（2026-12-19）: `836d73a`（push 済み）、139 の RTX A6000（GPU 0・1）、run-id `2026-12-19_13-33-20-x4frames-p2-nomem-zero`、終了コード 0、読めない答え 0、OOM 0。候補 0 枚は記録なし 0/56（p2 56/56）、1 枚以上は 86/114（p2 51/114）、170 問は 86/170（p2 107/170）。記録なしの 0 枚では 0 と答えた問がなく、3 が 41 問。結果は [実験の記録](../experiments/2026-12-19-onestreamer-x4-frames-nomem-zero.md)
