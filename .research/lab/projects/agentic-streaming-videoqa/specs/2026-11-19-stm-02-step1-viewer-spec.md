---
date: 2026-11-19
project: agentic-streaming-videoqa
topic: Step 1 証拠の区間を見て確かめるビューア
status: implemented
tags: [spec, viewer, streamingbench]
---

# Step 1: ビューア

- 全体: [計画の全体](2026-11-19-stm-00-overview-spec.md)

## 目的

StreamingBench の各問題で、動画・質問の時刻 t・`time` の区間・直近 15 秒・OneStreamer の記録を 1 画面で見比べ、`time` が本当に証拠の場面かを林が自分の目で確かめる。

## 仕様

- 標準ライブラリの HTTP サーバー（Flask は無い）。動画は Range 要求に対応して途中から再生できる
- 起動: ターミナルの前面で `python3 tools/viewer/server.py --port 8765`、`Ctrl+C` で止める（常駐させない）。手元からは `ssh -L 8765:localhost:8765`
- 一覧: 全 2,500 問。絞り込み（タスク、正規化カバー率の区間、窓の長さの区間、条件ごとの正誤、確認用だけ、記入済み・未記入）と並べ替え（窓の長さ、窓の終わりからの距離）
- 詳細:
  - 動画とタイムライン（`time` の区間、直近 15 秒 [t−15, t]、t を色分け）。ボタン「窓の頭へ」「直近 15 秒の頭へ」「t へ」。t で自動で止める
  - 質問・選択肢・正解、数字（カバー率・距離・窓の幅）、条件ごとの正誤（直近 0・1・2・4・8・16 枚、記録あり・なし、本番）
  - OneStreamer の記録（時刻付き。窓の中の行と直近 15 秒の行に色）
  - Step 4 の結果があれば、証拠の事実と、含むと判定された行も表示する
- 記入欄: `time` は証拠の場面か（はい / 一部 / いいえ / 分からない）、本当の証拠の時刻（秒）、メモ。自動で `annotations/streamingbench_evidence_check.jsonl` に追記保存（同じ問題は最後の行が有効）
- 確認用の 30 問: タスク（10 種類）× 正規化カバー率（0% / 一部 / 100%）からなるべく偏りなく、乱数の種を固定して選ぶ。`annotations/streamingbench_check_sample.json` に保存

## Microsteps

- [x] 1.1 サーバー（API と動画の Range 配信）
- [x] 1.2 画面（一覧・動画・タイムライン・記録・記入欄）
- [x] 1.3 確認用 30 問の選び方と README の使い方

## 成功条件

- 起動して一覧が出る、動画が途中から再生できる、記入が保存されて再読み込みで戻る（curl と短い自動 test で確かめる。ブラウザでの見た目は林が確認）
