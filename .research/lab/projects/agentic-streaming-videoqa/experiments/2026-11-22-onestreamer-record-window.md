---
date: 2026-11-22
project: agentic-streaming-videoqa
type: experiment
status: running
spec: ../specs/2026-11-22-onestreamer-record-window-spec.md
tags: [onestreamer, streamingbench, record-window]
---

# OneStreamer の記録の窓を 16 秒にする実験（50 本、2026-11-22〜）

- 計画: [計画書](../specs/2026-11-22-onestreamer-record-window-spec.md)（承認 2026-11-22）
- きっかけ: 11/20 MTG で「窓を 15 秒にした」と報告した実験は、実は別の実験だった（[議事録の訂正](../meetings/2026-11-20-mtg.md)）。OneStreamer 本来の動作のまま、記録を書くときの窓だけを変える
- コード: `2026_11_hayashi_onestreamer` のブランチ `exp/record-window`（`fa2f057`、`repro/reconstructed` の `b2d1839` から）。worktree `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window`
- 対象: StreamingBench Real-Time（作り直した注釈）の動画 50 本・全 250 問（Step 5・8 と同じ 50 本）。Counting は 12 問だけ

## コードを読んで確かめたこと [コード]

- 記録を書くとき、毎秒「その 1 秒の映像（4 枚）＋そのとき書いた出力」を 1 ターンとして履歴に足し、`history[-max_rounds:]` で古いターンを捨てる（`caption_video.py`）。`max_rounds = context_frames // fps`
- なので、窓 W 秒で 1 回書くときの入力は、「今の 1 秒を含む W 秒分の映像」と「直前 W−1 回分の自分の出力」。`</Silence>` の回も履歴に残る。質問の時刻のまとめ（STREAM_END）は履歴に戻さない
- 答えるときの記録（`MemoryBank`）は response と summary だけで、standby は入らない
- 窓 32 秒の全問の記録（記録を書いた回 58,466 回）では、1 回の出力はすべて 1 行・時刻 1 つ（平均 96 文字）。書く時刻と書かれている時刻の差は中央値 1 秒で、32 秒分をまとめ直しているわけではない
- ただし、記録を書いた回の 74% が直前 5 回のどれかと同じ文（同じ文の間隔は中央値 2 秒、99% が 32 秒以内）。例: sample_14 で「鶏肉をパン粉のボウルに入れる」が 67〜619 秒に 271 回。映像で本当に同じ動作が続いているのか、窓の中の自分の出力を写しているのかは、まだ目で確かめていない

## 実装（`fa2f057`）

- `recipes.protocol`: 環境変数 `ONESTREAMER_CONTEXT_FRAMES` があるときだけ `caption.context_frames` を上書き
- `run_shared_caption_pass`: 測るだけ。1 回ごとに `step_seconds`・`input_tokens`・`context_rounds`（履歴のターン数）・`context_video_start/end`、まとめごとに `finalize_seconds`、動画ごとに `gpu_name`・`peak_gpu_memory_mb`
- `repro/window/`: `ids50.txt`、`queue_window.sh`（窓 16 秒 → 窓 32 秒の回し直し）、`analyze_window.py`（まとめ）

## 試走（2026-11-22、1 問: streamingbench-realtime-0637、45 秒、GPU 0・1）[実験]

| | 窓 16 秒 | 窓 32 秒 |
|---|---|---|
| 履歴のターン数（5 秒おき） | 1, 6, 11, 16, 16, 16, … | 1, 6, 11, 16, 21, 26, 31, 32, 32 |
| 履歴の映像の幅の最大 | 16.0 秒 | 32.0 秒 |
| 書くときの入力トークン（10・20・40 秒目） | 2,667・3,751・3,859 | 2,667・4,897・7,381 |
| 1 回書く時間（中央値） | 0.70 秒 | 1.01 秒 |
| 記録の処理時間（45 秒の動画） | 37.2 秒 | 51.7 秒 |
| GPU メモリの最大 | 9,451 MB | 10,350 MB |
| 既存の記録（86.28 の実行）と同じ出力 | 42/45 秒 | **45/45 秒** |

- 窓 16 秒で、履歴が 16 ターン・16 秒分で止まることを確かめた
- 窓 32 秒は既存の記録と全秒一致した。時間を測る処理を足しても、出力は変わらない
- manifest の設定（protocol）を 86.28 の実行と比べると、違いは窓 16 秒の `caption.context_frames`（128 → 64）だけ。指紋の一部（注釈・動画）が違うのは、選んだ問題の数が違うため（この問題の注釈の行は完全に同じ）
- 質問の時刻のまとめ（finalize）は 0.0001 秒で、この問題では生成していなかった。理由は見ていない（窓とは関係ない）

## 本番

- 2026-11-22 21:24 開始。139 の GPU 0〜3、tmux `os-window`（`repro/window/queue_window.sh`）。窓 16 秒（`win16-50`）→ 窓 32 秒の回し直し（`win32-50`）
- 見込み: 窓 16 秒が 1.5 時間前後、32 秒が 2.5 時間前後（試走の時間からの推定）
- 出力: worktree の `Eval/outputs/OneStreamer-4B/streamingbench/win16-50-full`・`win32-50-full`（git の追跡外）
- まとめ方:

```bash
cd /mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window
O=Eval/outputs/OneStreamer-4B/streamingbench
python3 repro/window/analyze_window.py --ids repro/window/ids50.txt \
  --cond "32s（既存）=/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_recon/$O/merged-recon2-3-4-predictions.jsonl" \
  --cond "32s（回し直し）=$O/win32-50-full" --cond "16s=$O/win16-50-full" \
  --reference "32s（既存）" --out Eval/outputs/window-analysis/<日時>
```

## 結果

（回し終わったら書く）
