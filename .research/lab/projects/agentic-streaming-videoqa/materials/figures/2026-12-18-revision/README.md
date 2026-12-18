# 2026-12-18 修正用の元データ（映画の差し込み 170 問・33 本）

既存のログと動画から作った。新しい推論は回していない。パスはすべて **139**（`139-741GE-TNRT`）のもの。

| ファイル | 中身 |
|---|---|
| [pairs.csv](pairs.csv) | 映画の差し込みの 170 問。1 問 1 行 |
| [per_second.csv](per_second.csv) | 33 本の評価対象の秒。1 秒 1 行（12,338 行） |

## 1. pairs.csv（170 問）

| 列 | 中身 |
|---|---|
| `question_id` | 設問 ID（`streamingbench-realtime-NNNN`） |
| `video_id` | 動画（`sample_N_real`） |
| `question_time` | 質問の時刻（秒） |
| `gt_count` | 正解の回数（正解の選択肢の数字。ベンチマークの正解で、林の注釈から数えた数ではない） |
| `held_count` | x4 で保持した枚数（質問の時刻より前の no → yes の回数） |
| `p2_answer` | p2 の答えの選択肢（A〜D） |
| `p2_answer_count` | p2 の答えの選択肢の数字 |
| `p2_hit` | p2 の正誤（1 = 正解） |

- 集計元: `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting/outputs/2026-12-14_17-10-09_x4_all/answers.jsonl`（`gt_number`・`count`）と `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window/Eval/outputs/OneStreamer-4B/streamingbench/2026-12-17_17-58-28-x4frames-p2/answer/x4/shard-0-of-1.jsonl`（`prediction`・`options`・`hit`）
- 170 問すべてで、x4 の `count` と p2 の `frame_count`、保持した秒の列（`rising_seconds`）が一致することを確かめた
- p2 の正答は 107/170 で、これまでの記録と一致する
- 正解の回数ごとの問題数は[元データの資料](../../2026-12-18-counting-qa-sources.md)の 2.1 と一致する（0 回 56 問、1 回 8 問、2 回 9 問、…）

## 2. per_second.csv（33 本・12,338 秒）

| 列 | 中身 |
|---|---|
| `video_id` | 動画 |
| `second` | 秒 k（整数） |
| `gt_movie` | 林の注釈の区間の中なら 1（端点は下） |
| `pred_movie` | x4 の判定が yes なら 1 |
| `kept` | no → yes で保持した秒なら 1（最初の状態は no。1 つ前の秒が no で、この秒が yes） |

### 2.1 対象範囲

- 動画: 映画の差し込みの問がある 33 本（sample_71〜103。うち sample_71・100〜103 の 5 本は差し込みなし）
- 秒: 各動画の **k = 0, 1, …, ceil(最後の質問の時刻) − 1**。x4 の判定が回った範囲そのもの（判定の出力の `seconds` をすべて使った。33 本とも欠けなし・yes/no 以外の出力なし）
- 1 秒 1 枚のフレーム番号は floor(k × fps)、その時刻は 番号 / fps（判定の出力の `timestamp`）

### 2.2 注釈の版

- **12/15 版**（現行）: `/mnt/HDD18TB/hayashi/data/_annotations/streamingbench_movie_insertions/sample_N_real.json`
- 12/14 版からの違いは 2 本だけ: sample_96 に区間 87〜119 を、sample_97 に 75〜79・101〜120・173〜176 を足した（`updated_at` 2026-12-15T16:20:42 と 16:22:15）。ほかの 31 本はファイルが同じ（`cmp`）
- 12/14 版は `/mnt/HDD18TB/hayashi/data/_annotations/streamingbench_movie_insertions_2026-12-14_snapshot/` に残っている。照合の表 `…/2026-12-14_17-10-09_x4_all/analysis/all.md` は 12/14 版で数えたもの
- 使った区間は、始まりが最後の質問の時刻より前のもの（33 本で 210 区間。注釈全体は 219 区間）

### 2.3 端点（`gt_movie`）

照合のスクリプト `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting/scripts/evaluate_annot10.py` と同じ規則にした。

- フレームの**時刻**が区間 [start, end]（両端を含む）に入れば 1
- 33 本とも fps が整数でない（23.976 か 29.97）ので、k ≥ 1 の時刻は k より 0.03〜0.04 秒早い。注釈の端点は整数なので、**実質は start + 1 ≤ k ≤ end のとき 1**（k = start の秒は 0、k = end の秒は 1）。全 12,338 行でこの言い換えと一致することを確かめた
- 端点が整数でない区間は 1 つ（sample_73 の 406.0〜471.61）。この区間は始まりが最後の質問の時刻（741 秒）より前なので使っている
- **注意**: このため、差し込みの始まりの秒 k = start で保持した 103 回は `kept = 1`・`gt_movie = 0` になる。保持した 230 回のうち `gt_movie = 0` は 119 回で、内訳は k = start が 103、区間の前後 1 秒（start − 1 か end + 1）が 2、区間の前後 1 秒の外が 14

### 2.4 TP / TN / FP / FN（1 秒ごと。`gt_movie` と `pred_movie`）

| 注釈の版 | TP | TN | FP | FN | 計 |
|---|---|---|---|---|---|
| **12/15 版（per_second.csv）** | **3,005** | **8,960** | **295** | **78** | 12,338 |
| 12/14 版（参考） | 2,971 | 8,984 | 329 | 54 | 12,338 |

- 12/14 版の数は all.md の合計（正しく yes 2,971・正しく no 8,984・外して yes 13＋316・外して no 54）と一致する
- 保持（`kept`）と `gt_movie` の組: (gt 1, 保持 1) 111、(gt 0, 保持 1) 119。保持の計 230 は、これまでの記録（no → yes 230 回）と一致する

動画ごと（12/15 版）:

| 動画 | 秒 | 使った区間 | 保持 | TP | TN | FP | FN |
|---|---|---|---|---|---|---|---|
| sample_100_real | 324 | 0 | 0 | 0 | 324 | 0 | 0 |
| sample_101_real | 304 | 0 | 0 | 0 | 304 | 0 | 0 |
| sample_102_real | 304 | 0 | 0 | 0 | 304 | 0 | 0 |
| sample_103_real | 239 | 0 | 0 | 0 | 239 | 0 | 0 |
| sample_71_real | 318 | 0 | 0 | 0 | 318 | 0 | 0 |
| sample_72_real | 810 | 15 | 15 | 232 | 562 | 16 | 0 |
| sample_73_real | 741 | 11 | 13 | 114 | 563 | 14 | 50 |
| sample_74_real | 491 | 6 | 7 | 66 | 417 | 8 | 0 |
| sample_75_real | 397 | 7 | 7 | 85 | 307 | 5 | 0 |
| sample_76_real | 427 | 5 | 6 | 64 | 358 | 5 | 0 |
| sample_77_real | 427 | 12 | 12 | 169 | 243 | 15 | 0 |
| sample_78_real | 333 | 4 | 4 | 68 | 258 | 7 | 0 |
| sample_79_real | 333 | 4 | 5 | 71 | 248 | 14 | 0 |
| sample_80_real | 333 | 6 | 6 | 71 | 257 | 5 | 0 |
| sample_81_real | 333 | 7 | 7 | 119 | 206 | 8 | 0 |
| sample_82_real | 333 | 9 | 9 | 83 | 245 | 5 | 0 |
| sample_83_real | 333 | 9 | 9 | 106 | 219 | 8 | 0 |
| sample_84_real | 360 | 7 | 7 | 100 | 251 | 9 | 0 |
| sample_85_real | 415 | 8 | 10 | 131 | 266 | 18 | 0 |
| sample_86_real | 379 | 5 | 5 | 115 | 255 | 9 | 0 |
| sample_87_real | 379 | 5 | 10 | 75 | 270 | 34 | 0 |
| sample_88_real | 379 | 7 | 7 | 132 | 239 | 8 | 0 |
| sample_89_real | 379 | 6 | 6 | 182 | 192 | 5 | 0 |
| sample_90_real | 384 | 10 | 10 | 177 | 199 | 8 | 0 |
| sample_91_real | 313 | 9 | 10 | 102 | 200 | 10 | 1 |
| sample_92_real | 317 | 9 | 9 | 90 | 216 | 11 | 0 |
| sample_93_real | 331 | 7 | 7 | 132 | 192 | 7 | 0 |
| sample_94_real | 340 | 10 | 10 | 105 | 227 | 8 | 0 |
| sample_95_real | 340 | 4 | 4 | 77 | 249 | 14 | 0 |
| sample_96_real | 340 | 6 | 9 | 147 | 170 | 8 | 15 |
| sample_97_real | 254 | 5 | 7 | 33 | 208 | 4 | 9 |
| sample_98_real | 324 | 8 | 10 | 54 | 243 | 24 | 3 |
| sample_99_real | 324 | 9 | 9 | 105 | 211 | 8 | 0 |

- 12/14 版と違うのは sample_96（TP 130・TN 185・FP 25・FN 0、区間 5）と sample_97（16・217・21・0、区間 2）だけ

### 2.5 集計元

| 中身 | パス（139） |
|---|---|
| x4 の判定（1 秒ごとの yes/no） | `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting/outputs/2026-12-14_17-10-09_x4_all/judge/sample_N_real.json`（`seconds[].label`・`timestamp`、`last_question_time`。判定は 143 で commit `628a0aa` により実行） |
| 注釈（12/15 版） | `/mnt/HDD18TB/hayashi/data/_annotations/streamingbench_movie_insertions/sample_N_real.json` |
| 注釈（12/14 版） | `/mnt/HDD18TB/hayashi/data/_annotations/streamingbench_movie_insertions_2026-12-14_snapshot/sample_N_real.json` |
| 作ったスクリプトと出力 | `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting/outputs/2026-12-18_revision_tables/make_tables.py`（`current/` が 12/15 版、`snapshot_1214/` が 12/14 版。`summary.json` に動画ごとの数。git の追跡外） |

- 保持の規則は `sbcount/count.py` の `rising_seconds` と同じ（スクリプトの中で同じ処理を書き直した）

## 3. example.mp4（sample_80_real の実写抜粋）

講師 → 映画① → 講師 → 映画② → 講師 の順が分かるように、本編の 5 か所を 2 秒ずつ切り出してつないだもの。

- 10.04 秒（301 フレーム）、640×360、H.264（High）yuv420p、29.97 fps、**音声なし**、384 KB。`+faststart`
- 文字・枠などは何も足していない。画面下の作品名（「Singin' in the Rain (1952)」「The Third Man (1949)」）は元の動画にあるもの

| 出力の秒 | 場面 | 元の秒（sample_80_real） | 注釈の区間 | 既存の図の秒 |
|---|---|---|---|---|
| 0.00–2.00 | 講師 | 79.90–81.90 | 外（映画①の直前） | （0.75 の代わり。下の注） |
| 2.00–4.04 | 映画①（Singin' in the Rain） | 82.75–84.75 | 82〜96 の中 | 82.75 |
| 4.04–6.04 | 講師 | 97.55–99.55 | 外（96〜100 のあいだ） | 97.75 |
| 6.04–8.04 | 映画②（The Third Man） | 112.30–114.30 | 100〜123 の中 | 113.75 |
| 8.04–10.04 | 講師 | 124.75–126.75 | 外（映画②の直後） | 124.75 |

- **映画②の中のカット**: 出力の 7.04 秒（元の 113.31 秒）で、夜の街の場面から鉄格子の下の顔の場面に替わる。前後とも約 1 秒ずつ入る
- 元の動画のカットの時刻（ffmpeg の scene 検出、しきい値 0.08）: 81.95（講師→映画①）、97.16（映画①→講師）、99.63（講師→映画②）、映画②の中で 101.84・105.31・107.71・113.31・116.18・121.72、123.76（映画②→講師）。5 か所とも、切り出した 2 秒の中に場面の切れ目が入らないようにした（映画②の 113.31 だけは見せるために入れた）
- 既存の図の 99.75 秒は映画②の最初のカット（99.63 から）の 1 枚。102.75〜122.75 秒も映画②の中
- **注**: 冒頭の 0.75 秒付近は、1.5 秒から講師の名前の文字（テロップ）が画面下に出るので使わなかった。同じ講師・同じ背景で文字のない、映画①の直前の 79.90–81.90 秒にした

### 切り出し方法

- 元の動画: `/mnt/HDD18TB/hayashi/data/StreamingBench/real/sample_80/video.mp4`（1280×720、29.97 fps、139）
- スクリプト: `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting/outputs/2026-12-18_revision_tables/make_example.sh`（ffmpeg 6.1.1）
- 各場面を入力側のシーク `-ss <始まり> -t 2.00 -i video.mp4` で読み（再エンコードするのでフレーム単位で切れる）、`scale=640:360:flags=lanczos`（16:9 のまま縮小）、`concat` で 5 本をつなぎ、`libx264 -preset slow -crf 24 -pix_fmt yuv420p -movflags +faststart -an`
- 場面ごとのフレーム数は 60・61・60・60・60（2.00 秒が 29.97 fps のフレームの境目にそろわないため、1 か所だけ 61）

## 4. intervals.csv と kept.csv（区間単位の照合用。2026-12-18 追加）

保持した画像と注釈の区間を、区間単位で照合するための表。per_second.csv と同じ既存ログから作った（新しい推論なし）。

| ファイル | 行 | 列 |
|---|---|---|
| [intervals.csv](intervals.csv) | 210 | `video_id`・`interval_id`・`start`・`end` |
| [kept.csv](kept.csv) | 230 | `video_id`・`second`・`timestamp` |

### intervals.csv

- 12/15 版の注釈のうち、評価対象の 210 区間（始まりが最後の質問の時刻より前。2.2 と同じ）
- `start`・`end` は注釈ファイルの値をそのまま書いた（丸めていない）。区間はつなげていない
- `interval_id` は注釈ファイルの `segments` の並び（1 から）。33 本とも始まりの順に並んでいて、評価対象の区間は各ファイルの先頭から続いているので、動画ごとに 1, 2, … と途切れずに振られる
- **sample_73 の 7 と 8**: 7 が 406.0–471.61、8 が 471.0–479.0 で、0.61 秒**重なっている**。1 秒ごとの表（per_second.csv）では 1 つの区間に見えるが、ここでは注釈のとおり 2 つの区間として残した。区間どうしの隙間が 1 秒以下なのは、33 本でこの組だけ
- 端点が整数でないのは sample_73 の 471.61 だけ

### kept.csv

- x4 で保持した 230 枚（no → yes の秒。per_second.csv の `kept = 1` の行と同じ 230 秒であることを確かめた）
- `timestamp` は、その秒のフレームの実時刻（floor(秒 × fps) / fps）。判定の出力の `timestamp` を丸めずに書いた

### 照合の確認値（このフォルダの CSV だけで数えたもの）

| 照合の仕方 | 保持 230 枚のうち区間内 | 210 区間のうち 1 枚以上保持できた区間 |
|---|---|---|
| 実時刻で厳密に（start ≤ timestamp ≤ end） | 111 | 105 |
| 開始秒のずれを許す（上に加えて、秒 = start も区間内とする） | 214 | 207 |

- 230 − 214 = 16 枚は、どちらの照合でも区間外。開始秒の 1 秒前・終わりの 1 秒後（2.3 で「区間の前後 1 秒」とした 2 枚）と、前後 1 秒より外の 14 枚
- 開始秒のずれを許しても保持がない区間は 3 つ: sample_91 の 5（178.0–193.0。177 秒に保持があり、始まりの 1 秒前）、sample_95 の 2（136.0–143.0）、sample_97 の 1（75.0–79.0）
- 実時刻で厳密に照合したとき、1 区間に入る保持の数: 0 枚 105 区間、1 枚 102、2 枚 1、3 枚 1、4 枚 1
- 作ったスクリプト: `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting/outputs/2026-12-18_revision_tables/make_intervals_kept.py`（出力は同じフォルダの `current/`）
