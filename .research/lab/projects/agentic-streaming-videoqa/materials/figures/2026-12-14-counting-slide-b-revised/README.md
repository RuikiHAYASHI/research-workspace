# 予備分析スライド・B案の修正（2026-12-14）

[編集可能なPowerPoint](counting-b-revised.pptx)

## スライド全体

![B案修正版](counting-b-revised.png)

## グラフ部分の図

![2つのベンチマークのタスク別正答率](counting-b-graphs.png)

## 今回の変更

- 初回3案の2枚目を基準に、右側のグラフ2つを横に並べた。
- グラフの高さを457pxから350pxへ変更。gapWidthを55から180に増やし、棒を細くした。幅・高さは1280×720のスライド座標。
- 左の説明は1個のネイティブテキストブロック。「予備分析の設定」「Countingタスク」の短い第1階層見出しと、第2階層の説明で構成。
- 共通情報として、逐次到着する映像に対する認識・記憶等の評価、OneStreamerの再現、回答時の入力を記載。
- OneStreamer-4B、StreamingBench Real-Time、OVO-Benchの直後に、それぞれ論文引用をリンク付きで追加。
- 見出し28pt、説明24ptのNoto Sans JP。行送りは30pt／26ptに指定し、改行後の空きを抑えた。
- 「林, OneStreamer再現」の出典表示と、「OVO-Benchは…」の注釈をスライド上から削除。再構成注釈に関する注意は発表者ノートに保持。
- 元の22項目の値を変更せず、Countingの棒を濃い青で強調。
- PowerPointのネイティブグラフ2個、左の文章ブロック1個、論文ハイパーリンク3本を確認。LibreOfficeでPDF化し、全12項目のOVO-Benchラベルと文字の配置を確認。

## 原典・数値

- StreamingBench [Lin+, ICASSP2026](https://ieeexplore.ieee.org/document/11463959)
- OVO-Bench [Niu+, CVPR2025](https://openaccess.thecvf.com/content/CVPR2025/html/Niu_OVO-Bench_How_Far_is_Your_Video-LLMs_from_Real-World_Online_Video_CVPR_2025_paper.html)
- OneStreamer [Zeng+, arXiv2026](https://arxiv.org/abs/2610.01762)
- [OVO-Benchの再現値CSV](../2026-12-11-ovobench-subtask-accuracy/ovobench_subtask_accuracy.csv)
- StreamingBenchは既存発表資料の記録窓32秒の再現値。Countingは54.92%。OVO-BenchのRECは36.25%。ベンチマーク間の難易度の直接比較ではなく、それぞれの内部でCountingが低いことを示す。

## 図の保存・今後の修正方針

ユーザーの指定により、作成した図・スライド画像はresearch-workspaceのmaterials/figuresに蓄積する。今回はスライド全体PNGとグラフ部分PNGを保存した。チャットで画像が表示されるとは断言しない。

右のグラフ2つの横並びを維持する。第1階層は短い見出しにし、情報は説明の階層に置く。改行後の行間を広くしない。モデル・ベンチマークの論文引用を名前の後ろに付け、独自の発表者名を出典として記載しない。
