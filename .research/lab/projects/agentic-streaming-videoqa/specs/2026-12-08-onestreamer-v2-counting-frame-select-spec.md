---
date: 2026-12-08
project: agentic-streaming-videoqa
type: experiment-spec
status: approved
topic: OneStreamer v2。記録の段階で Qwen3-VL-4B-Instruct がカットの切り替わりのフレームを 1 秒ごとに選び、Counting の質問では答えるときの直近 16 枚をその列に置き換える（StreamingBench Real-Time の Counting 193 問）
---

# OneStreamer v2: Counting 用のフレーム選択

## 1. 目的と経緯

- OneStreamer-4B（StreamingBench Real-Time 2,500 問、再現 86.28）は、記録を外すと Counting だけ大きく下がる（so far の 172 問で 54.07 → 43.02）。答えるときには 0 秒から質問の時刻までの記録が全部入っているが、文章の記録では回数を数えられていない（[壁打ちメモ](../../../../secretary/notes/brainstorm/2026-12-02-counting-frame-queue-plan.md)）
- 11/27 の MTG の課題「記録の窓が 32 秒では Counting が解けない」を解くために、記録の段階（質問を知らない）でフレームを選んで残し、Counting の質問ではそれを見て答えさせる。**先に提案手法を試し、上がったらアブレーションで何が効いたかを見る**（林、2026-12-05）
- 設計は 2026-12-05〜12-08 に林と話し合って決めた。根拠と経緯は壁打ちメモの「実験の設計: 決めたことと決めていないこと（2026-12-08 時点）」と、その前の追記

## 2. 変えるもの・変えないもの

**変えるもの**（Counting の質問だけ）:

1. 記録と並行して、素の Qwen3-VL-4B-Instruct がフレームを選ぶ（§4.1）
2. 答えるときの入力の直近 16 枚を、選んだフレーム列（動画の最初から質問の時刻まで、すべて）に置き換える。直近 16 枚は足さない
3. 答えるときのシステムプロンプトと、`<RECENT_VISUAL_CONTEXT>` の中の説明の文を変える（§4.2）

**変えないもの**（86.28 を出した実行と同じ）:

- 文章の記録: 窓 32 秒の既存の記録をそのまま使う。元の実行の予測ファイル（`/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_recon/Eval/outputs/OneStreamer-4B/streamingbench/merged-recon2-3-4-predictions.jsonl`）の `memory_text` を、問ごとにそのまま入れる。50 本を回し直したとき、記録の文章も予測も 250/250 で一致した（2026-12-08 確認）
- 答えるモデル（OneStreamer-4B の重み）、`<LONG_TERM_VIDEO_MEMORY>` の形、質問文の作り方（`build_question_text`）、出力の上限 16 トークン、greedy デコード、採点（`score_prediction`）
- `<RECENT_VISUAL_CONTEXT>` の枠と、各フレームの前の時刻の書き方（`<12.000s>`）
- Counting 以外の質問（何も回さない。全体の数字は既存の予測の Counting の分だけを差し替えて出す）

## 3. データ

- StreamingBench Real-Time（作り直した注釈、`/mnt/HDD18TB/hayashi/data/_onestreamer_reconstructed/StreamingBench/StreamingBench.tsv`）の **Counting 193 問、動画 55 本**。すべて `mcq_letter`
- 内訳: so far の 172 問（映画の差し込み 170 問は sample_71〜103 の 33 本、ほかにレンガの色 1 問・バス 1 問）、「今見えている数」を聞く 21 問
- 人手の注釈: sample_71〜80 の 10 本（50 問）、差し込みの区間つき（`/mnt/HDD18TB/hayashi/data/_annotations/streamingbench_movie_insertions/`）。プロンプトを決めるのに使う（§5）

## 4. 実装

worktree `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window` で、`exp/record-window`（`dd41cfc`）から新しいブランチ `exp/frame-select` に切り替える（worktree は分けない、林）。公式の評価の流れ（`eval_queue.py`・`recipes.py`）と設定ファイルは変えず、`repro/framesel/` のスクリプトから `onestreamer` のモジュールを使う。Python は `/mnt/HDD18TB/hayashi/envs/onestreamer-eval`。

### 4.1 フレーム選択（質問を知らない）

- モデル: 素の Qwen3-VL-4B-Instruct（HF のキャッシュ、リビジョン `ebb281ec70b05090aa6165b016eac8ec08e71b17`）、bfloat16、greedy
- 入力の作り方は OneStreamer の記録（`caption_video.py` の `VideoCaptionSession`、`configs/streamingbench.json`）にそろえる:
  - 1 秒ごとに 1 回呼ぶ。新しく届いた 1 秒（4 fps で 4 枚）を、同じ `encode` で動画として渡す（最大 100,352 画素、2 枚ずつで 0.5 秒の区間が 2 つ、各区間の前に時刻）
  - 会話の履歴に、直近 32 秒の各秒の映像と自分の出力を残す（`context_frames` 128 と同じ）。古い秒は捨てる
  - システムプロンプトと最初のターンの指示は §4.1.1。出力の上限は 4 トークン
- 動画ごとに 0 秒から、その動画の Counting の最後の質問の時刻まで回す（55 本で約 16,600 秒）。1 秒ずつ進むので、質問の時刻にはその秒まで選び終わっている
- 判断の扱い:
  - 出力（前後の空白を除く）が `CHANGE` ならその 1 秒の**最後の 1 枚**（例: 196.75 秒）を残す。`NONE` なら残さない。それ以外は `NONE` として扱い、回数を数える
  - 動画の最初の 1 秒は、モデルを普通に呼んだうえで（履歴に入れるため）、出力に関係なく最後の 1 枚を残す
- 保存（動画ごとに 1 ファイル、JSON）: 各秒の時刻・生の出力・判断・入力トークン数・かかった時間、残した時刻の一覧、決まった形以外の回数、GPU の名前と GPU メモリの最大（`torch.cuda.max_memory_allocated`）、プロンプトの版、モデルのリビジョン。画像は保存せず、時刻だけ持つ

#### 4.1.1 選ぶ側のプロンプト（初版。10 本で直したら版を上げ、変更を実験の記録に書く）

システムプロンプト:

```text
You are a streaming shot-change detector. The video arrives one second at a time. Each user turn contains the newest one-second clip, shown as two short segments with their timestamps. Earlier turns contain the previous seconds (up to 32 seconds) and your earlier answers.
For the newest one-second clip only, decide whether a shot change happens in it.
A shot change is a cut to a different shot: a different camera view, a different scene, or a different source video. Examples: from a person talking to inserted footage, from inserted footage back to the person, between two different shots inside inserted footage, or to a still image, diagram, photo, or text card.
These are NOT shot changes: movement within the same shot (people moving or gesturing, objects moving, a slow camera pan or zoom); text or captions appearing, changing, or disappearing on top of the same shot; the screen fading to dark or black by itself.
A cut at the boundary between the previous second and the newest second counts as a change in the newest second. A gradual transition (fade or dissolve) is one change, reported in the second where the new shot first becomes clearly visible. After a dark or black screen, report a change when a different shot appears. Do not report a change that you already reported in an earlier turn.
Answer with exactly one word: CHANGE if the newest one-second clip contains a shot change, otherwise NONE.
```

最初のターンの指示（OneStreamer の `instruction` と同じく `<VIDEO_CONTEXT>` を映像に置き換える）:

```text
<VIDEO_CONTEXT>
For each new one-second clip, answer CHANGE or NONE.
```

### 4.2 答える段階（Counting の 193 問）

- 入力: 既存の `memory_text`（§2）＋選んだフレーム列（0 秒から質問の時刻まで、残した時刻すべて、古い順）＋質問
- フレームは動画の残した時刻から取り出す。**解像度は今の直近 16 枚と同じく元の画素のまま**（`recent_resize_policy='source_pixels'`、`do_resize=False`、林 2026-12-08）。1920×1080 で 1 枚約 2,040 トークンなので、90 枚なら画像だけで約 18 万トークンになる
- 枚数の上限は設けない（林）。入れた枚数・時刻・入力トークン数を記録する
- **GPU メモリを問ごとに測る**（林、特に答える段階）: 問ごとに `torch.cuda.reset_peak_memory_stats()` してから答え、`max_memory_allocated` と `max_memory_reserved`、入れた枚数、画像のトークン数、入力トークン数、答える時間を保存する
- GPU メモリが足りずに失敗した問（OOM）は、その問の枚数・トークン数とエラーを記録して次の問へ進む。**解像度を下げる・枚数を減らすなどの代わりの処理は入れない**。OOM が出たら結果とあわせて林に相談する
- `engine.py` の `answer` に、`<RECENT_VISUAL_CONTEXT>` の説明の文を渡せる引数を足す（渡さないときは今と全く同じ文）
- システムプロンプト（`MEMORY_QA_SYSTEM` を元に、2・3 段落目を差し替え。新しい定数として足し、元の定数は変えない）:

```text
You answer a multiple-choice question about a video after the observation period has ended.
You receive two evidence sources:
1. A causal textual memory produced while the video was playing, without access to the current question. It may be incomplete or imperfect.
2. Key frames selected while the video was playing, without access to the current question. A frame was kept each time the shot changed (a cut to a different view, scene, or source video), from the beginning of the video up to the question time, ordered from oldest to newest with timestamps. The screen stayed in the same shot between consecutive key frames, so the last key frame shows the shot on screen at the question time.
A single continuous segment (for example, an inserted clip) can contain several cuts, so several consecutive key frames may belong to the same segment. Use the content and timestamps of the frames to tell segments apart.
Use the key frames as the main evidence for what appeared on screen and when. Use the memory for details that the key frames do not show.
Base the answer only on the supplied memory and frames, select the single best option, and output only its option letter.
```

- `<RECENT_VISUAL_CONTEXT>` の説明の文:

```text
The following key frames were kept each time the shot changed, from the beginning of the video to the question time, ordered from oldest to newest.
```

このあとに、今の文と同じ解像度の一文（"They retain their decoded source pixels; only minimal border padding may be added to align them to the model patch grid."）を続ける（解像度が今と同じなので）。

- 確認用に、同じスクリプトで「直近 16 枚＋元のシステムプロンプト」でも答えられるようにし、既存の予測と一致するかを見る（§6）

### 4.3 まとめ

`repro/framesel/` に集計のスクリプトを置き、次を小数第 2 位で出す（11/27 MTG）:

- 正答率: Counting 193 問、so far 172 問、映画の差し込み 170 問（33 本）、そのうち人手で見た 10 本を除く 23 本の問、「今見えている数」の 21 問。比べる相手は既存の予測（窓 32 秒）と記録なし（`nomem16`）
- 全 2,500 問の正答率（Counting だけ差し替え）
- フレーム選択: 動画 1 秒あたりの処理時間、1 回の時間の分布、入力トークン、GPU メモリの最大、残した枚数（動画ごと、質問の時刻ごと）、決まった形以外の回数
- 答える段階: 入れた枚数、入力トークン数、GPU メモリの最大（問ごと。枚数・トークン数との関係を図にする）、答える時間、OOM の問の数
- 記録は既存の値（`win32-50-full` の GPU メモリの最大、記録を 1 回書く時間）を分けて載せる

## 5. 進め方

1. 実装し、短い試走（1 本の最初の 60 秒など）で、入力の形（履歴が 32 秒で切れること、時刻の付き方）と出力の保存を確かめる
2. **人手で見た 10 本（sample_71〜80）でフレーム選択を回す**。林の注釈の差し込みの始まり・終わり（±1.5 秒）を拾えた割合、差し込みの外で残した枚数、残した枚数の合計を出し、2026-12-06 の画素の差の見積もり（しきい値 0.2 で 70/70）と並べる。プロンプトを直したら版を上げて回し直す
3. **10 本の結果を林に見せ、55 本すべてに進むかを林が決める**（B2）
4. 55 本でフレーム選択を回し、193 問で答え、§4.3 の表を作る
5. 実験の記録は `experiments/2026-12-08-onestreamer-v2-frame-select.md` に書く

## 6. 確かめること（実装の成功）

- [ ] 試走で、各秒の入力の履歴が直近 32 秒（32 ターン以下）で、時刻が OneStreamer の記録と同じ形になっていること
- [ ] 「直近 16 枚＋元のシステムプロンプト」で答えた 193 問の予測が、既存の予測と一致する割合を報告する（一致しなければ、その割合と例を報告し、先へ進む前に林に相談する）
- [ ] 答えるときに入る `memory_text` が、既存の予測のものと 193/193 で同じであること
- [ ] 10 本の結果（§5 の 2）と、55 本・193 問の表（§4.3）ができていること

科学的な結果（上がるか下がるか）は、どちらでも報告する。

## 7. 実行

- サーバー 139（RTX A6000、48 GB）の GPU を使う。**サーバーが混んでいて、1 枚しか使えないこともある（2026-12-08 時点では 1 枚も空いていない）**。使う GPU の数は起動のときに指定し、1 枚でも回せるようにする（2 枚以上なら動画単位で分ける）。使う前に空きを確かめ、tmux で回す
- run-id: `fsel-p<版>-10`（10 本）、`fsel-p<版>-all`（55 本）。出力は worktree の `Eval/outputs/OneStreamer-4B/streamingbench/<run-id>/` の下に、フレーム選択（`select/`）と答える段階（`answer/`）を分けて置く（git の追跡外）。止まったら、済んだ動画・問を読み飛ばして続きから回る。GPU が空いた分だけ少しずつ回せる
- 時間の見込み（推定）: フレーム選択は出力が 1 語なので、記録（動画 1 秒あたり 1.59 秒）より速いはず。55 本・約 16,600 秒を GPU 1 枚で数時間（4 枚なら 2 時間前後）。答える段階は 193 問で、元の画素の枚数が多い問ほど重い
- GPU がないあいだは、コードを書くところまで進める（試走は GPU が空いてから）
- **10 本と 55 本の実行は、それぞれ林の指示を受けてから始める**

## 8. 対象外

- 記録の回し直し、記録とフレーム選択を同時に動かしたときの測定（必要になったら別に行う、林）
- Counting 以外の質問、OVO-Bench REC、予習
- アブレーション（window を短くする、VLM → 画素の差など）。上がってから別に決める
- 数え方を段階に分けること（1 枚ずつ判定する、残った枚数を数えるなど）
- 「今見えている数」の 21 問の動画を人手で見ること（今後、林）

## 9. 未決（approved の前に決めたもの）

- ~~B1 答えるときのフレームの解像度~~ → 決定（2026-12-08、林）: **元の画素のまま**（§4.2）。12/06 の「`max_pixels=100352` の範囲」は AI の説明の誤り（今の直近 16 枚は元の画素のまま入っている。Counting 193 問で 1920×1080 が 141 問、1280×720 が 51 問、16 枚で画像 32,640 トークン）に基づいていたので決め直した
- ~~B2 10 本のあと 55 本に進む条件~~ → 決定（2026-12-08、林）: **10 本の結果を林が見て決める**（数値のしきい値は置かない）

non-blocking（実装者が既存の書き方に合わせて決めてよい）:

- ブランチ名 `exp/frame-select`、ディレクトリ名 `repro/framesel/`、保存の JSON のキー名
- 動画ごとの GPU への振り分け方

## 10. 変更履歴

- 2026-12-08: draft を作成
- 2026-12-08: B1 を決定（答えるときの解像度は元の画素のまま、林）。答える段階の GPU メモリを問ごとに測ること、OOM の扱い、GPU 1 枚でも回せることを追加（林: サーバーが混んでいて 1 枚しか使えないこともある。今は 1 枚も使えない）
- 2026-12-08: B2 を決定（10 本の結果を林が見て決める）。林の承認で approved（「その形で。GPU を動かす段階の前まで実装を進めて」）。実装は GPU を使う実行の前まで
- 2026-12-08: GPU を使う前までを実装（`2026_11_hayashi_onestreamer_window` の `exp/frame-select`、commit `0aea45d`）。`engine.py` の `answer` に `recent_description`（渡さないときは今と同じ文）、`prompts.py` に `KEY_FRAME_QA_SYSTEM`・`KEY_FRAME_DESCRIPTION` を追加。`repro/framesel/` に `common.py`・`select_frames.py`・`answer.py`（`--mode v2 / baseline16`）・`eval_select.py`・`summarize.py`・`run.sh`（`GPUS=0` の 1 枚から）。GPU を使わずに確かめたこと（モデルは固定の返事を返す代わりのもの）: フレーム選択の履歴が 32 秒で切れる（40 秒回して 33 秒目から 32 ターン、映像は 8〜40 秒）、1 回の入力は約 7,400 トークン、会話の形は OneStreamer の記録と同じ（指示は履歴の最初のターンに付く）、決まった形以外の出力は NONE 扱いで数える、最初の 1 秒は残る。答える段階の baseline16 の入力トークンが既存と一致（sample_72 の 810 秒の問で 18,161、画像 14,720）、選ぶときと答えるときのフレームが画素まで同じ、v2 で 1280×720 の 90 枚を入れると入力 87,244 トークン（1920×1080 ならその約 2 倍）。照合・まとめのスクリプトは代わりの結果で動いた。GPU での試走・10 本・55 本は未実施
- 2026-12-08: 139 の GPU 2 が空いた 06:39 に試走したが、フレームを選ぶモデルの読み込みで止まった（HF のキャッシュはスナップショットのリンク先の重みが消えていた）。`2026_10_public_text_memory_baselines/models/Qwen3-VL-4B-Instruct` の重み 2 つの sha256 がキャッシュに記録された ebb281e の値と一致し、ほかのファイルもスナップショットと同じことを確かめて、こちらから読むように変えた（commit `bfbef6b`）。モデルの中身は変わらない。06:43 に同じ順番（試走 → 10 本）で回し直し
