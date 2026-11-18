---
date: 2026-11-19
project: agentic-streaming-videoqa
topic: Step 0 新リポジトリの準備
status: implemented
tags: [spec, short-term-memory, repository]
---

# Step 0: 新リポジトリの準備

- 全体: [計画の全体](2026-11-19-stm-00-overview-spec.md)
- リポジトリ: `/mnt/HDD18TB/hayashi/2026_11_hayashi_short_term_memory`（`tamaki-lab/2026_11_hayashi_short_term_memory`、林が作って clone 済み。空）

## 目的

自分の研究のコード（ビューア、解析、短期メモリの実験）を、OneStreamer の再現リポジトリと分けて置く。

## 構成

```text
README.md  requirements.txt  .gitignore
configs/paths.example.yaml   configs/paths.yaml（git 管理外）   configs/experiments/*.yaml
prompts/                      # 1 プロンプト 1 ファイル（例 record_clip_v1.txt）
third_party/OneStreamer/      # submodule（https://github.com/MCG-NJU/OneStreamer.git、338e5fe）。書き換えない
stm/                          # 共通の部品
  config.py                   # paths.yaml の読み込み
  datasets/streamingbench.py  # 注釈・質問の時刻・time の区間・動画の場所
  results.py                  # 再現の出力（条件ごとの正誤・記録のイベント）の読み込み
  coverage.py                 # カバー率・距離・窓の幅
  memory/                     # 短期メモリ（Step 3・5）
  onestreamer.py              # 公式コードとのつなぎ（Step 3）
experiments/                  # モデルを動かす（GPU）
analysis/                     # 出力を読んで数える・グラフ（GPU なし）
tools/viewer/                 # ビューア（Step 1）
annotations/                  # 人が付けたデータ（git 管理）
tests/                        # 標準ライブラリの unittest
outputs/                      # 生の出力（git 管理外）
```

## 読むデータ（paths.yaml に書く。中身は変えない）

- StreamingBench の注釈: `/mnt/HDD18TB/hayashi/data/StreamingBench/_annotations_github/questions_real.json`（2,500 問。`time` = 区間、`time_stamp` = 質問の時刻、`task_type`）
- 動画: `/mnt/HDD18TB/hayashi/data/_onestreamer_reconstructed/StreamingBench/videos/`（500 本、H.264 720p）
- 本番の予測（記録の文・正誤）: `.../2026_11_hayashi_onestreamer_recon/Eval/outputs/OneStreamer-4B/streamingbench/merged-recon2-3-4-predictions.jsonl`（`sample_id`、`end` = 質問の時刻、`memory_text`、`hit`）
- 記録のイベント（時刻付き）: 同じ場所の `recon{2,3,4}-full/memory/streamingbench/memory/shared_timelines/**`（動画ごと。`causal_events` に kind・start・end・text、`runtime_seconds`）
- 直近の枚数を変えた結果: `.../Eval/outputs/_analysis/2026-11-12_*-{recent1,sweep-r2,r4,r8,r16}-streamingbench/` と `2026-11-11_10-32-28-noframe-sb/`（`shard-*.jsonl` の `sample_id`・`mode`・`hit`）
- 注釈と予測の結び付けは、作り直した注釈と同じ規則（動画・質問文・質問の時刻）。結べない 5 問は除外して数を記録する

## Microsteps

- [x] 0.1 骨組み（README、.gitignore、requirements.txt、configs/paths.example.yaml、stm/config.py）
- [x] 0.2 公式コードを submodule で追加（338e5fe に固定）
- [x] 0.3 StreamingBench の読み込みと再現の出力の読み込み（stm/datasets/streamingbench.py、stm/results.py）と test
- [x] 0.4 カバー率の計算（stm/coverage.py）と test

## 成功条件

- `python3 -m unittest` が通る
- 2,500 問のうち 2,495 問が注釈と予測で結び付く（過去の分析と同じ数）
- 正答率の再計算が、本番 86.28、直近 16 枚だけ 86.12 と一致する
