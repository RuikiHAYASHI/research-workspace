# VLM で選ぶ形（s1）の分析（2026-12-15）

- 目的: x4 の判定の 114 問で、VLM で選ぶ形（s1）が回数より少なく選ぶ理由を調べる。林の依頼「もっとたくさん分析してきて」
- 結果と解釈: [実験の記録](../2026-12-15-streamingbench-counting-vlm-choice-s1-x4.md) の「追加の分析」
- 元にした出力（139 の `2026_12_hayashi_streamingbench_counting/outputs/`）
  - `2026-12-15_17-18-55_x4_vlm_s1/answers.jsonl`: VLM で選ぶ形の結果
  - `2026-12-15_18-02-26_x4_vlm_s1_analysis/`: この分析の入力と出力
    - `caption_sheets/`: no → yes 230 回のフレームの字幕の切り出し
    - `titles.txt`: AI が `caption_sheets/` を見て書き起こした作品名
    - `rising_events.json`: no → yes の分類
    - `rows.json`・`summary.txt`: `analyze.py` の出力

実行方法:

```bash
/mnt/HDD18TB/hayashi/envs/onestreamer-eval/bin/python analyze.py \
  --repo /mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting \
  --answers outputs/2026-12-15_17-18-55_x4_vlm_s1/answers.jsonl \
  --analysis-dir outputs/2026-12-15_18-02-26_x4_vlm_s1_analysis
```
