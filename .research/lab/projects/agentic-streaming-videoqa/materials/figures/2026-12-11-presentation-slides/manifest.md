# 12/19 発表スライドの 8・9・10・12・13 枚目と追加の 1 枚（2026-12-11、たたき台）

林から受け取った発表スライド（`20261219_________1_.pptx`、28 枚）をもとに、林の依頼（研究の概要、提案手法の全体像の説明、フレーム選択の図の作り直しと説明、実験設定、定量的結果）を埋めた。研究の概要から Counting に特化した書き方にしている（林の指示）。AI（Claude）が作ったたたき台で、林はまだ確認していない。

出力: [`../../2026-12-11-1219-presentation-slides.pptx`](../../2026-12-11-1219-presentation-slides.pptx)（29 枚。元のファイルは変えていない）

| 枚目 | 変えたこと |
|---|---|
| 8 研究の概要 | 目的の 1 行と、課題・提案・結果の 3 枚のカード |
| 9 提案手法の全体像 | 林の図はそのまま。タイトルの下に記録時・回答時の説明 2 行、右下に「Counting 以外は直近 16 枚のまま」 |
| 10 Counting に対するフレーム選択 | 図を作り直した。左に記録時の判定の説明、右上に判定 1 回分の実例（sample_75 の 21 秒目、講師 → 映画で CHANGE）、下に sample_75 の 271 秒までの時間軸（人手の差し込みの区間と残した 30 枚） |
| 12 実験設定 | データ、モデル、比べる方法の表、評価 |
| 13 定量的結果 | 正答率の棒グラフ（PowerPoint のグラフ）と、3 つの数字（152 問の 59.87%、OOM 23 問、今見えている数 23.81%） |
| 14（追加）定量的結果：残した枚数と GPU メモリ | 入力トークン数と GPU メモリの散布図（PowerPoint のグラフ）、回答時とフレーム選択の計算量（11/27 MTG の「メモリ量も載せる」） |

各スライドにスピーカーノート（説明と出典）を付けた。

## 数値の出典

- 正答率・OOM・計算量: [実験の記録](../../../experiments/2026-12-08-onestreamer-v2-frame-select.md)の 55 本・193 問（`fsel-p1-all`）。`answer/v2/shard-0-of-1.jsonl` から正答数を数え直し、記録の値（193 問 96 / 106、映画の差し込み 91 / 92、OOM でない 152 問 91 / 87、今見えている数 5 / 13）と一致することを確かめた（2026-12-11）
- OOM の 23 問のうち既存で正解だったのは 10 問（映画の差し込み 5 問＋今見えている数 5 問）
- 記録なし・既存の Counting 以外の正答率（79〜96%）: 発表スライドの 7 枚目のグラフ
- 文章の記録の処理時間（動画 1 秒あたり 1.57 秒）: 実験の記録の 10 本の節。フレーム選択の 1.31 秒は 55 本の値で、同時に動かしたときの測定はしていない
- 10 枚目の時間軸: `fsel-p1-all/select/sample_75_real.json` の `kept_times`（271 秒まで 30 枚）、林の注釈 `streamingbench_movie_insertions/sample_75_real.json`。判定の実例は同じファイルの 18〜21 秒目の `raw`（NONE, NONE, NONE, CHANGE）
- GPU メモリは MiB を 1,024 で割って GB と書いた
- `answer_points.json`: `answer/v2/shard-0-of-1.jsonl` から問ごとの入力トークン数・GPU メモリの最大・状態を抜き出したもの（14 枚目の散布図の元）

## 作り直すとき

```bash
V=/mnt/HDD18TB/hayashi/data/StreamingBench/videos/sample_75_real.mp4; F=/tmp/slide-frames; mkdir -p $F/step
for t in 18.75 19.75 20.75 21.0 21.25 21.5 21.75; do ffmpeg -v error -y -ss $t -i $V -frames:v 1 -vf scale=480:-2 $F/step/$(printf %06.2f $t).jpg; done
uvx --with python-pptx python src/build_slides.py <元の発表スライド.pptx> $F answer_points.json ../../2026-12-11-1219-presentation-slides.pptx
```

## 確かめたこと・していないこと

- skill の `validate.py`（元のファイルとの比較）: 指摘は元のファイルにもあるコメントの作者 ID の重複 27 件だけ
- **PowerPoint・LibreOffice で開いての確認はしていない**（この環境に LibreOffice がない）。図形・画像・文字の配置は自作の簡易描画（PIL、Noto Sans CJK JP）で見て、はみ出しと重なりを直した。グラフは簡易描画では描いていない
- 15 枚目（定性的結果）、16 枚目（まとめ）、17 枚目以降（旧案と補足）は触っていない
