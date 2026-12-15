---
date: 2026-12-15
project: agentic-streaming-videoqa
type: experiment-spec
status: implemented
topic: チートありの Counting の答える段階に、no → yes の秒のフレームを VLM（Qwen3-VL-4B-Instruct）に見せて選択肢を選ばせる形を足す。機械的に選ぶ形と並べて測る。まず x4 の判定の 170 問で
---

# チートありの Counting: 答える段階で、VLM に選択肢を選ばせる

## 1. 目的と経緯

- 今の答える段階は、no → yes の回数に一番近い選択肢を機械的に選ぶ（[1 秒 1 枚の yes / no の spec](2026-12-13-streamingbench-counting-movie-yesno-spec.md) §2 の 3）。x4 の判定で 155/170
- 林の方針（2026-12-15）: 答える段階に、もう一度 VLM に通して選択肢を選ばせる形を足す。**今後は、機械的に選ぶ形と VLM で選ぶ形の両方で測っていく**
- 林のねらい: no → yes になった秒のフレームは、差し込みの回数になり得る候補。その中から実際に映画だと分かるものを VLM に厳選して数えさせ、選択肢を選ばせる
- 設計は 2026-12-15 に林と 1 つずつ話し合って決めた。経緯と根拠は [壁打ちメモ](../../../../secretary/notes/brainstorm/2026-12-13-counting-cheat-then-clean.md) の「答える段階に、VLM で選択肢を選ぶ形を足す（林、2026-12-15）」
- プロンプトは、結果を見ながら直していく（林、2026-12-15）。版を足していける作りにする

## 2. 手法（決定事項）

1. **判定と数え方は変えない**。既にある判定の結果（`outputs/<判定の実行>/judge/<動画>.json`）を読み、今と同じく質問の時刻より前の no → yes の秒 k を求める。判定はやり直さない
2. **no → yes が 0 回の問は VLM を呼ばない**。機械的なやり方と同じく、0 に一番近い選択肢を選ぶ（林「渡すフレームがなければ VLM を通す意味がない」）
3. **1 回以上の問は VLM に選ばせる**。1 問につき 1 回呼ぶ
   - 渡すもの: no → yes になった各秒 k のフレーム 1 枚ずつ（時刻の順）、質問文、選択肢。回数は文字で渡さない
   - フレームは判定と同じ取り方（フレーム番号 floor(k × fps)）。縮めず元の大きさで渡す（§4.3）
   - 各フレームの前には番号だけを添える（`Frame 1:`）。時刻は添えない
   - 答えは選択肢の記号（A〜D）だけ
4. **モデル**: 素の Qwen3-VL-4B-Instruct（判定と同じ手元の複製、リビジョン ebb281e）。bf16、flash_attention_2、greedy。あとで 8B と比べられるよう、モデルは実行の引数で替えられるようにする
5. **プロンプト**（版 `s1`）。system に役割と答え方、user にフレームと中身を置く（判定と同じ組み立て）。映画の場面の説明は、判定の x4 の本文のうち定義と映画ではない差し込みの例の 2 文をそのまま使う（判定と同じ物差しで厳選させる）。答え方は system と user の最後の両方に書く

   ```text
   [system]
   You are a video analyst. You will see candidate frames from a lecture video and answer a multiple-choice question about how many movie clips have been inserted. Answer with only the option's letter.

   [user]
   Frame 1: <画像>
   Frame 2: <画像>
   ...

   The frames above are candidates for movie clips inserted into this person's explanation. Each frame was taken from the video so far, at a moment when the video switched from the lecture to something else. So the number of frames is the largest possible number of insertions.

   A movie scene is footage from a film: a photographed or animated shot in which actors or animated characters appear in the story world of the film, with cinematic framing and lighting. It is often shown in widescreen with black bars at the top and bottom.
   The lecture also inserts other material that is not a movie scene: pages of text (including a film script), notes, diagrams, title cards, photos of sets or of filmmaking, and recordings of people teaching or talking to the camera.

   First, look at each frame and keep only the frames that clearly show a movie scene. Then count the frames you kept, and choose the option closest to that count.

   Question: How many times in total have movie clips been inserted during this person's explanation so far?
   Options:
   A. 1
   B. 3
   C. 4
   D. 0
   Answer with the option's letter from the given choices directly.
   ```

   - `Question:` の行には、予測ファイルの質問文をそのまま入れる（170 問とも上の文）
   - `Options:` の行は、選択肢の記号の順に `<記号>. <数>` と書く（予測ファイルの `"1."` は数だけにする）
6. **記号として読めない答えは、出ないように作る**（林）。仕組みはプロンプトだけ（答え方をはっきり書き、出す長さを絞る）。最初の 1 トークンを A〜D に絞る仕組みは入れない
   - [データ] 判定（x4・m4・x1・x5 の 170 問、4 × 12,338 回）は同じ作りで、読めない答えは 0 回だった

## 3. データ

- 判定の結果: x4 の 170 問の実行 `outputs/2026-12-14_17-10-09_x4_all/`（33 本、機械的に選んで 155/170）。まずこれにだけかける（林）。x1・x5・m4 にかけるかは、結果を見て林と決める
- 問・選択肢・正解: 今と同じ予測ファイル（86.28 の実行）から読む
- x4 で VLM を呼ぶ問: 114 問（機械的に選んで 99/114）。渡す枚数は多くが 4〜7 枚、いちばん多いのは sample_72 の 810 秒の問（streamingbench-realtime-1051）で 15 枚。0 回の 56 問は正解がすべて 0 で、機械的に選んで全問正解

## 4. 実装

### 4.1 リポジトリ

- `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting`（基準 commit `e623cae`）。139 で直して `main` に commit し、143 では `git pull` で反映して回す（今までと同じ）。push は林に言われたときだけ

### 4.2 足すもの・変えるもの

```text
sbcount/
  vlm_choice.py         新規: プロンプトの版（PROMPTS）、記号の読み方、VLM で選ぶクラス
scripts/
  run_vlm_answer.py     新規: GPU 1 枚。判定の結果 → no → yes の秒 → VLM で選ぶ → answers.jsonl
tests/
  check_core.py         足す: 記号の読み方、user の組み立て（フレームの番号・選択肢の書き方）
```

- 判定（`judges/`）・数える（`count.py`）・機械的に選ぶ（`answer.py`・`pipeline.py`）・`run_answer.py`・`score_merged.py` は変えない
- プロンプトの版を足すときは、`vlm_choice.py` の `PROMPTS` に 1 つ足すだけにする（判定の `PROMPTS` と同じ）
- モデルは `run_vlm_answer.py --model <paths.yaml の名前>` で替える（既定は `qwen3_vl_4b`）。8B は 143 にはなく、A4000 1 枚にも載らないので、今回は回さない

### 4.3 部品の約束

- **フレーム**: `frames.iter_frames(動画, no → yes の秒)` で読む（判定と同じフレーム）。動画の場所は、判定と同じく予測ファイルの `media` と `paths.yaml` の `video_dir` から決める
- **画像の大きさ**: 縮めない。Qwen は縦横を 32 の倍数にそろえるので、1280×720 は **1280×704** で入る（1 枚 880 トークン）。上限は 1280×736 画素にして、それ以上は縮めない
- **会話の組み立て**: system は 1 つの文。user は `Frame i:` の文と画像を交互に並べ、そのあとに本文（§2 の 5）を置く
- **出す長さ**: 上限 4 トークン、greedy（判定と同じ）
- **記号の読み方**: 前後の空白を除き、外側の括弧 `(` `)` と最後のピリオドを除いて、その問の選択肢の記号のどれかと一致すれば読めたとする（`B`・`B.`・`(B)` を読む）。それ以外は読めないとし、生の出力を残す

### 4.4 出力

- 1 回の実行ごとに `outputs/<YYYY-MM-DD_HH-MM-SS>_<判定の版>_vlm_<プロンプトの版>/` を作る（例 `..._x4_vlm_s1/`）。判定の実行のフォルダには書かない
  - `config.json`: 読んだ判定の実行のフォルダ、プロンプトの版・system・user の本文、chat の文の例、モデルとリビジョン、画像の上限、出す長さ、コードの commit、ホスト名
  - `answers.jsonl`: 問ごとに、今の `answers.jsonl` と同じ項目に加えて次を書く
    - `vlm_called`: VLM を呼んだか（0 回の問は false）
    - `mechanical_prediction`・`mechanical_hit`: 機械的に選んだ答え（今の `run_answer.py` と同じ）
    - `vlm_raw`・`vlm_valid`: 生の出力と、読めたか
    - `frame_seconds`: 渡したフレームの秒（= no → yes の秒）
    - `input_size`・`input_tokens`・`runtime_seconds`・`peak_gpu_memory_mb`
    - `prediction`・`hit`: **VLM で選ぶ形の答え**（0 回の問は機械的な答え）。読めなかった問は `prediction` なし・`hit` 0
  - `analysis/score_merged.json`: 今の `score_merged.py` をこのフォルダにかける（`hit` が VLM で選ぶ形の答えなので、そのまま使える）
- 止まったときに続きから回せるよう、`answers.jsonl` は 1 問ずつ追記し、既にある `sample_id` は読み飛ばす

## 5. 採点と比べ方

機械的に選ぶ形の数字は、判定の実行のフォルダに既にある（x4 は 155/170）。同じ 170 問で、次を並べる。

- 正答: 170 問、VLM を呼んだ 114 問、Counting 193 問、Real-Time 2,500 問（`score_merged.py`）
- 問ごとの移り変わり（114 問）: 両方正解・機械的だけ正解・VLM だけ正解・両方不正解
- VLM が選んだ選択肢の数と、no → yes の回数との比べ（少ない・同じ・多い）。少ないなら VLM が候補を外した、多いなら足した、と読める
- 読めなかった答えの数（0 のはず）。1 つでもあれば、点を付ける前に止めて林と相談する
- 入力の大きさ・トークン数、1 問の時間、GPU メモリの最大
- 答えが変わった問は、渡したフレームを画像で見て、なぜ変わったかを確かめる（注釈の外の no → yes・同じ差し込みの 2 回目と重なるか）

## 6. 成功条件

**実装の成功**（実装の段階で確かめる）

- `tests/check_core.py` が通る: 今までの確認に加えて、記号の読み方（`B`・`B.`・`(B)`・` B\n` は読める、`The answer is B`・`E`・空は読めない）と、user の組み立て（フレームの数だけ `Frame i:` と画像が交互に並ぶ、選択肢が `A. 1` の形になる）
- smoke（143、GPU 1 枚）: いちばん枚数の多い問（streamingbench-realtime-1051、15 枚）を 1 問回し、メモリに収まること、入力が 1280×704 と記録されること、記号が読めることを確かめる
- diff で、§4.2 で変えないとしたファイルが変わっていないことを確かめる

**研究上の結果**（よし悪しの基準は置かない。上がっても下がっても報告する）

- §5 の数字を機械的に選ぶ形と並べて報告する。そのうえで、プロンプトを直すか・ほかの判定にかけるかを林と決める

## 7. 実行の許可

- 林（2026-12-15）: spec を承認し、実験まで全部終わらせてよい
- 回すもの: `tests/check_core.py` → §6 の smoke（15 枚の問 1 問）→ x4 の 170 問（VLM を呼ぶのは 114 問）→ `score_merged.py` → §5 の比べ
- 回す場所: 143 の GPU 1 枚。回す前に `nvidia-smi` で空きを確かめる。tmux の中で回す。出力は終わったら 139 の `outputs/` に rsync で戻す

## 8. 対象外

- 判定・数え方・機械的な選び方の変更
- x4 以外の判定（x1・x5・m4）にかけること（結果を見て林と決める）
- 8B などほかのモデルで回すこと（替えられる作りにはする）
- 時刻を添える・回数や考えた過程を答えさせる・フレームを多く渡すなどのプロンプトの別の形（結果を見て版を足す）
- 最初の 1 トークンを A〜D に絞る仕組み、読めない答えを機械的な答えで補う・呼び直す仕組み
- OneStreamer への組み込み

## 9. 承認で決めた細部（AI の提案、林が spec ごと承認 2026-12-15）

1. コードの置き場所: `judges/` のような登録表は作らず、`sbcount/vlm_choice.py` 1 つに置く（今は 1 種類なので）。種類が増えたら登録表にする
2. 出力は判定の実行とは別のフォルダ（§4.4）。`hit` を VLM で選ぶ形の答えにして、`score_merged.py` を変えずに使う
3. 画像は 1280×704（Qwen の 32 の倍数にそろえるため、縦が 16 画素ぶん縮む）
4. 新しいプロンプトの版を回すときは、今までの判定の版と同じく、この spec に追記して林と決める

## 実装と実行の記録（2026-12-15）

- 実装: リポジトリの `main`（`7c426d5`）。`sbcount/vlm_choice.py`・`scripts/run_vlm_answer.py` を足し、`tests/check_core.py` に確認を足した。§4.2 で変えないとしたファイルは変わっていない（`e623cae` との diff は 3 ファイル）
- `answers.jsonl` の `chosen_number` は、VLM で選ぶ形の答え（`prediction`）の数にした。機械的に選んだ数は `mechanical_chosen_number`
- `tests/check_core.py` は 139・143 とも通った。smoke（streamingbench-realtime-1051、15 枚）は、入力 1280×704・13,606 トークン、GPU メモリの最大 11,984 MiB、生の出力 `C`
- x4 の 170 問: 143 の GPU 0、終了コード 0、読めない答え 0。104/170（機械的には 155/170）。結果は [実験の記録](../experiments/2026-12-15-streamingbench-counting-vlm-choice-s1-x4.md)
- 動画の大きさの訂正: 33 本のうち 23 本は 1920×1080 だった。上限（1280×736 画素）で 1280×704 に縮めて渡している（§4.3 は 1280×720 を前提に書いていた）

## 追記 1: モデルだけ 8B に替えて、同じ s1 を回す（林が決定 2026-12-15）

s1 は 4 枚までなら回数どおり選ぶが、5 枚以上ではほぼ必ず少なく選んだ（全部違う作品でも同じ）。林は「モデルだけ変えて確かめると、4B が 5 枚以上の画像を並べると数えきれない、という仮説を確かめられる」として、8B で回すことにした。

- **変えるのはモデルだけ**: 素の Qwen3-VL-8B-Instruct（139 の `/mnt/HDD18TB/hayashi/data/models/Qwen3-VL-8B-Instruct`、リビジョン 0c351dd）。143 に複製して使う。プロンプト s1、画像の大きさ、出す長さ、x4 の判定、0 回の問を呼ばないことは変えない
- **GPU**: 8B は bf16 で約 17GB あり、A4000（16GB）1 枚には載らない。143 の GPU 2 枚に層を分けて載せる（`device_map="auto"`）。4B は 1 枚で今までどおり動く
- **コードの変更**
  - モデルを複数の GPU に分けて載せられるようにする
  - 8B のリビジョンを記録する
  - GPU メモリの最大は、使ったすべての GPU のうち一番大きいものを記録する
- **出力**: `outputs/<日時>_x4_vlm_s1_8b/`。4B の結果と同じ表で並べる
- **見方**: 8B が 5 枚以上でも回数どおり選べば、4B が数えきれない、という説明を支える。8B も同じように少なく選べば、プロンプトの書き方のせいである見込みが高くなる
- **実行**: 143 の GPU 2 枚。smoke として、15 枚の問を 1 問回してから、x4 の 170 問を回す
- 追記 1 の実行（2026-12-15）: `7917aa3`、143 の GPU 0・2。GPU 0・1 の組は P2P の直接コピーでデータが壊れ、答えが崩れたため使わなかった（4B を 0・2 に分けると GPU 1 枚と同じ答えになることを確かめた）。attention は flash_attention_2 のまま。126/170（4B 104、機械的 155）。結果は [実験の記録](../experiments/2026-12-15-streamingbench-counting-vlm-choice-s1-x4-8b.md)

## 追記 2: 同じ作品をまとめないよう 1 文足した版 s2 を、8B で回す（林が決定 2026-12-15）

8B の s1 は 126/170。機械的に選ぶ形が正解で 8B が不正解だった 36 問は、すべて少なく選んだもので、うち 31 問は同じ作品が 2 枚以上ある問だった。字幕の作品名が直前の no → yes と同じだった 45 回のうち 43 回は別々の差し込みで、正解では別に数える。林と話し合い、同じ作品でも別に数えるよう 1 文だけ足すことにした（AI が挙げた 3 案のうち 1。ほかは、上限の文と厳選の頼みも外す 2、1 枚ずつ答えさせる 3）。経緯は [壁打ちメモ](../../../../secretary/notes/brainstorm/2026-12-13-counting-cheat-then-clean.md) と [8B の記録](../experiments/2026-12-15-streamingbench-counting-vlm-choice-s1-x4-8b.md)。

- **版 s2** = s1 の user の 1 段落目の終わりに、次の 2 文を足す。ほかは s1 と同じ（system も同じ）

  ```text
  The same movie may be inserted more than once. A frame counts as a separate insertion even if it shows the same movie as another frame.
  ```

- **モデル**: 8B（追記 1 と同じ。143 の GPU 0・2）。ほかの条件（判定 x4・画像・出す長さ・0 回の問）は変えない
- **出力**: `outputs/<日時>_x4_vlm_s2_8b/`。分析は s1 と同じ `analyze.py`
- **見方**: s1 の 8B（126/170）と並べる。同じ作品が重なる問の正答と、作品の数ちょうどを選んだ問の数が変わるか。映画ではない差し込みを外して当たっていた 7 問が保たれるか
- 追記 2 の実行（2026-12-15）: `533bbb0`、143 の GPU 0・2、終了コード 0、読めない答え 0。133/170（8B の s1 は 126）。結果は [実験の記録](../experiments/2026-12-15-streamingbench-counting-vlm-choice-s2-x4-8b.md)

## 追記 3: 厳選の文を「ほかのフレームと比べずに 1 枚ずつ見て、同じ映画でも数える」に置き換えた版 s3 を、8B で回す（林が決定 2026-12-15）

s2 は 133/170 で、同じ作品が 3 回以上重なる問には効かなかった。林は「厳選を緩くした方がいい」とし、さらに「同じ映画を数えるようにするために緩くする。目的がルールを緩くする方に引っ張られないように」とした。厳選（はっきり映画と分かるものだけを残す）を頼むと、フレームどうしを比べて同じ映画の 2 枚目以降を外す、という見立て（AI）から、比べるのをやめさせる文に置き換える。

- **版 s3** = s2 の厳選の文（`First, look at each frame and keep only the frames that clearly show a movie scene. Then count the frames you kept, and choose the option closest to that count.`）を、次に置き換える。ほかは s2 と同じ（1 段落目に足した 2 文、上限の文、system も同じ）

  ```text
  Look at each frame on its own, without comparing it with the other frames. Count every frame that shows a movie scene, even if it shows the same movie as another frame. Then choose the option closest to that count.
  ```

- **モデル・条件**: 追記 2 と同じ（8B、143 の GPU 0・2、x4 の判定）
- **出力**: `outputs/<日時>_x4_vlm_s3_8b/`。分析は同じ `analyze.py`
- **見方**: s2 の 8B（133/170）と並べる。同じ作品が 3 回以上重なる問の正答と、作品の数ちょうどを選んだ問の数。余計な no → yes を外して当たっていた問が保たれるか
- 追記 3 の実行（2026-12-15）: `c119aa1`、143 の GPU 0・2、終了コード 0、読めない答え 0。147/170（8B の s2 は 133）。結果は [実験の記録](../experiments/2026-12-15-streamingbench-counting-vlm-choice-s3-x4-8b.md)

## 追記 4: 既定は全部数え、映画ではない素材だと確信できるときだけ外す版 s4 を、8B で回す（林が決定 2026-12-15）

s3 で負けた 15 問を見ると、はっきり映画のフレーム（暗いフレーム・人の写らないフレーム・同じ作品）を外していた。林の決定で、外すことはほとんどない前提に立ち、「映画か否か」だけで線を引く（字幕は使わない、正解と矛盾するケースに合わせにいかない）。立場を逆にして、既定は全部数え、映画ではないと確信できるときだけ外す（迷ったら数える）。経緯は壁打ちメモ。

- **版 s4** = s3 の指示の段落を、次に置き換える。定義の 2 段落（x4 の本文）は残す。ほかは s3 と同じ

  ```text
  Look at each frame on its own, without comparing it with the other frames. Count every frame, even if it shows the same movie as another frame. Leave out a frame only if you are sure it is one of the other materials listed above. If you are not sure, count it. Then choose the option closest to that count.
  ```

- **モデル・条件**: 追記 3 と同じ（8B、143 の GPU 0・2、x4 の判定）
- **出力**: `outputs/<日時>_x4_vlm_s4_8b/`。分析は同じ `analyze.py`
- **見方**: s3 の 8B（147/170）と並べる。外さなくてよい 85 問で外した問の数（s3 は 14）と、外すべき 29 問で正しく外した問の数（s3 は 20）
- 追記 4 の実行（2026-12-15）: `cba72b0`、143 の GPU 0・2、終了コード 0、読めない答え 0。151/170（8B の s3 は 147）。結果は [実験の記録](../experiments/2026-12-15-streamingbench-counting-vlm-choice-s4-x4-8b.md)

## 関連

- [壁打ちメモ（2026-12-13〜）](../../../../secretary/notes/brainstorm/2026-12-13-counting-cheat-then-clean.md)
- [1 秒 1 枚の yes / no の spec](2026-12-13-streamingbench-counting-movie-yesno-spec.md)
- [実験の記録: 動画の説明のない 4 版で 170 問（x4 155/170）](../experiments/2026-12-14-streamingbench-counting-no-intro-prompts-170q.md)
- [プロンプト 12 版のまとめ](../experiments/2026-12-14-streamingbench-counting-prompt-results-summary.md)
