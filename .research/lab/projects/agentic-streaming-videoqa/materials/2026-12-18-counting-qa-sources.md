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

（追記予定）
