# Counting 5〜8枚目の比較案

[PowerPoint](Counting-5-8.pptx) ｜ [PDF](Counting-5-8.pdf)

A・B・Cの順に各4ページ。図の緑枠は挿入開始の候補、青い角丸はVLM、灰色の六角形は機械的な集計、紫は質問と選択肢。画像はStreamingBench sample_80_realの抜粋で、1秒ごとの連続画像やモデルの実測出力を示すものではない。選択肢の記号は説明用。

## 5　候補フレームの取得

| A | B | C |
|---|---|---|
|[![5A](5A.png)](5A.png) [図のみ](5A-figure.png)|[![5B](5B.png)](5B.png) [図のみ](5B-figure.png)|[![5C](5C.png)](5C.png) [図のみ](5C-figure.png)|

## 6　回答方法

| A | B | C |
|---|---|---|
|[![6A](6A.png)](6A.png) [図のみ](6A-figure.png)|[![6B](6B.png)](6B.png) [図のみ](6B-figure.png)|[![6C](6C.png)](6C.png) [図のみ](6C-figure.png)|

## 7　実験設定

| A | B | C |
|---|---|---|
|[![7A](7A.png)](7A.png) [図のみ](7A-figure.png)|[![7B](7B.png)](7B.png) [図のみ](7B-figure.png)|[![7C](7C.png)](7C.png) [図のみ](7C-figure.png)|

## 8　結果

| A | B | C |
|---|---|---|
|[![8A](8A.png)](8A.png) [図のみ](8A-figure.png)|[![8B](8B.png)](8B.png) [図のみ](8B-figure.png)|[![8C](8C.png)](8C.png) [図のみ](8C-figure.png)|

[機械選択の集計](../../../experiments/2026-12-14-streamingbench-counting-no-intro-prompts-170q.md) と [VLM選択の実験仕様](../../../specs/2026-12-15-streamingbench-counting-vlm-choice-spec.md) に基づく。VLM選択の測定値は未掲載。8Cの各マスは1問分の集計単位で、左右の位置は質問IDに対応しない。