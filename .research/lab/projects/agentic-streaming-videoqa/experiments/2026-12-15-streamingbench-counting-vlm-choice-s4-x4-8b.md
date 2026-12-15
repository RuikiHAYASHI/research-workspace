---
date: 2026-12-15
project: agentic-streaming-videoqa
type: experiment
status: completed
topic: チートありの Counting。VLM で選ぶ形の指示を「既定は全部数え、映画ではない素材だと確信できるときだけ外す。迷ったら数える」にした版 s4 を 8B で回した。151/170（s3 の 8B は 147、機械的 155）。外さなくてよい 85 問で外した問が 14 → 9 に減り、外すべき 29 問で正しく外せたのは 20 → 19 とほぼ保った。残る失点は sample_90・91 で作品でまとめる問が中心
---

# チートありの Counting: 既定は全部数え、映画ではないと確信できるときだけ外す版 s4 を 8B で回した、x4 の 170 問（2026-12-15）

## 条件

- spec: [2026-12-15-streamingbench-counting-vlm-choice-spec.md](../specs/2026-12-15-streamingbench-counting-vlm-choice-spec.md) の追記 4（林が決定）
- s3 から変えたのは指示の段落だけ。定義の 2 段落（x4 の本文）は残した

  ```text
  Look at each frame on its own, without comparing it with the other frames. Count every frame, even if it shows the same movie as another frame. Leave out a frame only if you are sure it is one of the other materials listed above. If you are not sure, count it. Then choose the option closest to that count.
  ```

- モデル・条件は [8B の s3](2026-12-15-streamingbench-counting-vlm-choice-s3-x4-8b.md) と同じ（Qwen3-VL-8B-Instruct、143 の GPU 0・2、x4 の判定）
- 実行: `2026_12_hayashi_streamingbench_counting` の `cba72b0`、2026-12-15 21:28〜21:34、終了コード 0
- 生の出力: 139 のリポジトリの `outputs/2026-12-15_21-28-23_x4_vlm_s4_8b/`
- 分析: `outputs/2026-12-15_21-35-14_x4_vlm_s4_8b_analysis/`（同じ [analyze.py](2026-12-15-vlm-choice-s1-analysis/analyze.py)）

## 結果 [データ]

**正答**

| | 機械的に選ぶ | 8B s1 | 8B s2 | 8B s3 | 8B s4 |
|---|---|---|---|---|---|
| 170 問 | 155 | 126 | 133 | 147 | 151 |
| VLM を呼んだ 114 問 | 99 | 70 | 77 | 91 | 95 |
| Counting 193 問 | 87.56 | 72.54 | 76.17 | 83.42 | 85.49 |
| Real-Time 2,500 問 | 88.80 | 87.64 | 87.92 | 88.48 | 88.64 |

- 読めない答え 0 問。114 問で合計 385 秒

**外し方（114 問）**

| | s3 | s4 |
|---|---|---|
| 外さなくてよい 85 問（回数 = 正解）で正解 | 71（外してしまった 14） | 76（外してしまった 9） |
| 外すべき 29 問（回数 > 正解）で正解 | 20 | 19 |
| 回数どおりの数を選んだ問 | 74 | 81 |

**s3 → s4（114 問）**

- s3 で不正解・s4 で正解が 6 問、s3 で正解・s4 で不正解が 2 問。選んだ数は 105 問で同じ、9 問で上がった。下がった問はない
- 正解になった 6 問: 2 人の Joker を並べた絵を数えた（sample_77 の 1213）、Citizen Kane の暗い遠景を数えた（sample_81 の 1324）、Jurassic Park のコップの寄り・Eraserhead の暗い路地を数えた（sample_88 の 0964・0965）、sample_91 の 0052（5 枚、作品 3 から 5 に）、sample_97 の 0160（7 枚・正解 5。s3 は 3、s4 は 5）
- 不正解になった 2 問
  - sample_73 の 0511（3 枚・正解 2）: 注釈の外の 1 枚（物語の円の図と講義する人）を、s3 は外したが s4 は数えた
  - sample_99 の 1045（8 枚・正解 7）: 注釈の外も区間の中の 2 回目もないのに回数が正解より 1 多い問。s3 は 7、s4 は回数どおり 8

**5 枚以上の問を、同じ作品の重なりで分けたもの**

| 重なり | 問 | s3 で正解 | s4 で正解 | 機械的に正解 | 作品の数ちょうどを選んだ（s3 → s4） |
|---|---|---|---|---|---|
| 0 | 24 | 19 | 20 | 15 | 15 → 15 |
| 1 | 21 | 15 | 16 | 20 | 7 → 5 |
| 2 | 11 | 7 | 9 | 11 | 5 → 4 |
| 3 以上 | 15 | 9 | 10 | 13 | 3 → 2 |

**機械的に選ぶ形との差（114 問）**

| | s3 | s4 | s4 の中身 |
|---|---|---|---|
| 機械的は正解、VLM は不正解 | 15 | 10 | 同じ作品の重なりだけの問 9、重なりと映画ではない差し込みなどの両方 1 |
| VLM は正解、機械的は不正解 | 7 | 6 | 映画ではない差し込みか区間の中の 2 回目を含む問 5、重なりと両方 1 |

- 残る 10 問: sample_90 の 1138・1139・1140、sample_91 の 0053・0054、sample_75 の 1166、sample_81 の 1327、sample_86 の 2239（Sesame Street）、sample_92 の 0639、sample_93 の 1170（Family Guy）
- このうち 4 問（1138・1139・0053・1166）は、作品の数ちょうどを選んでいる。sample_90 の 1140 は 4 → 6 に上がったが、正解 8 には届かない

## 解釈 [仮説]

- 「迷ったら数える」に変えると、外さなくてよい問で外すことが減り（14 → 9）、外すべき問で外す働きはほぼ保たれた（20 → 19）。暗いフレームや人の写らないフレーム、比べる絵は数えられるようになった
- 迷ったら数える方へ寄せた分、映画ではない素材（物語の円の図と講義する人）を数えてしまう問が 1 つ出た
- 残る失点の中心は、どの作品も 2 枚ずつ続けて並ぶ sample_90・91 で、作品でまとめる癖がまだ残っている。Sesame Street・Family Guy の 2 問は、「映画か否か」で線を引く以上、落としてよい問（林の決定）

## 次に確かめられること（未決、林と決める）

- sample_90・91 で作品でまとめる癖を、プロンプトでどう弱めるか
- 定義の 1 段落目を外した版（AI の案 B）

## 関連

- [8B の s3 の記録（負けた 15 問のフレームを見た分析を含む）](2026-12-15-streamingbench-counting-vlm-choice-s3-x4-8b.md)
- [spec](../specs/2026-12-15-streamingbench-counting-vlm-choice-spec.md)
- [壁打ちメモ](../../../../secretary/notes/brainstorm/2026-12-13-counting-cheat-then-clean.md)
