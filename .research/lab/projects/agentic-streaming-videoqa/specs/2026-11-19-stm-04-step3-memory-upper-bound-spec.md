---
date: 2026-11-19
project: agentic-streaming-videoqa
topic: Step 3 実験 2a 短期メモリの性能の上限
status: approved
tags: [spec, experiment, short-term-memory, onestreamer, gpu]
---

# Step 3: 実験 2a 短期メモリの性能の上限

- 全体: [計画の全体](2026-11-19-stm-00-overview-spec.md)

## 問い

直近 N 秒（N = 5・10・15）だけを覚えるメモリで、計算がいくらでも間に合うなら、StreamingBench でどこまで解けるか。直近の画像をそのまま持つ方法・全部の記録を持つ方法と比べる。

## メモリの 3 つの形（質問の時刻 t に手元にあるもの）

- **C 足して捨てる**: OneStreamer が 1 秒ごとに書いた記録（本番の `causal_events`）のうち、Observe（kind=response）は end が (t−N, t] に入るもの、Summary は start ≥ t−N かつ end ≤ t のもの。公式の `MemoryBank.render('hierarchical', events)` でそのまま文にする。新しく記録は書かない
- **A 区切り型**: 0 秒から N 秒ごとの区切り [kN, (k+1)N] のうち、(k+1)N ≤ t の最後の 1 区間の映像（1 fps）から、普通の指示文（`prompts/record_clip_v1.txt`）で記録を 1 つ書く
- **B 作り直し型**: [t−N, t] の映像（1 fps）から、同じ指示文で記録を 1 つ書く
- A・B の記録は、公式と同じ形（`<LONG_TERM_VIDEO_MEMORY>`、`<EVENT_CAPTIONS>` の 1 行、`[s-e]` 付き）に入れる
- A・B の記録を書くモデル: まず OneStreamer-4B の重み（普通の指示文、制御トークンなし）。余裕があれば Qwen3-VL-4B-Instruct

## 答えさせ方

- 公式の `OneStreamerEngine.answer`（システムプロンプト、質問文、最大 16 トークン、温度 0、`source_pixels`、採点）をそのまま使い、メモリの文と画像だけを差し替える（`repro/analysis/noframe_answer.py` と同じやり方）
- 渡すもの: 「メモリだけ（画像なし）」と「メモリ＋今の 1 枚」
- 比べる相手: 既存の結果（全部の記録だけ 59.2、全部の記録＋1 枚 80.6、直近 16 枚だけ 86.1）と、新しく回す「直近の画像だけ 6 枚・11 枚」（5 秒・10 秒分）

## 最初のテスト（差分を切る）

- C で N を無限大（全部の記録、12,000 トークンの予算も公式どおり）にして作った文が、本番の `memory_text` と全問で一致する（GPU なし）
- 本番どおりの入力（記録＋16 枚）で 50 問を答えさせ、本番の予測と一致する（GPU）

## 測るもの

- 正答率（全体・タスク別・Step 2 のカバー率の区分別）
- 記録を 1 回書く時間（A・B）、答える時間、GPU メモリの最大量、記録のトークン数、答えるときの入力トークン数

## 実行（GPU 0〜3、tmux のキュー、止まったら続きから）

1. C（N = 5・10・15 × 画像 0・1 枚）: 答えるのが 15,000 回
2. 直近の画像だけ 6 枚・11 枚: 5,000 回
3. A・B の記録（OneStreamer-4B、N = 15 → 10 → 5）: 記録が 2,500 × 6 回、答えるのが 30,000 回
4. 余れば A・B を Qwen3-VL-4B で

## Microsteps

- [x] 3.1 公式コードとのつなぎ（stm/onestreamer.py）と、差分を切ったときの一致の test
- [x] 3.2 C のメモリと答えさせる実験のスクリプト（experiments/upper_bound.py、configs/experiments/upper_bound_*.yaml）
- [x] 3.3 A・B の記録を書くスクリプトと指示文 v1（prompts/record_clip_v1.txt）
- [x] 3.4 GPU のキューに積んで回す（experiments/queue.sh）
- [ ] 3.5 集計（analysis/upper_bound_summary.py）と research-workspace への結果の記録

## 成功条件（実装）

- 3.1 の 2 つのテストが通る
- 各実行の出力フォルダに、使った設定・指示文のコピーと、問題ごとの jsonl が残る

## 注意

- A・B の指示文は AI が書いた第 1 版。林は起きてから中身を確かめる
