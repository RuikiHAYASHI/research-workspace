---
date: 2026-11-19
project: agentic-streaming-videoqa
topic: Step 4 実験 3 記録に証拠が残っているか
status: approved
tags: [spec, experiment, evidence, qwen3-vl-8b, gpu]
---

# Step 4: 実験 3 記録に証拠が残っているか

- 全体: [計画の全体](2026-11-19-stm-00-overview-spec.md)
- 前提: StreamingBench の `time` を証拠の区間とみなす。前提が怪しい問題は段 1 で分かるようにする
- モデル: Qwen3-VL-8B-Instruct（林の許可で `/mnt/HDD18TB/hayashi/data/models/Qwen3-VL-8B-Instruct` にダウンロード）。段 1 も段 2 も同じモデル

## 段 1: 証拠の事実を作る（映像を見る）

- 入力: W = [s, min(e, t)] の映像（1 fps、32 枚を超えたら等間隔に 32 枚）、質問、選択肢、正解
- 出力（JSON）: `answerable`（yes / partial / no、最初に答える）、`facts`（答えに必要な事実 1〜3 個の短い英文）、`approx_time`（区間の中のおおよその秒）
- 指示文: `prompts/evidence_facts_v1.txt`

## 段 2: 記録の中にあるか（テキストだけ）

- 入力: 段 1 の事実と、OneStreamer の記録（t までの全イベント。行番号・時刻付き）
- 出力（JSON）: 事実ごとに `status`（contained / partial / absent）と `lines`（行番号）
- 指示文: `prompts/evidence_judge_v1.txt`
- 集計: 事実が記録にあるか、ある行は W の中か外か、t からの距離、正誤との関係（あるのに不正解 = 読み落とし）

## 進め方

1. 100 問（タスク × カバー率で偏りなく、種を固定）で段 1・段 2 を回し、ビューアに表示する
2. 続けて全 2,500 問（GPU が空いていれば）
3. Step 3 の短期メモリ（A・B・C）にも段 2 を使い、N 秒だけ残したときに事実が何割残るかを出す（時間があれば）

## Microsteps

- [ ] 4.1 段 1 のスクリプトと指示文
- [ ] 4.2 段 2 のスクリプトと指示文
- [ ] 4.3 100 問を回してビューアに表示
- [ ] 4.4 全問を回して集計し、research-workspace に記録

## 成功条件（実装）

- 段 1・段 2 の出力が JSON として読める割合を数えて報告する（読めないものは捨てずに生の文を残す）
