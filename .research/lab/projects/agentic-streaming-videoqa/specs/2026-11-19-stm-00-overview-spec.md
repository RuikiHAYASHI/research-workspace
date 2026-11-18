---
date: 2026-11-19
project: agentic-streaming-videoqa
topic: 11/13 MTG 後の実験計画（短期メモリ・証拠の離れ具合）の全体
status: approved
tags: [spec, short-term-memory, streamingbench, onestreamer, plan]
---

# 短期メモリと証拠の離れ具合の実験計画（全体・2026-11-19）

- 作成: 2026-11-19、AI（Claude）が林と話し合って整理。林が承認し、実装と GPU での実行（寝ている間の tmux 実行を含む）を許可した
- 元: [2026-11-13 MTG 議事録](../meetings/2026-11-13-mtg.md)（教授の方針: OneStreamer をベースに、直近 15 秒だけを覚える短期メモリをベタに作り、処理時間・メモリ・性能を測る。解析は証拠の離れ具合から）
- 締め切りの目安: 2026-11-20（金）13:00 の MTG。途中まででよい

## Step の一覧

| Step | 計画書 | 中身 |
|---|---|---|
| 0 | [リポジトリの準備](2026-11-19-stm-01-step0-repo-setup-spec.md) | 新リポジトリ `tamaki-lab/2026_11_hayashi_short_term_memory` の構成、公式コードの submodule、データの読み込み |
| 1 | [ビューア](2026-11-19-stm-02-step1-viewer-spec.md) | 動画・質問の時刻・`time` の区間・直近 15 秒・記録を 1 画面で見て、確認を記入する |
| 2 | [実験 1: 証拠の離れ具合](2026-11-19-stm-03-step2-coverage-spec.md) | カバー率（窓の長さで正規化）、距離、窓の幅のグラフ |
| 3 | [実験 2a: 短期メモリの性能の上限](2026-11-19-stm-04-step3-memory-upper-bound-spec.md) | 計算が間に合う前提で、A・B・C の 3 つの形と N = 5・10・15 秒の正答率 |
| 4 | [実験 3: 記録に証拠が残っているか](2026-11-19-stm-05-step4-evidence-check-spec.md) | Qwen3-VL-8B で証拠の事実を作り、記録に含まれるかを判定 |
| 5 | [実験 2b: 本当のストリーミング](2026-11-19-stm-06-step5-real-streaming-spec.md) | 最初から読み込み、仮想の時計で遅れ・メモリ量・間に合った分での正答率を測る（動画 50 本） |

## 共通の決まり（林の指示、2026-11-19）

- 計画書は Step ごとに 1 ファイル。各 Step を microstep に分け、**microstep ごとにコミット**する（コードは新リポジトリ、計画書の状態の更新は research-workspace）
- push はしない（林が言ったときだけ）
- GPU は 0〜3 の 4 枚を使ってよい。長いジョブは tmux で回し、トークンを使い切っても GPU が動き続けるようにキューに積んでおく
- 生の出力は新リポジトリの `outputs/<日時>-<名前>/`（git の追跡外）。実験の説明と結果は research-workspace の `experiments/` に書き、コミットのハッシュでつなぐ
- OneStreamer は「論文どおりの動かし方のまま、差分だけを変える」。公式コードは `third_party/OneStreamer/`（submodule、公式 `338e5fe` に固定）を書き換えずに呼ぶ
- 設定は YAML（`configs/`）、プロンプトは 1 つ 1 ファイル（`prompts/`、版を名前に入れる）。実行のたびに、使った設定とプロンプトを出力フォルダにコピーする
- 実行環境: GPU を使うものは `/mnt/HDD18TB/hayashi/envs/onestreamer-eval`（Python 3.10、transformers 4.57.6）。解析・ビューアはシステムの `python3`（matplotlib・numpy・PyYAML がある）

## 実行の順番

0 → 1 → 2（GPU なし）と並べて、3 の GPU ジョブを先にキューへ入れる。3 → 4（100 問 → 全問）→ 5 の順に GPU のキューへ積む。
