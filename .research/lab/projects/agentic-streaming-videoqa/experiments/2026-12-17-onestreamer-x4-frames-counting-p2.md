---
date: 2026-12-17
project: agentic-streaming-videoqa
type: experiment
status: done
spec: ../specs/2026-12-17-onestreamer-x4-frames-counting-spec.md
tags: [onestreamer, streamingbench, counting, x4, frame-replace]
---

# x4 の置き換え: 質問の直前に数え方の 1 文を足した版 p2（2026-12-17）

[最初の版 p1](2026-12-17-onestreamer-x4-frames-counting.md)（92/170）に、`</RECENT_VISUAL_CONTEXT>` の直後・`Question:` の直前に 1 文を足した（[spec 追記 1](../specs/2026-12-17-onestreamer-x4-frames-counting-spec.md)）。「フレームがなければ 0」は書いていない（林）。ほかの条件は p1 と同じ。

```text
Count the candidate frames above as described in the system prompt, and choose the option closest to that count.
```

## 結果

**170 問で 107/170（62.94）。p1 と本来の OneStreamer は 92/170。Counting は 54.92 → 62.69、Real-Time は 86.28 → 86.88。**

| 範囲 | 問 | p2 | p1 | 本来の OneStreamer | 機械的（参考） |
|---|---|---|---|---|---|
| 映画の差し込み | 170 | 62.94（107） | 54.12（92） | 54.12（92） | 91.18（155） |
| 候補 0 枚 | 56 | 100.00（56） | 73.21（41） | 100.00（56） | 100.00（56） |
| 候補 1〜4 枚 | 43 | 32.56（14） | 34.88（15） | 41.86（18） | 93.02（40） |
| 候補 5 枚以上 | 71 | 52.11（37） | 50.70（36） | 25.35（18） | 83.10（59） |
| Counting | 193 | 62.69 | 54.92 | 54.92 | — |
| Real-Time 全体 | 2,500 | 86.88 | 86.28 | 86.28 | — |

- 問ごとの移り変わり（本来 → p2）: 両方正解 78・本来だけ正解 14・p2 だけ正解 29・両方不正解 49
- p1 → p2: 両方正解 88・p1 だけ正解 4・p2 だけ正解 19・両方不正解 59
- 読めない答え 0、OOM 0

### 答えた数 − 候補の枚数（p2）

| 候補 | 少ない / 同じ / 多い | 差の内訳 |
|---|---|---|
| 0 枚 | 0 / 56 / 0 | 56 問とも 0 を選んだ（p1 は 15 問が 1〜3） |
| 1〜4 枚 | 1 / 15 / 27 | +1 が 7、+2 が 12、+3 が 6、+4・+5 が 1 ずつ（p1 は 1 / 16 / 26） |
| 5 枚以上 | 28 / 29 / 14 | −1 が 18、−2 が 9、−3 が 1、+1 が 13、+2 が 1（p1 は 30 / 26 / 15） |

- 選択肢のうち一番大きい数を選んだ問: 70/170（p1 は 68）

## 読み [AI の読み、未確認]

- **足した 1 文で直ったのは、候補 0 枚の問だけ**。15 問すべてが 0 を選ぶようになり、増えた 15 問はほぼこれ。「0 は書かない」でも、フレームがないことから 0 を選べた（林が 4 番で期待した判断）
- **候補 1〜4 枚の問で候補の数を超える癖は、ほとんど変わらない**（26 → 27/43）。+2 が多い。足した 1 文の「数えて一番近いもの」は、ここでは守られていない。記録の文章を数えているのか、大きい選択肢に寄っているのか（一番大きい選択肢を選んだ問は 70/170）は、まだ分けていない
- **候補 5 枚以上はほぼ同じ**（36 → 37/71）。候補より少なく答える問が 28/71 残る
- 機械的に選ぶ形（155/170）との差の多くは、候補 1〜4 枚（14 vs 40）と 5 枚以上（37 vs 59）にある

## 実行の記録

- コード: `exp/frame-select` の `053b17b`（push 済み）。`--x4-prompt p2`
- 実行: 139 の RTX A6000（GPU 0）、`GPUS=0 RUN_ID=2026-12-17_17-58-28-x4frames-p2 VIDEOS=all X4_PROMPT=p2 repro/framesel/run.sh x4`、終了コード 0。170 問とも出力の `x4_prompt` が `p2`
- 組み立てた会話の文の最後（`</RECENT_VISUAL_CONTEXT>` → 足した 1 文 → `Question:`）を、モデルを呼ばずに出して確かめた
- 出力: OneStreamer の worktree の `Eval/outputs/OneStreamer-4B/streamingbench/2026-12-17_17-58-28-x4frames-p2/`（`analysis/summary.md`・`summary.json` は `score_x4.py` の出力）
