---
date: 2026-12-15
project: agentic-streaming-videoqa
type: experiment
status: completed
topic: チートありの Counting。x4 の判定の 170 問で、答える段階を VLM で選ぶ形（版 s1）にした。104/170 で、機械的に選ぶ形の 155/170 より下がった。フレームが 4 枚までならほぼ回数どおり選ぶが、5 枚以上では必ず少なく選ぶ。見た 3 問では、同じ作品の 2 枚目以降を数えていないように見える
---

# チートありの Counting: 答える段階を VLM で選ぶ形（s1）にした、x4 の 170 問（2026-12-15）

## 条件

- spec: [2026-12-15-streamingbench-counting-vlm-choice-spec.md](../specs/2026-12-15-streamingbench-counting-vlm-choice-spec.md)（林が承認し、実験まで許可）
- 判定: x4 の 170 問の実行 `outputs/2026-12-14_17-10-09_x4_all/` をそのまま読んだ（判定はやり直していない）
- VLM で選ぶ: 版 s1（プロンプトの全文は spec §2 の 5）。Qwen3-VL-4B-Instruct（リビジョン ebb281e）、bf16、greedy、出力の上限 4 トークン。no → yes の秒のフレームを `Frame i:` を添えて時刻の順に渡し、記号だけを答えさせた。0 回の 56 問は VLM を呼ばず、機械的な答え
- 実行: `2026_12_hayashi_streamingbench_counting` の `7c426d5`、143 の GPU 0（RTX A4000）、2026-12-15 17:18〜17:23。終了コード 0
  - 先に smoke として、いちばん枚数の多い問（streamingbench-realtime-1051、15 枚）を 1 問回した。メモリに収まり、記号も読めた
- 生の出力: 139 のリポジトリの `outputs/2026-12-15_17-18-55_x4_vlm_s1/`
  - `answers.jsonl`: `prediction`・`hit` が VLM で選ぶ形。`mechanical_*` が機械的に選ぶ形。`chosen_number` は VLM が選んだ選択肢の数
  - `analysis/vlm_compare.json`
  - `analysis/score_merged.json`
  - smoke は `outputs/2026-12-15_smoke_x4_vlm_s1/`

## 結果 [データ]

**正答**

| | 機械的に選ぶ（x4） | VLM で選ぶ（s1） |
|---|---|---|
| 映画の差し込みの 170 問 | 155（91.18） | 104（61.18） |
| うち VLM を呼んだ 114 問 | 99 | 48 |
| Counting 193 問 | 87.56 | 61.14 |
| Real-Time 2,500 問 | 88.80 | 86.76 |

既存（OneStreamer の 86.28 の実行）は、Counting 54.92、Real-Time 86.28。

**動いたもの**

- 読めない答えは 0 問。生の出力は 114 問とも `A`〜`D` の 1 文字ちょうど
- 入力はすべて 1280×704 だった。いちばん多い 15 枚の問で入力は 13,606 トークン、GPU メモリの最大は 11,985 MiB
- 1 問の時間は平均 2.5 秒、最大 6.5 秒。114 問で合計 283 秒

**114 問の移り変わり**

| 両方正解 | 機械的だけ正解 | VLM だけ正解 | 両方不正解 |
|---|---|---|---|
| 43 | 56 | 5 | 10 |

**VLM が選んだ数と no → yes の回数の比べ**

- 少ない 73 問、同じ 41 問、多い 0 問。VLM は回数より大きい数を一度も選んでいない
- 選んだ選択肢の位置（4 つを小さい順に並べて 1〜4 番目）
  - VLM: 1 番目 16、2 番目 53、3 番目 43、4 番目 2
  - 正解: 1 番目 8、2 番目 27、3 番目 41、4 番目 38

**渡した枚数（= no → yes の回数）ごと**

| 枚数 | 問 | VLM で選んで正解 | 機械的に選んで正解 | VLM が選んだ数（問の数） |
|---|---|---|---|---|
| 1 | 7 | 7 | 7 | 1: 7 |
| 2 | 9 | 8 | 8 | 2: 9 |
| 3 | 9 | 8 | 8 | 2: 2、3: 7 |
| 4 | 18 | 16 | 17 | 3: 3、4: 15 |
| 5 | 18 | 5 | 16 | 3: 5、4: 11、5: 2 |
| 6 | 16 | 1 | 15 | 3: 5、4: 8、5: 3 |
| 7 | 15 | 1 | 11 | 3: 2、4: 4、5: 3、6: 6 |
| 8 | 4 | 1 | 2 | 3: 1、4: 1、7: 2 |
| 9 | 8 | 0 | 7 | 4〜8 |
| 10 | 7 | 0 | 6 | 3〜6 |
| 12・13・15 | 3 | 1 | 2 | 12、9、12 |

- 4 枚までは、VLM で選ぶ形と機械的に選ぶ形の正答がほぼ同じ（43 問中 39 と 40）
- 5 枚以上では、VLM で選ぶ形の正答が大きく下がる（71 問中 9 と 59）
- 回数が正解と同じなのに、VLM がそれより少なく選んだ問が 45 問ある

**VLM だけ正解だった 5 問**: どれも no → yes の回数が正解より多く、VLM が 1〜3 少なく選んで当たったもの。

| 問 | 動画 | 回数 | 正解 | VLM |
|---|---|---|---|---|
| streamingbench-realtime-0511 | sample_73 | 3 | 2 | 2 |
| streamingbench-realtime-1190 | sample_79 | 4 | 3 | 3 |
| streamingbench-realtime-1191 | sample_79 | 5 | 4 | 4 |
| streamingbench-realtime-0109 | sample_87 | 7 | 4 | 4 |
| streamingbench-realtime-1045 | sample_99 | 8 | 7 | 7 |

## 渡したフレームを見た [データ]

回数が正解と同じなのに VLM が少なく選んだ問から 3 問を選び、渡したフレームを並べて見た（AI）。3 問とも、渡したフレームは全部、作品名と年の字幕の付いた映画の場面だった。映画ではない差し込みは入っていない。

| 問 | 動画 | 回数 = 正解 | VLM | 字幕の作品名（フレームの順） |
|---|---|---|---|---|
| streamingbench-realtime-1213 | sample_77 | 6 | 4（選択肢 0・2・4・6） | Harry Potter、The Dark Knight、（字幕なしの Joker 2 枚。Frame 3・4 は The Dark Knight と 1989 年の Batman に見える）、My Fair Lady、My Fair Lady、Half Nelson |
| streamingbench-realtime-1141 | sample_90 | 10 | 4（選択肢 4・7・8・10） | Spider-Man: Far from Home ×2、Super Buddies ×2、Dune ×2、Malcolm & Marie ×2、The Greatest Showman ×2 |
| streamingbench-realtime-0965 | sample_88 | 7 | 4（選択肢 4・6・7・8） | When Harry Met Sally、Jurassic Park ×3、No Country for Old Men ×2、Eraserhead |

- 図: [1213](figures/2026-12-15-vlm-s1-realtime-1213.jpg)、[1141](figures/2026-12-15-vlm-s1-realtime-1141.jpg)、[0965](figures/2026-12-15-vlm-s1-realtime-0965.jpg)
- 3 問とも、同じ作品が別々の差し込みで 2〜3 回出ている

## 解釈 [仮説]

- **VLM は、フレームの枚数ではなく作品の数を数えているのかもしれない。** 見た 3 問の字幕の作品の数（およそ 4〜5）に一番近い選択肢を選んでいる。1141 は作品が 5 つで、選択肢 4・7・8・10 のうち一番近いのは 4。0965 は作品が 4 つで、選んだのは 4。12/15 の壁打ちで「同じ作品が別々の差し込みで何度も出る動画がある」と心配していたことが、厳選の頼み方を通して起きている可能性がある
- 枚数が少ないうちは同じ作品が重なりにくいので、4 枚まではほぼ回数どおりに選ぶ、という結果とも合う
- ほかの説明もあり得る
  - 4B が 5 枚以上を数えきれない
  - 「the number of frames is the largest possible number」という書き方で、上限より小さく選ぶ方へ引っ張られた（VLM は 4 番目の選択肢をほとんど選ばず、回数より大きくも選ばない）
  - 見たのは 3 問だけで、作品の数で数えているかは確かめていない
- 映画ではない差し込みを外す働きは、この結果からは見えていない。VLM だけ正解だった 5 問は、そうだった可能性がある（未確認）

## 次に確かめられること（未決、林と決める）

- 少なく選んだ 73 問で、字幕の作品の数と VLM の選んだ数が合うかを見る（作品の数で数えているかの確かめ）
- VLM だけ正解だった 5 問のフレームを見る（映画ではない差し込みを外したのか）
- プロンプトを直す。同じ作品でも別の差し込みなら数える、と書く。上限の書き方を変える。回数も答えさせて中を見る。どれも新しい版として spec に追記して決める

## 関連

- [spec](../specs/2026-12-15-streamingbench-counting-vlm-choice-spec.md)
- [x4 の判定の記録（155/170）](2026-12-14-streamingbench-counting-no-intro-prompts-170q.md)
- [壁打ちメモ](../../../../secretary/notes/brainstorm/2026-12-13-counting-cheat-then-clean.md)
