# s3（8B）が機械的に選ぶ形に負けた 15 問のフレーム（2026-12-15）

- 目的: s3 を 8B で回したとき、機械的に選ぶ形は正解・s3 は不正解だった 15 問で、VLM に渡したフレームを見て確かめる。林の依頼「残りの15問のフレームを見て確かめよう」
- 結果と解釈: [実験の記録](../2026-12-15-streamingbench-counting-vlm-choice-s3-x4-8b.md) の「負けた 15 問のフレームを見た」
- 出力（139 の `2026_12_hayashi_streamingbench_counting/outputs/2026-12-15_19-45-28_x4_vlm_s3_8b_losses/`）
  - `<video>.jpg`: 動画ごとに、負けた問で渡したフレームを並べたもの（F 番号は VLM に渡した順、秒、字幕の作品名、`NOT-IN-ANN` は注釈の外、`2nd-in-seg` は区間の中の 2 回目）
  - `index.txt`: 問ごとに、何枚目までを渡したか、正解・VLM・作品の数・選択肢
- 代表の 3 枚は `../figures/2026-12-15-vlm-s3-loss-sample-{90,86,93}.jpg` に写した

実行方法:

```bash
cd /mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting
/mnt/HDD18TB/hayashi/envs/onestreamer-eval/bin/python /mnt/HDD18TB/hayashi/research-workspace/.research/lab/projects/agentic-streaming-videoqa/experiments/2026-12-15-vlm-choice-s3-losses/make_sheets.py --repo . \
  --rows outputs/2026-12-15_19-26-50_x4_vlm_s3_8b_analysis/rows.json \
  --answers outputs/2026-12-15_19-19-59_x4_vlm_s3_8b/answers.jsonl \
  --events-dir outputs/2026-12-15_18-02-26_x4_vlm_s1_analysis --out outputs/<日時>_x4_vlm_s3_8b_losses
```
