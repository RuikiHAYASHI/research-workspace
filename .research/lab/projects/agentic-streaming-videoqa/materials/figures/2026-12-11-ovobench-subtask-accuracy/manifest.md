# OVO-Bench のサブタスク別正答率（OneStreamer-4B の再現、2026-12-11）

林の依頼（2026-12-11）で、12/19 発表スライド 7 枚目の StreamingBench の「タスク別正答率（%）」と同じ書式で、OVO-Bench の再現結果をサブタスクごとの横棒グラフにした。AI（Claude）が作成。

| ファイル | 中身 |
|---|---|
| `ovobench_subtask_accuracy.pptx` | PowerPoint のグラフ 1 枚（スライドに貼る用。7 枚目と同じ横位置・幅で、12 本あるので高さだけ伸ばした） |
| `ovobench_subtask_accuracy.png` | 確認用の画像（matplotlib、Noto Sans CJK JP） |
| `ovobench_subtask_accuracy.csv` | グラフの数値 |
| `src/build_chart.py` | 作るスクリプト |

## 数値

- 記憶あり（OneStreamer の既定）の再現。`2026_11_hayashi_onestreamer_recon/Eval/judge_outputs/OneStreamer-4B/ovobench/{recon-rt-full,recon-bwd2-full,recon-fwd-full}/memory/ovobench/metrics.json` の `task_subtask_accuracy` を 100 倍して小数 2 桁に丸めた
- [実験の記録 §2](../../../experiments/2026-11-11-onestreamer-ovobench-ovbench-results-and-failures.md) の表（記憶あり、小数 1 桁）と一致することを確かめた。Overall 72.10
- 注釈の一部を作り直して回しているので参考値（再現ログ §8.1）

## 書式

- 色・フォント・軸は、発表スライドの `ppt/charts/chart2.xml`（7 枚目）の値をそのまま使った。棒 `8EBAD3`、強調 `2D4F9D`、軸 0〜100（20 刻み、`0.00`）、文字 Arial 15pt、タイトル 24pt 太字
- 並びは上から Real-Time（6）→ Backward（3）→ Forward（3）。REC を「Counting」と書いて濃い色にした（StreamingBench の Counting に合わせた）
- 日本語の名前は、StreamingBench と同じ意味のものは 7 枚目と同じ言葉にした（OCR = 文字理解、ACR = 行動認識、ATR = 属性認識、STU = 空間理解、OJR = 物体認識）。FPD = 将来予測、EPM = 出来事の記憶、ASI = 動作の順序、HLD = 幻覚検出、SSR = 手順の認識、CRR = 手がかりの出現

## 作り直すとき

```bash
uvx --with python-pptx --with matplotlib python src/build_chart.py \
  /mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_recon/Eval/judge_outputs/OneStreamer-4B/ovobench .
```

## 確かめていないこと

- PowerPoint で開いての見た目の確認はしていない（この環境に LibreOffice がない）。python-pptx で読み直して、種類・項目・値は確かめた
