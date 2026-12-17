---
date: 2026-12-18
project: agentic-streaming-videoqa
type: meeting-materials
topic: Counting の QA の実例の元データ（動画のパス、図の元画像、正解回数ごとの問題数）
status: draft
target_meeting: null
notion_url: null
notion_export: null
tags: [meeting-materials, counting, streamingbench, ovo-bench, rec, sources]
---

# Counting の QA の実例の元データ（2026-12-18）

[実例の資料](2026-12-18-counting-qa-examples.md)の元になった動画・画像・集計の場所をまとめた。新しい推論は回していない。

- パスはすべて **139**（`139-741GE-TNRT`、10.10.40.139）のもの。143 のパスは、そう書いたところだけ
- 「実在確認済み」は、2026-12-18 に 139 でファイルがあることと大きさを確かめたもの

## 1. 動画と画像の場所

### 1.1 StreamingBench の 8 本の元動画（139、実在確認済み）

予測ファイルに書かれたパス（`…/_onestreamer_reconstructed/StreamingBench/videos/sample_N_real.mp4`）は、リンクをたどると次の実体になる。`videos` のフォルダが `/mnt/HDD18TB/hayashi/data/StreamingBench/videos` へのリンクで、その中の各ファイルも実体へのリンク。

| 動画 | 実体のパス（139） | バイト | fps | フレーム数 | 大きさ |
|---|---|---|---|---|---|
| sample_73_real | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_73/video.mp4` | 108,003,058 | 23.976 | 18,120 | 1280×720 |
| sample_74_real | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_74/video.mp4` | 66,571,023 | 23.976 | 12,131 | 1280×720 |
| sample_76_real | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_76/video.mp4` | 59,417,697 | 23.976 | 10,759 | 1280×720 |
| sample_79_real | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_79/video.mp4` | 95,958,519 | 29.970 | 15,769 | 1280×720 |
| sample_80_real | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_80/video.mp4` | 77,864,151 | 29.970 | 13,387 | 1280×720 |
| sample_83_real | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_83/video.mp4` | 131,197,585 | 29.970 | 15,583 | 1920×1080 |
| sample_87_real | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_87/video.mp4` | 195,443,639 | 29.970 | 21,054 | 1920×1080 |
| sample_98_real | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_98/video.mp4` | 165,330,852 | 29.970 | 17,476 | 1920×1080 |

- リンクの側のパス（どちらでも開ける）: `/mnt/HDD18TB/hayashi/data/StreamingBench/videos/sample_N_real.mp4`、`/mnt/HDD18TB/hayashi/data/_onestreamer_reconstructed/StreamingBench/videos/sample_N_real.mp4`
- fps・フレーム数・大きさは cv2 で読んだ値
- 143 にも同じ 8 本がある: `/mnt/HDD10TB-2/hayashi/data/streamingbench_counting/videos/sample_N_real.mp4`（x4 の判定はこちらを読んだ）。8 本ともバイト数が 139 と一致した（中身のハッシュは比べていない）

**全動画の ID → パスの CSV**: [figures/2026-12-18-qa-sources/streamingbench_video_paths_139.csv](figures/2026-12-18-qa-sources/streamingbench_video_paths_139.csv)

- Real-Time の 2,500 問の予測ファイルに出てくる動画 499 本。列は `video_id`・予測ファイルのパス・実体のパス・あるか・バイト
- 499 本とも 139 に実在した（`videos` のフォルダには 500 個のファイルがあるが、予測ファイルに出てくるのは 499 本）

### 1.2 既存の図に使われた秒と元画像

#### sample_80 の 242 秒の問（streamingbench-realtime-2472）の図

- 図: [experiments/figures/2026-12-11-v2-case-sample-80-242.png](../experiments/figures/2026-12-11-v2-case-sample-80-242.png)（元は `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window/Eval/outputs/OneStreamer-4B/streamingbench/fsel-p1-all/analysis/cases/figures/sample_80_242.png`）
- 使った秒: v2 が 242 秒までに残した 12 個の時刻 **0.75, 82.75, 97.75, 99.75, 102.75, 105.75, 108.75, 113.75, 116.75, 119.75, 122.75, 124.75 秒**（`/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window/Eval/outputs/OneStreamer-4B/streamingbench/fsel-p1-all/select/sample_80_real.json` の `kept_times` のうち 242 以下）
- 作り方: `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window/repro/framesel/case_figures.py`。docstring では「動画から ffmpeg でその時刻の 1 枚を取り出したもの（答えるときに入れた元の画素の画像を縮小）」
- 1 枚ずつの画像ファイルは見つからなかった（一覧の 1 枚の png だけ）。元画像は動画 `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_80/video.mp4` と上の時刻
- この問: 選択肢 A. 2. / B. 3. / C. 6. / D. 4.、正解 A（2）、元の OneStreamer B（3）、v2 6（[v2 のまとめ](../experiments/2026-12-11-onestreamer-v2-results-summary.md)）

#### 設問 0069（sample_83、333 秒）の 9 枚

- 図: [experiments/figures/2026-12-15-vlm-s1-realtime-0069.jpg](../experiments/figures/2026-12-15-vlm-s1-realtime-0069.jpg)
- 使った秒: x4 の判定で 333 秒より前の no → yes **13, 66, 102, 130, 152, 173, 204, 245, 307 秒**（図の Frame 1〜9 の見出しの秒と同じ）
- フレーム番号（floor(秒 × 29.97)、x4 の置き換えの `read_frames_at` と同じ取り方の場合）: 389, 1978, 3056, 3896, 4555, 5184, 6113, 7342, 9200
- 元の画像ファイル・図を作ったスクリプトは、139 のリポジトリと outputs の中に見つからなかった（未確認）。元画像は動画 `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_83/video.mp4` と上の秒
- この問: 選択肢 A. 9. / B. 5. / C. 8. / D. 6.、正解 A（9）、元の OneStreamer C（8）

#### 誤検出 15 枚（x4 の判定で注釈の外の no → yes）

- 図: [experiments/figures/2026-12-15-x4-not-in-annotation-15.jpg](../experiments/figures/2026-12-15-x4-not-in-annotation-15.jpg)
- 元の画像（一覧の 1 枚）: `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting/outputs/2026-12-15_19-45-28_x4_vlm_s3_8b_losses/far_events.jpg`（1 枚ずつの画像ファイルはない）
- 15 回の決め方のログ: `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting/outputs/2026-12-15_18-02-26_x4_vlm_s1_analysis/rising_events.json` の `x4` のうち `cls` が `far` のもの（作ったスクリプトは [analyze.py](../experiments/2026-12-15-vlm-choice-s1-analysis/analyze.py)）
- 秒の判定の元: `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting/outputs/2026-12-14_17-10-09_x4_all/judge/<動画>.json`

| # | 動画 | 秒 | 動画の実体（139） |
|---|---|---|---|
| 1 | sample_73_real | 98 | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_73/video.mp4` |
| 2 | sample_74_real | 297 | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_74/video.mp4` |
| 3 | sample_76_real | 334 | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_76/video.mp4` |
| 4 | sample_79_real | 280 | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_79/video.mp4` |
| 5・6 | sample_85_real | 331, 366 | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_85/video.mp4` |
| 7〜11 | sample_87_real | 229, 237, 240, 344, 356 | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_87/video.mp4` |
| 12 | sample_91_real | 263 | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_91/video.mp4` |
| 13 | sample_95_real | 127 | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_95/video.mp4` |
| 14 | sample_97_real | 199 | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_97/video.mp4` |
| 15 | sample_98_real | 253 | `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_98/video.mp4` |

- sample_85・91・95・97 の実体も CSV で実在を確かめた
- **注意**: 照合の表（`…/2026-12-14_17-10-09_x4_all/analysis/all.md`）の「外の no → yes」は決め方が違い、22 回になる（区間の前後 1 秒の外ならすべて外とする）。all.md では sample_96 の 96・98・102・113 秒と sample_97 の 102・111・120・174 秒も外に入り、sample_91 の 263 秒は入らない。図の 15 枚は rising_events.json の分け方（始まりより後の区間の中は late）による。[実例の資料](2026-12-18-counting-qa-examples.md)の「誤検出」「重複保持」は all.md の決め方で、例の 0511（sample_73 の 98 秒）と 0061（sample_98 の 62 秒）はどちらの決め方でも同じ扱いになる

## 2. 正解の回数ごとの問題数

設問単位で数えた（1 問 1 行）。正答数は元の OneStreamer の答えから。

### 2.1 StreamingBench 映画の差し込み 170 問

元の OneStreamer = 記録＋直近 16 枚、窓 32 秒（Real-Time 86.28 の実行）。

| 正解の回数 | 問 | 元の OneStreamer の正答 |
|---|---|---|
| 0 | 56 | 56 |
| 1 | 8 | 0 |
| 2 | 9 | 4 |
| 3 | 11 | 7 |
| 4 | 22 | 9 |
| 5 | 21 | 1 |
| 6 | 14 | 7 |
| 7 | 12 | 3 |
| 8 | 6 | 0 |
| 9 | 6 | 2 |
| 10 | 2 | 0 |
| 11 | 1 | 1 |
| 12 | 1 | 1 |
| 13 | 1 | 1 |
| 計 | 170 | 92 |

- 最大は 13 回。正答の計 92 は、これまでの記録（92/170）と一致する

### 2.2 OVO-Bench REC 698 問

REC は選択肢なしで、数字の一致で採点する。元の OneStreamer の 3 つの条件を並べた。

| 正解の回数 | 問 | 記録＋直近 16 枚 | 直近 16 枚だけ | 記録だけ |
|---|---|---|---|---|
| 0 | 45 | 13 | 9 | 23 |
| 1 | 143 | 121 | 126 | 92 |
| 2 | 122 | 69 | 40 | 56 |
| 3 | 106 | 34 | 15 | 46 |
| 4 | 78 | 4 | 7 | 8 |
| 5 | 82 | 8 | 3 | 6 |
| 6 | 46 | 2 | 0 | 3 |
| 7 | 31 | 0 | 0 | 2 |
| 8 | 25 | 2 | 0 | 6 |
| 9 | 17 | 0 | 0 | 0 |
| 10 | 3 | 0 | 0 | 0 |
| 計 | 698 | 253 | 200 | 242 |

- 最大は 10 回。正答の計は 36.25% / 28.65% / 34.67% で、これまでの記録（[v2 のまとめ](../experiments/2026-12-11-onestreamer-v2-results-summary.md)の 6 章）と一致する。回数 0〜1 は 188 問、2 以上は 510 問でこれも一致する
- 本番の数字は「記録＋直近 16 枚」

### 2.3 集計ファイル（139）

| 中身 | パス |
|---|---|
| 集計の出力 | `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting/outputs/2026-12-18_04-18-06_qa_sources/`（`movie170_gt_distribution.csv`・`rec698_gt_distribution.csv`・`streamingbench_video_paths_139.csv`・集計に使った `sources.py`。git の追跡外） |
| 同じ CSV の写し | [figures/2026-12-18-qa-sources/](figures/2026-12-18-qa-sources/) |
| 映画 170 問の元 | `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_recon/Eval/outputs/OneStreamer-4B/streamingbench/merged-recon2-3-4-predictions.jsonl`（質問文が映画の差し込みの問のもの。正解の回数は正解の選択肢の数字、正答は `hit`） |
| REC 698 問の元 | `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window/Eval/outputs/_analysis/2026-12-11_13-48-18-rec-viewer/data.json`（`gt`、`mem16_hit`・`r16_hit`・`mem_hit`）。さらにその元は `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_recon/Eval/outputs/OneStreamer-4B/ovobench/recon-fwd-full/`（memory・recent16）と `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_recon/Eval/outputs/_analysis/2026-11-11_09-53-03-noframe/`（記録だけ） |

## 3. 実フレームの個別画像

[実例の資料](2026-12-18-counting-qa-examples.md)の 4 問の秒のフレームを、1 枚ずつ jpg にした（2026-12-18、139 で切り出し）。

- 取り方は x4 の置き換えの `read_frames_at`（`/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window/repro/framesel/answer.py`）と同じ: フレーム番号 floor(秒 × fps)、cv2、元の画素（縮小なし）。jpg の品質 92
- 保持した 8 枚のフレームの時刻は、p2 の出力の `frame_timestamps` と小数第 3 位まで一致した
- 0061 の 60・61 秒は保持していない秒（x4 の判定は no）。比べるために切り出した
- 一覧: [figures/2026-12-18-qa-sources/frames.csv](figures/2026-12-18-qa-sources/frames.csv)（ファイル名・設問・動画・秒・フレーム番号・時刻・大きさ・動画のパス）
- 切り出したスクリプト: `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting/outputs/2026-12-18_04-18-06_qa_sources/extract_frames.py`

| 設問 | 動画 | 秒 | x4 の判定 | ファイル | フレーム番号 | 時刻 | 大きさ |
|---|---|---|---|---|---|---|---|
| realtime-2335 | sample_74_real | 145 | 保持 | [2335_sample_74_real_145s.jpg](figures/2026-12-18-qa-sources/2335_sample_74_real_145s.jpg) | 3476 | 144.978 | 1280×720 |
| realtime-2335 | sample_74_real | 190 | 保持 | [2335_sample_74_real_190s.jpg](figures/2026-12-18-qa-sources/2335_sample_74_real_190s.jpg) | 4555 | 189.981 | 1280×720 |
| realtime-0061 | sample_98_real | 49 | 保持 | [0061_sample_98_real_049s.jpg](figures/2026-12-18-qa-sources/0061_sample_98_real_049s.jpg) | 1468 | 48.982 | 1920×1080 |
| realtime-0061 | sample_98_real | 60 | no | [0061_sample_98_real_060s.jpg](figures/2026-12-18-qa-sources/0061_sample_98_real_060s.jpg) | 1798 | 59.993 | 1920×1080 |
| realtime-0061 | sample_98_real | 61 | no | [0061_sample_98_real_061s.jpg](figures/2026-12-18-qa-sources/0061_sample_98_real_061s.jpg) | 1828 | 60.994 | 1920×1080 |
| realtime-0061 | sample_98_real | 62 | 保持（重複） | [0061_sample_98_real_062s.jpg](figures/2026-12-18-qa-sources/0061_sample_98_real_062s.jpg) | 1858 | 61.995 | 1920×1080 |
| realtime-0065 | sample_83_real | 13 | 保持 | [0065_sample_83_real_013s.jpg](figures/2026-12-18-qa-sources/0065_sample_83_real_013s.jpg) | 389 | 12.980 | 1920×1080 |
| realtime-0511 | sample_73_real | 98 | 保持（誤検出） | [0511_sample_73_real_098s.jpg](figures/2026-12-18-qa-sources/0511_sample_73_real_098s.jpg) | 2349 | 97.973 | 1280×720 |
| realtime-0511 | sample_73_real | 115 | 保持 | [0511_sample_73_real_115s.jpg](figures/2026-12-18-qa-sources/0511_sample_73_real_115s.jpg) | 2757 | 114.990 | 1280×720 |
| realtime-0511 | sample_73_real | 175 | 保持 | [0511_sample_73_real_175s.jpg](figures/2026-12-18-qa-sources/0511_sample_73_real_175s.jpg) | 4195 | 174.966 | 1280×720 |

- x4 の判定そのもの（Qwen3-VL-4B）は、同じフレームを `min_pixels 3136`・`max_pixels 100352` に縮小して見ている。ここの画像は縮小前
- 0511 の 98 秒の画像は、既存の[誤検出 15 枚の図](../experiments/figures/2026-12-15-x4-not-in-annotation-15.jpg)の 1 枚目と同じ絵だった（目で比べた）

## 4. プロンプトの全文・コード・計測値

### 4.1 どの文が「実際に送った文」か

| 段階 | 全文の出どころ | 実際に送った文として確かめたか |
|---|---|---|
| x4 の判定 | 判定の出力（`judge/<動画>.json` の `config.chat_text`）に、chat template を通した後の文がそのまま残っている | 確かめた（下の全文はそのファイルから写した） |
| 文章記録・元の OneStreamer・p2・p2-nomem | コードの定数と組み立ての関数から写した | 組み立て後の文を保存したファイルはない。p2・p2-nomem は 12/17 に組み立てた文をモデルを呼ばずに出して目で確かめたが（実行の記録）、その出力は残していない。文章記録と元の OneStreamer は組み立て後の文を見ていない（未確認） |

- 画像は `[画像]`、文の差し込み口は `{…}` と書いた
- 元の OneStreamer・p2・p2-nomem の user は、文と画像を別々の要素として並べた一覧（`engine.answer`）。要素のあいだに何が入るか（改行の有無）は Qwen3-VL の chat template による。下では要素ごとに改行して書いた（要素のつなぎ方は未確認）

### 4.2 コードの場所（139）

| 段階 | コード | 版 |
|---|---|---|
| 文章記録 | `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_recon/Eval/Proactive_Eval/OneStreamer/src/onestreamer/`: `prompts.py`（`V50_TRAINING_CAPTION_SYSTEM`・`CAPTION_CONTROL_PROTOCOLS`）、`caption_video.py`（`VideoCaptionSession`）、`caption_optimized.py`（境界の `<STREAM_END>`）、`cache.py`（`load_or_create_shared_caption`）、`memory.py`（記録の文の書式）。設定 `…/OneStreamer/configs/streamingbench.json` | recon の worktree の `f0a610b`（公開コードのまま） |
| 元の OneStreamer の答え | 同じ場所の `local_runner.py`（`engine.answer` の呼び出し）、`engine.py`（`answer`）、`ovobench.py`（`build_question_text`・`POST_PROMPT`）、`prompts.py`（`MEMORY_QA_SYSTEM`・`MEMORY_DIRECT_QA_SYSTEM`・`MEMORY_PREAMBLE`） | 同上。予測は `recon2-full`・`recon3-full`・`recon4-full` を合わせた `merged-recon2-3-4-predictions.jsonl` |
| x4 の判定 | `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting/sbcount/judges/qwen_yesno.py`、`scripts/run_judge.py` | 判定の実行に記録された commit `628a0aa8d7ee6f353f06c965b4dc0f04f2fd068b` |
| p2・p2-nomem | `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window/repro/framesel/answer.py`（`--mode x4 --x4-prompt p2 / p2-nomem`）、同じ worktree の `Eval/Proactive_Eval/OneStreamer/src/onestreamer/prompts.py`（`MOVIE_CANDIDATE_QA_SYSTEM`・`MOVIE_CANDIDATE_DESCRIPTION`・`MOVIE_CANDIDATE_QUESTION_PREFIX`）と `engine.py` | ブランチ `exp/frame-select`。p2 は `053b17b`、p2-nomem は `8f30cea` で回した（実行の記録より） |

- `MEMORY_QA_SYSTEM` と `engine.answer` は、recon と window の worktree で同じ（window は p2 用の定数と、`recent_description` の引数を足しただけ。diff で確かめた）

### 4.3 文章記録（OneStreamer-4B、質問を知らずに動画を流しながら書く）

設定（`configs/streamingbench.json`。recon2 の実行の `manifest.json` にも同じ値が残っている）: 4 fps、1 秒ごとに 1 回の更新、履歴は `context_frames` 128 枚（= 32 回 = 32 秒）、`min_pixels` 3136・`max_pixels` 100352、出力の上限 128 トークン、貪欲、bf16。同じ動画の問は 1 本の記録を共有する（`share_timeline_by_video`）。

**system**（`V50_TRAINING_CAPTION_SYSTEM`）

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

**user**（履歴に残っている一番古い回だけ、指示の文の `<VIDEO_CONTEXT>` を映像に置き換える。ほかの回は映像だけ。各回の後ろにモデルの返事が assistant として続く）

```text
<VIDEO_CONTEXT>
Continuously observe the video, use </Observe> for completed visual details, and use </Summary> to summarize each completed semantic segment.
```

`<VIDEO_CONTEXT>` に入る 1 回分の映像（1 秒・4 枚。OneStreamer-4B の `temporal_patch_size` が 2 なので、2 枚ずつ 1 つの塊になる）:

```text
<{2 枚の時刻の平均:.1f} seconds><|vision_start|><|video_pad|>…<|vision_end|><{2 枚の時刻の平均:.1f} seconds><|vision_start|><|video_pad|>…<|vision_end|><{開始:.1f}-{終了:.1f} seconds>
```

- 質問の時刻の境目で、最後の返事が `</Observe>`（種類 response）だったときだけ、user に `<STREAM_END>` を 1 回送る（`flush_summary`、`caption_optimized.py` の `finalize_caption_boundary`）
- `OVERALL_SUMMARY_INSTRUCTION`（全体の要約を頼む文）は prompts.py にあり、記録のキャッシュの設定にも書かれるが、この経路のコード（`caption_optimized.py`・`caption_video.py`）では送っていない（コードを読んだ範囲）

**答えるときに渡す記録の書式**（`memory.py`、`MEMORY_PREAMBLE`。上限 12,000 トークン）

```text
<LONG_TERM_VIDEO_MEMORY>
This memory contains only observations generated before the question time.
Times are relative to the beginning of the evaluated video clip.
<SEMANTIC_SUMMARIES>
[{…}s-{…}s] [{区間}] {要約の文}
</SEMANTIC_SUMMARIES>
<EVENT_CAPTIONS>
[{…}s-{…}s] [{時刻か区間}] {観測の文}
</EVENT_CAPTIONS>
</LONG_TERM_VIDEO_MEMORY>
```

### 4.4 x4 の判定（Qwen3-VL-4B-Instruct、1 秒 1 枚、履歴なし）

設定（判定の出力の `config`）: モデル `/mnt/HDD10TB-2/hayashi/data/models/Qwen3-VL-4B-Instruct`（143 の場所。revision `ebb281ec70b05090aa6165b016eac8ec08e71b17`）、`min_pixels` 3136・`max_pixels` 100352、出力の上限 4 トークン、貪欲、bf16、flash_attention_2、バッチ 1。

**実際に送った文**（`judge/sample_73_real.json` の `config.chat_text`。33 本で同じ）

```text
<|im_start|>system
You are a frame classifier. Your task is to look at a single frame from a lecture video and decide whether the frame is part of a movie clip inserted into the lecture. Answer with only yes or no.<|im_end|>
<|im_start|>user
<|vision_start|><|image_pad|><|vision_end|>A movie scene is footage from a film: a photographed or animated shot in which actors or animated characters appear in the story world of the film, with cinematic framing and lighting. It is often shown in widescreen with black bars at the top and bottom.
The lecture also inserts other material that is not a movie scene: pages of text (including a film script), notes, diagrams, title cards, photos of sets or of filmmaking, and recordings of people teaching or talking to the camera.

Answer yes if the frame shows a movie scene.
Answer no if the frame shows the man explaining in front of the whiteboard, or any other material that is not a movie scene.

Is this frame part of an inserted movie clip? Answer yes or no.<|im_end|>
<|im_start|>assistant
```

- 33 本の `config.chat_text` を比べ、1 種類だけだった（33 本で同じ文）

### 4.5 元の OneStreamer の答え（記録＋直近 16 枚）

設定: OneStreamer-4B、直近 16 枚（1 fps、質問の時刻から遡る、元の画素）、出力の上限 16 トークン、貪欲。

**system**（選択肢のある問。StreamingBench はすべてこれ。`MEMORY_QA_SYSTEM`）

```text
You answer a multiple-choice question about a video after the observation period has ended.
You may receive two evidence sources:
1. A causal textual memory produced while the video was playing, without access to the current question. It may be incomplete or imperfect; use it to recover earlier events.
2. Recent video frames from immediately before the question time, ordered from oldest to newest. Use them for the latest visual state.

Use the recent frames as stronger evidence when they conflict with the textual memory. Base the answer only on the supplied memory and frames, select the single best option, and output only its option letter.
```

**user**（要素ごとに改行して書いた）

```text
{記録の文（4.3 の書式）}
<RECENT_VISUAL_CONTEXT>
The following frames are ordered from oldest to newest. They retain their decoded source pixels; only minimal border padding may be added to align them to the model patch grid.
<{時刻:.3f}s>
[画像]
…（16 枚）
</RECENT_VISUAL_CONTEXT>
Question:
{質問}
Options:
A. {…}
B. {…}
C. {…}
D. {…}
Answer with ONLY the single uppercase letter of the correct option.
Best option:(
```

- OVO-Bench REC（選択肢なし）は system が `MEMORY_DIRECT_QA_SYSTEM`（1 文目が「a question」、最後の文が「Follow the response format requested by the question exactly and output only the requested answer.」）で、`Question:` 以降の代わりに問の原文（[実例の資料](2026-12-18-counting-qa-examples.md)の REC の原文）がそのまま入る

### 4.6 p2（x4 の置き換え、記録あり）

設定: OneStreamer-4B、映画の差し込みの 170 問だけ。フレームは x4 の no → yes の秒を 1 枚ずつ（0〜15 枚、元の画素）、出力の上限 16 トークン、貪欲、bf16、flash_attention_2。

**system**（`MOVIE_CANDIDATE_QA_SYSTEM`）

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

**user**

```text
{記録の文（元の OneStreamer の予測ファイルの memory_text をそのまま）}
<RECENT_VISUAL_CONTEXT>
The following frames are candidates for movie clips inserted into this person's explanation, from the beginning of the video to the question time, ordered from oldest to newest. Each frame was taken at a moment when the video switched from the lecture to something else, so the number of frames is the largest possible number of insertions. They retain their decoded source pixels; only minimal border padding may be added to align them to the model patch grid.
<{時刻:.3f}s>
[画像]
…（保持した枚数。0 枚の問では何も入らない）
</RECENT_VISUAL_CONTEXT>
Count the candidate frames above as described in the system prompt, and choose the option closest to that count.
Question:
How many times in total have movie clips been inserted during this person's explanation so far?
Options:
A. {…}
B. {…}
C. {…}
D. {…}
Answer with ONLY the single uppercase letter of the correct option.
Best option:(
```

### 4.7 p2-nomem（p2 から記録だけを外した確かめ）

system・フレーム・足した 1 文・質問と選択肢は p2 と同じ。保持 1 枚以上の 114 問だけ。user の最初の要素（記録の文）だけが次に替わる（`engine.answer` に記録を渡さないと入る、公式の記録なしと同じ文）。

```text
<LONG_TERM_VIDEO_MEMORY>None for this ablation.</LONG_TERM_VIDEO_MEMORY>
```

### 4.8 実測の GPU メモリと時間

| 段階 | 測った範囲 | GPU（マシン） | 時間 | GPU メモリの最大 |
|---|---|---|---|---|
| 文章記録 | 動画 1 本の記録を、最後の質問の時刻まで作る時間（記録のキャッシュの `runtime_seconds`）。映画の差し込みの 33 本 | 139 の RTX A6000（GPU 0〜3 で並べて回した。どの本がどの GPU かは未確認） | 1 本の中央値 498.9 秒・最大 1,143.7 秒、33 本の計 17,730.8 秒（動画 12,338 秒ぶん。動画 1 秒あたりの中央値 1.44 秒） | 未確認（記録していない） |
| x4 の判定 | 動画 1 本ぶんの判定（動画を開いてから、最後の質問の時刻までの 1 秒 1 枚をすべて判定し終えるまで。`run_judge.py`）。33 本 | 143 の RTX A4000 | 1 本の中央値 162.8 秒・最大 335.9 秒、計 5,672.6 秒（12,338 枚。1 枚あたりの中央値 0.48 秒） | 確保（allocated）の最大 8,542 MiB（33 本とも同じ値。本ごとにリセット） |
| 元の OneStreamer の答え | 1 問の `engine.answer` だけ（記録の文の組み立てと 16 枚の読み出しの後から、答えが出るまで。`local_runner.py`） | 139 の RTX A6000 | 映画 170 問: 中央値 10.35 秒・最大 11.39 秒。Real-Time 2,500 問: 中央値 10.51 秒・最大 14.41 秒 | 未確認（予測ファイルに残っていない）。入力トークンは映画 170 問で中央値 33,295・最大 35,718 |
| p2 | 1 問の `engine.answer` だけ（フレームの読み出しの後から。`answer.py`）。170 問 | 139 の RTX A6000（GPU 0） | 中央値 1.11 秒・最大 7.33 秒、計 292.5 秒 | 確保の最大: 中央値 9,876 MiB・最大 15,141 MiB（問ごとにリセット）。予約（reserved）の最大 17,456 MiB。入力トークンは中央値 5,854・最大 27,282 |
| p2-nomem | p2 と同じ。114 問 | 139 の RTX A6000（GPU 0） | 中央値 1.94 秒・最大 6.75 秒、計 263.0 秒 | 確保の最大: 中央値 10,616 MiB・最大 14,677 MiB。予約の最大 16,440 MiB。入力トークンは中央値 8,720・最大 25,139 |

- 値は各出力ファイルの `runtime_seconds`・`peak_gpu_memory_mb`（`torch.cuda.max_memory_allocated`）・`peak_gpu_reserved_mb`（`max_memory_reserved`）を数えたもの。重みの読み込みの時間はどれにも入っていない
- 予約の最大が多くの問で同じ値なのは、PyTorch が確保したキャッシュを問をまたいで持ち続けるためと見ている（AI の読み、未確認）
- p2-nomem が p2 より遅く入力トークンが多いのは、保持 0 枚の 56 問（画像なしで速い）を含まないから。同じ 114 問どうしでは比べていない
- 文章記録の時間は、元の OneStreamer の答えの時間とは別（答えの時間に記録を作る時間は入っていない）
- 集計した元のファイル: 文章記録は `…/recon2-full|recon3-full|recon4-full/memory/streamingbench/memory/shared_timelines/OneStreamer-4B/stream-*.json`（予測ファイルの `caption_cache` が指すもの）、x4 は `…/2026-12-14_17-10-09_x4_all/judge/*.json`、ほかは 2.3 と[実例の資料](2026-12-18-counting-qa-examples.md)の 5 章の各実行
