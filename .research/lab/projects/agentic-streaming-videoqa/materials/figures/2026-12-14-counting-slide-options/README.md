# Countingスライド案（2026-12-14）

左に文章のテキストブロック1つ、右にグラフ2つのレイアウトを比較するための3案。

- A案：右に上下2段
- B案：右側の中で左右に配置
- C案：右に上下2段、各ベンチマーク内で正答率の降順に配置

[編集可能なPowerPoint（3案）](counting-slide-3-options.pptx)

## A案

![A案](counting-option-1.png)

## B案

![B案](counting-option-2.png)

## C案

![C案](counting-option-3.png)

## 数値・表示の確認

- OneStreamer-4Bの再現値。文章記録と直近16フレームを回答時に入力。
- StreamingBench Real-Timeは既存発表資料の10タスクの値を使用。Countingは54.92%。
- OVO-Benchは[元CSV](../2026-12-11-ovobench-subtask-accuracy/ovobench_subtask_accuracy.csv)と全12項目を照合。Counting（REC）は36.25%。
- OVO-Benchは注釈の一部を再構成しており参考値。各ベンチマーク内でCountingの正答率が低いことを示す。両ベンチマークの難易度を直接比較するものではない。
- A/BのOVO-BenchはReal-Time 6項目、Backward 3項目、Forward 3項目の順。
- グラフは0〜100%で統一したPowerPointのネイティブグラフ。埋め込みExcelデータを含む。
- LibreOfficeでPDFに変換してPNGを作成し、3枚すべてで全12項目のラベル表示を確認。

## チャットでの画像提示メモ

Windows上のローカルファイルをsandboxリンクとしてMarkdownに埋め込むだけでは、ユーザーのチャット画面で画像が表示されないことがある。今回も画像を見られないとのフィードバックがあった。
比較時はPNGを画像として直接表示する。画像をリポジトリにも保存し、このページのように相対参照で一覧表示できる導線を併記する。ローカルファイルへのリンクだけで確認を終えない。
