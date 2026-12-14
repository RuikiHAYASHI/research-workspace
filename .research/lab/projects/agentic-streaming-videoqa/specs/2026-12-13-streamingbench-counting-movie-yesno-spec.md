---
date: 2026-12-13
project: agentic-streaming-videoqa
type: experiment-spec
status: implemented
topic: チートありの Counting。StreamingBench Real-Time の映画の差し込みの問（170 問、まず注釈のある 10 本・50 問）を、1 秒 1 枚の yes / no 判定（Qwen3-VL-4B-Instruct）→ no → yes の回数 → 一番近い選択肢で答える。OneStreamer を介さない新しいリポジトリで作る
---

# チートありの Counting: 1 秒 1 枚の yes / no で映画の差し込みを数える

## 1. 目的と経緯

- 林の方針（2026-12-13）: StreamingBench で、まず**チートあり**（質問を最初から知っていて、人が動画を見て確かめた知識を使ってよい）で性能を上げ、なぜ効くかを分析してから、**クリーン**（質問を最初は知らず、人の手を加えない）な条件でどうすればよいかを考える。チートありは、クリーンな手法を設計するための事前分析という位置づけ
- 対象は Counting の「映画の差し込みの回数」の問。v2（1 秒ごとに直近 32 秒の映像でカットの切り替わりを聞く）は 49.74 で、既存（54.92）より下がり、大きい選択肢を選びすぎていた。林は「動画の中身を知っているなら、解説のカットと映画のカットの切り替わりだけ押さえればよい」として、設計そのものを変えて確かめることにした
- 設計は 2026-12-13 に林と 1 つずつ話し合って決めた。経緯と根拠は [壁打ちメモ](../../../../secretary/notes/brainstorm/2026-12-13-counting-cheat-then-clean.md) の §4 以降

## 2. 手法（決定事項）

1. **判定**: 1 秒 1 枚のフレームを 1 枚ずつ Qwen3-VL-4B-Instruct に渡し、「差し込まれた映画のクリップの一部か」を yes / no で答えさせる。前のフレームや自分の過去の答えは渡さない（履歴なし）
2. **数える**: 判定の列で no → yes になった秒を数える。最初の状態は no（動画は映画から始まらないと想定）。「N 秒続いたら」などのならしは**入れない**（うまくいかなければ後で足す）
3. **答える**: 数えた回数に一番近い選択肢を選ぶ。ちょうど 2 つの選択肢の真ん中のときは小さい方（一旦、林）。OneStreamer は使わない
4. **振り分け**: 質問文が映画の差し込みの問（下の文と一致）のときだけこの経路で答える。ほかの Counting 23 問と、Counting 以外は OneStreamer（86.28 の実行の予測）のまま

   ```text
   How many times in total have movie clips been inserted during this person's explanation so far?
   ```

5. **プロンプト**（第 2 案、林が承認 2026-12-13）。1 段落目を system、2 段落目以降を画像のあとの user の文にする

   ```text
   [system]
   You are a frame classifier. Your task is to look at a single frame from a lecture video and decide whether the frame is part of a movie clip inserted into the lecture. Answer with only yes or no.

   [user] <画像>
   About the video: it is a film-studies lecture. A man explains film techniques in front of a whiteboard on an easel. Clips from movies are sometimes inserted into the lecture. In an inserted movie clip, the movie scene usually fills the frame, often with black bars at the top and bottom, and the movie title and year (for example, "Titanic (1997)") appear as a small caption at the bottom of the screen.

   Answer yes if the frame shows a scene from a movie.
   Answer no if the frame shows the man explaining in front of the whiteboard (even if a movie title is written on the whiteboard), or any other material that is not a movie scene, such as a diagram, a photo, a note, a text card, a demonstration video, a software screen, or a black or blank frame.

   Is this frame part of an inserted movie clip? Answer yes or no.
   ```

## 3. データとモデル

- 問: 86.28 の実行の予測ファイル `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_recon/Eval/outputs/OneStreamer-4B/streamingbench/merged-recon2-3-4-predictions.jsonl`（2,500 問）から読む。動画の終わりで止めた質問の時刻などの直しが入っているため、注釈から読み直さない。使う項目は `sample_id`・`media`（動画の場所）・`end`（質問の時刻、映画の問ではすべて整数）・`options`（`{"A": "2.", ...}`、映画の 170 問はすべて「数字 + ピリオド」）・`answer`・`hit`
- 映画の差し込みの問: 170 問、動画 33 本（sample_71〜103）、判定する枚数は合計 12,338 枚
- まず確かめる 10 本: 林が差し込みの区間を付けた sample_71〜80（50 問、4,610 枚）。注釈 `/mnt/HDD18TB/hayashi/data/_annotations/streamingbench_movie_insertions/<動画>.json` の `segments` が映画の差し込みの区間（映画でない差し込みは `note` に書かれている）
- 判定のモデル: 素の Qwen3-VL-4B-Instruct、手元の複製 `/mnt/HDD18TB/hayashi/2026_10_public_text_memory_baselines/models/Qwen3-VL-4B-Instruct`（リビジョン ebb281e、v2 と同じ）。transformers 4.57.6、bf16、flash_attention_2、貪欲デコード、出力の上限 4 トークン

## 4. 実装

### 4.1 リポジトリ

- `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting`（林が作成、GitHub の tamaki-lab、まだ commit なし）。OneStreamer を介さない Counting 特化の形で作る（林、2026-12-13）。OneStreamer への組み込みは、手法がうまくいくと分かってから（林、2026-12-13）
- Python は `/mnt/HDD18TB/hayashi/envs/onestreamer-eval`（transformers・cv2・yaml がある。pytest はない）
- `main` に直接 commit する。push は林に言われたときだけ

### 4.2 構成

12/11 MTG の「差し替えられるモジュール単位にし、AI の変更は diff で確かめる」に合わせる。`sbcount/` には後で OneStreamer から import する部品だけを置き、実行するものは `scripts/` に置く。

```text
README.md
.gitignore                  outputs/、configs/paths.yaml、__pycache__/
configs/paths.example.yaml  予測ファイル・注釈・モデルの場所（paths.yaml は手元だけ、git の追跡外）
sbcount/
  questions.py              予測ファイルから問を読む
  route.py                  振り分け: 問 → 経路の名前（"movie_insertion" または None）
  frames.py                 1 秒 1 枚の読み出し
  judges/
    base.py                 判定の約束
    qwen_yesno.py           Qwen3-VL-4B の yes / no（プロンプトは "p2" として持つ）
    __init__.py             名前 → 判定の登録表
  count.py                  no → yes の回数
  answer.py                 一番近い選択肢
  pipeline.py               入口: (動画, 質問の時刻, 選択肢, 判定の結果) → 答えと記録
scripts/
  run_judge.py              GPU: 動画ごとに判定して保存
  run_answer.py             GPU なし: 判定 → 数える → 答える
  evaluate_annot10.py       10 本の照合
  score_merged.py           86.28 の予測と合わせた点
tests/
  check_core.py             数える・答える・振り分けの確認（pytest なしで python で動く）
```

### 4.3 部品の約束

- **フレーム（`frames.py`）**: 秒 k = 0, 1, 2, … のうち、k < 質問の時刻 のものを使う。フレーム番号は floor(k × fps)、時刻は 番号 / fps（v2 の `read_frames_at` と同じ取り方）。動画ごとに、その動画の最後の質問の時刻まで読む
- **判定（`judges/`）**: `judge(動画の場所, 秒の並び) → 秒ごとの {second, label: "yes"|"no", raw, valid}`。判定は質問に関係しないので動画ごとに 1 回だけ回し、同じ動画の問は使い回す。足すときは `judges/` にファイルを 1 つ足し、登録表に 1 行足すだけにする（ほかのファイルは変えない）
- **生の出力の読み方**: 前後の空白と句読点を除き、小文字にして "yes" / "no" ならそれ。それ以外は no として扱い、valid = false として数える（v2 の CHANGE / NONE と同じ扱い）
- **画像の大きさ**: Qwen の縮小に任せ、1 枚の上限 100,352 画素（最小 3,136）。1280×720 の動画は 416×224 になる（1 枚 約 91 トークン）。2026-12-13 に 416×240 で字幕「Titanic (1997)」が読めることを確かめている
- **数える（`count.py`）**: 判定の列（秒の順）と質問の時刻から、k < 質問の時刻 の範囲で no → yes になった秒の並びと回数を返す。最初の状態は no
- **答える（`answer.py`）**: 選択肢の文字列から数字を読み、回数との差が一番小さい選択肢を選ぶ。差が同じなら数字が小さい方。返すもの: 選んだ記号、数えた回数、回数が選択肢にあったか、真ん中だったか
- **振り分け（`route.py`）**: 質問文の前後の空白を除いたものが §2 の文と一致すれば "movie_insertion"、それ以外は None

### 4.4 出力

- 1 回の実行ごとに `outputs/<YYYY-MM-DD_HH-MM-SS>/` を作る（git の追跡外）
  - `judge/<動画>.json`: 判定の名前・プロンプトの版・モデルとリビジョン・画像の大きさ・秒ごとの結果・valid でない数・時間・GPU メモリの最大
  - `answers.jsonl`: 問ごとに `sample_id`・動画・質問の時刻・選択肢・正解・数えた回数・no → yes の秒・選んだ記号・hit・回数が選択肢にあったか・真ん中だったか
  - `analysis/`: 照合と採点の結果
- `run_judge.py` は出力先に既にある動画を読み飛ばす（止まったら同じ出力先で続きから回せる）
- 実行の説明は研究ワークスペースの `experiments/` に書き、使った `outputs/` のフォルダ名を残す

## 5. 照合と採点

**10 本の照合（`evaluate_annot10.py`、GPU なし）**

- 1 枚ずつの判定: 注釈の区間 [start, end] の中の秒を yes、外を no として、一致率と取り違えの数。外して yes と言った秒は、映画でない差し込み（注釈の `note` にある区間）と解説とに分けて数える
- 差し込みの始まり: 各差し込みの始まりを、no → yes の秒が ±1.5 秒以内で拾えたか。差し込みの外での no → yes の回数（v2 の `eval_select.py` と同じ物差し）
- 50 問: 正答率、数えた回数が正解の数と一致した問の数、回数が選択肢になかった問・真ん中だった問の数。既存（86.28 の実行）と v2 の答えを並べる（v2 と既存の問ごとの結果は `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window/Eval/outputs/OneStreamer-4B/streamingbench/fsel-p1-all/analysis/cases/cases.csv` の `v2_hit`・`existing_hit`。v2 の OOM 6 問は不正解として数えたまま）

**170 問（10 本の結果を見て林が回すと決めたとき）**

- 映画の 170 問の正答率、Counting 193 問の正答率、Real-Time 2,500 問の正答率（StreamingBench は問ごとの平均。86.28 の予測の hit のうち 170 問だけを置き換えて計算する）

## 6. 成功条件

**実装の成功**（実装の段階で確かめる）

- `tests/check_core.py` が通る: 数える（no → yes の数え方、最初が yes の扱い、質問の時刻の境目）、答える（一番近い・真ん中は小さい方・回数が選択肢にないとき）、振り分け（2,500 問から 170 問、10 本では 50 問がちょうど選ばれる）
- 短い確かめ（smoke）: 1 本（sample_72）の最初の 60 秒を GPU 1 枚で判定し、60 秒分の結果が書かれる、画像の大きさが 416×224 と記録される、字幕のある映画の秒と解説の秒を数枚見て、入力の画像で字幕が読めること
- diff で確かめる: 判定を足したときに `judges/` 以外が変わっていないこと（今回は最初の実装なので、構成どおりに分かれていることを確かめる）

**研究上の結果**（よし悪しの基準は置かない。うまくいかなくても報告する）

- 10 本で、§5 の数字を既存・v2 と並べて報告する。そのうえで、ならしを足すか・プロンプトを直すか・170 問に進むかを林と決める

## 7. 実行の許可

- 林（2026-12-13）: spec を書き換えて実験までやる。GPU は 0・1 のうち空いている方を使う（両方空いていれば両方使ってよい）
- 回すもの: `tests/check_core.py` → §6 の smoke（sample_72 の最初の 60 秒）→ 10 本（sample_71〜80、4,610 枚）の判定 → 答える → 10 本の照合
- GPU: 回す前に `nvidia-smi` で GPU 0・1 の使用中のプロセスとメモリを確かめ、空いているものだけ使う。2 枚使えるときは動画を合計の秒数で 2 つに分ける。長い実行は tmux の中で回す
- 170 問は、10 本の結果を見て林と決めてから

## 8. 対象外

- OneStreamer への組み込み（`local_runner.py` の振り分け）。手法がうまくいくと分かってから。そのときは数問を両方で回して答えが一致するかを確かめる
- クリーンな条件の手法、映画の差し込み以外の Counting 23 問、OVO-Bench
- ならし（N 秒続いたら）、yes の確率を使う判定、別のモデルや別の画像の大きさ
- 残り 23 本の注釈

## 9. 承認で決めた細部（AI の提案、林が spec ごと承認 2026-12-13）

1. 生の出力が yes / no でないときは no として扱い、数を記録する（§4.3）
2. 使う秒は k < 質問の時刻（質問の時刻ちょうどのフレームは使わない）。フレームは各秒の頭の 1 枚（§4.3）
3. 画像の上限 100,352 画素（1280×720 は 416×224）（§4.3）

## 実装と実行の記録（2026-12-13）

- 実装: リポジトリの `main`（`3fe1a05`、`2192a07`）。`tests/check_core.py` と smoke（sample_72 の最初の 60 秒、入力 416×224、yes / no 以外 0）が通った
- 10 本の実行: GPU 0・1 に 5 本ずつ（GPU 1 が途中で空いたため）。結果は [実験の記録](../experiments/2026-12-13-streamingbench-counting-movie-yesno-annot10.md)
- 170 問は未実行（§7 のとおり林と決めてから）

## 追記 1: 案 4 のプロンプトを 143 で回す（林が承認 2026-12-13）

10 本の結果（45/50、間違いはすべて映画ではない差し込みを yes と言ったもの）を受けて、林と決めた。経緯は壁打ちメモの「10 本の結果を受けて」以降。

- **プロンプト**: 案 4（映画の場面で、かつ画面の下に作品名と年の字幕がある）を版 `c4` として足す。system は第 2 案と同じ。`p2` は残す。ほかの条件（モデル・画像の大きさ・数え方・答え方）は変えない
- **動画の場所の読み替え**: `configs/paths.yaml` に `video_dir` を書いたときは、予測ファイルの `media` のファイル名だけを使って `video_dir` の下の動画を開く。書かなければ今までどおり（139 の動きは変わらない）
- **照合に足すもの**: 1 つの差し込みの中で、始まり（±1.5 秒）ではない no → yes の回数（字幕がない秒で 1 本を 2 回と数える危険を見る）
- **記録に足すもの**: 判定の出力に、コードの commit とホスト名を残す
- **実行の場所**: 143 の GPU 0・1・2（RTX A4000 16GB、林が使ってよいと決めた）。コードは 139 のリポジトリで直して commit し、143 では `/mnt/HDD10TB-2/hayashi/2026_12_hayashi_streamingbench_counting` に 139 から clone して `git pull` で反映する（林、案 A）。データは `/mnt/HDD10TB-2/hayashi/data/` の下（映画の問の動画 33 本、注釈の json 10 個、予測ファイル、v2 の cases.csv、Qwen3-VL-4B）。Python 環境は 143 のリポジトリの `.venv` に uv で 139 と同じ版を作る（Python 3.10、torch 2.6.0+cu124、transformers 4.57.6、flash-attn 2.7.4.post1、accelerate 1.12.0、opencv-python 4.13.0.92、pillow 12.0.0、PyYAML 6.0.3、numpy 1.26.4）
- **回す順**: `tests/check_core.py` → 143 で `p2` を 1 本（sample_75）回し、139 の結果と秒ごとに一致するかを見る → `c4` を 10 本、GPU 3 枚に分けて回す。`p2` が 139 とずれたら、比べられるように `p2` も 143 で 10 本回す
- 出力は 143 のリポジトリの `outputs/<日時>/` に書き、終わったら 139 のリポジトリの `outputs/` に rsync で戻す

- 追記 1 の実行（2026-12-13）: 143 で `c4` を 10 本回した（43/50）。143 と 139 の一致は `p2` の sample_75 で 397/397。結果は [実験の記録](../experiments/2026-12-13-streamingbench-counting-caption-prompt-c4-annot10.md)
- 追記 2 の実行（2026-12-13）: 143 で `m1`〜`m4` を 10 本ずつ回した（`92f0861`）。m1 44/50、m2 41/50、m3 45/50、m4 46/50。結果は [実験の記録](../experiments/2026-12-13-streamingbench-counting-movie-prompts-m1-m4-annot10.md)
- 追記 3 の実行（2026-12-13）: 143 で `x1`〜`x6` を 10 本ずつ、`m4` を 33 本・170 問回した（`628a0aa`）。x3・x6 は第 2 案と同じ判定。m4 は 149/170。結果は [6 版の記録](../experiments/2026-12-13-streamingbench-counting-prompt-factors-x1-x6-annot10.md) と [170 問の記録](../experiments/2026-12-13-streamingbench-counting-movie-m4-170q.md)
- 追記 4 の実行（2026-12-14）: 143 で `x1`・`x4`・`x5` を 33 本・170 問回した（`628a0aa`）。林が残り 23 本の注釈を付け、照合を 33 本に広げた（`80dbdfe`）。x1 150、m4 149、x4 155、x5 154/170。結果は [記録](../experiments/2026-12-14-streamingbench-counting-no-intro-prompts-170q.md)

## 追記 2: 映画であることを理解させるプロンプト 4 案を比べる（林が承認 2026-12-13）

案 4（43/50）を受けて、林は「字幕などの手がかりより、映画であるか否かを判定できるようにした方が簡単で綺麗」とした。AI が作った 4 案（M1〜M4、本文は壁打ちメモの「映画であることを理解させるプロンプト」）を、版 `m1`〜`m4` としてコードに入れ、注釈のある 10 本で全部回して比べる（林）。

- system はどれも第 2 案と同じ。ほかの条件（モデル・画像の大きさ・数え方・答え方・照合）は変えない
- 実行: 143 の GPU 0・1・2。案ごとに 10 本を 3 つに分け、各 GPU が m1 → m2 → m3 → m4 の順に自分の分を回す。出力は案ごとに `outputs/<日時>_<版>_annot10/`
- 比べるもの: 追記 1 と同じ照合の表（50 問の正答、1 枚ずつの一致率、映画ではない差し込みでの yes、差し込みの外と中の 2 回目以降の no → yes）を、第 2 案・案 4 と並べる

## 追記 3: 短さ・最後の問い・動画の説明を分けて比べる 6 版と、m4 で 170 問（林が承認 2026-12-13）

m1〜m4 の比較（m4 46/50）を受けて、m4 が効いた理由を分けるため、user の文を 3 つの部品（動画の説明 I、長い説明 B、最後の問い Qi / Qs）の組み合わせにした 6 版 `x1`〜`x6` を、注釈のある 10 本で回す（林「一旦これで検証しよう」）。部品と組み合わせは壁打ちメモの「短さ・最後の問い・動画の説明を分けて比べるプロンプト」のとおり。部品の文は m1・m4 の文をそのまま使い、I・B・問いをこの順につなぐ（m1 = I + B + Qi、m4 = Qs と一致させる）。

あわせて、m4 で映画の差し込みの 170 問（33 本）を回す（林「何か他にも問題が見つかる可能性があるから」）。注釈のある 10 本も含めて 33 本すべてを新しく回す（前の m4 の 10 本と同じ結果になるかも見る）。

- system はどれも第 2 案と同じ。ほかの条件（モデル・画像の大きさ・数え方・答え方・照合）は変えない
- 実行: 143 の GPU 0・1・2。各 GPU が x1 → x6（10 本を 3 つに分けた自分の分）→ m4 の 33 本（3 つに分けた自分の分）の順に回す。出力は `outputs/<日時>_<版>_annot10/` と `outputs/<日時>_m4_all/`
- 判定が終わったら、143 の上でそのまま答え・照合・86.28 と合わせた点まで出す（林が外出中でも進むように）
- 170 問の見方: 50 問のときと同じ表（正答、数えた回数が多い・少ない、選択肢になかった回数、真ん中）。注釈のない 23 本は 1 枚ずつの正解がないので、間違えた問の no → yes の秒を画像で確かめる

## 追記 4: 動画の説明のない 3 版（x1・x4・x5）で 170 問（林が承認 2026-12-14）

6 版の比較で、動画の説明（I）があると第 2 案と同じ判定になると分かった。m4 の 170 問では、劇映画ではない差し込み（ドキュメンタリー・初期の映画・アニメ・TV）の中で no が入る間違いが見つかり、10 本では見えなかった。動画の説明のない残りの 3 版（x1 = Qi、x4 = B + Qi、x5 = B + Qs）でも 33 本・170 問を回し、m4 と並べる（林「3 版とも回して」）。

- コード・条件は追記 3 と同じ（`628a0aa`、版の中身も同じ）
- 実行: 143 の GPU 0・1・2。各 GPU が x1 → x4 → x5 の順に、33 本を 3 つに分けた自分の分を回す。出力は `outputs/<日時>_<版>_all/`。判定が終わったら 143 の上で答え・10 本の照合・86.28 と合わせた点まで出す
- 比べるもの: 170 問の正答と数えた回数（多い・少ない）を m4 と並べる。動画ごとの正答も並べ、劇映画ではない差し込みのある動画（sample_86・93・95〜99）での違いを見る。注釈のない 23 本は、林が別に注釈を付けたら 1 秒ずつ照合し直す

## 関連

- [壁打ちメモ（2026-12-13）](../../../../secretary/notes/brainstorm/2026-12-13-counting-cheat-then-clean.md)
- [2026-12-11 MTG 議事録](../meetings/2026-12-11-mtg.md)
- [OneStreamer v2 の spec](2026-12-08-onestreamer-v2-counting-frame-select-spec.md)
- [OneStreamer v2 の結果のまとめ](../experiments/2026-12-11-onestreamer-v2-results-summary.md)
