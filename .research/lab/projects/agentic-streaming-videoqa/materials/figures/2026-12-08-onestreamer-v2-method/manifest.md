# OneStreamer v2 の手法図（2026-12-08、たたき台）

スライドと論文の両方に載せる提案手法の図。AI（Claude）が spec をもとに描いたたたき台で、林はまだ確認していない。

| ファイル | 中身 |
|---|---|
| `method.svg` | 元の図（幅 1400 px） |
| `method.pdf` | 論文用（ベクター、フォント埋め込み済み、Type 3 なし） |
| `method.png` | スライド用（1.5 倍、2100 px） |
| `src/make_method.py` | 図を作るスクリプト |

## 図の中身と根拠

- (a) 記録の段階（質問を知らない）: OneStreamer-4B（図では VLM）が文章の記録を書く（窓 32 秒、変えない）。並行して、素の Qwen3-VL-4B（図では VLM）が 1 秒ごとに CHANGE / NONE の 1 語で答え、CHANGE の秒の最後の 1 枚を元の解像度で残す。最初の 1 秒は判断によらず残す（図では `start`）
- (b) 答える段階（質問の時刻 t_q）: 質問＋文章の記録すべて＋残したフレームすべて（t_q まで）を OneStreamer-4B に入れて答える。残したフレームは直近 16 枚の代わりに入れる。Counting 以外の質問は直近 16 枚のまま
- 根拠: [spec](../../../specs/2026-12-08-onestreamer-v2-counting-frame-select-spec.md) §2・§4.1・§4.2
- 説明用の例: 映像のサムネイル（実際の動画の画像は使わず、図形で描いた）、時刻（0・84・97・131・205・236 秒）、記録の文章、質問文は実データではない。映画の差し込みの中に 2 つのショット（84 秒・97 秒）がある例は、答える側のプロンプトの「1 つの差し込みに切り替わりが複数ありうる」に合わせた

## 拡張性のための描き方（2026-12-08、林の指示）

- モデルは名前を出さず、付け替えできる「VLM」として描く（プラグの印）。役割は 3 つ: 文章の記録を書く VLM、フレームを選ぶ VLM、答える VLM。今の実験での中身は、書く・答える VLM が OneStreamer-4B、選ぶ VLM が素の Qwen3-VL-4B-Instruct
- フレームを選ぶ部分は変えず、何を残すかは「選ぶ基準（プロンプト）」で決まる形にした。StreamingBench では変化が現れたところ（ショットの切り替わり）を残しているだけで、ほかのベンチマークでは動作のフレームを切り出す必要がある（林）。図では基準の例として「shot changes（StreamingBench）」「action frames（other tasks）」を並べた。動作のフレームを選ぶ基準は、まだ作っていない
- 毎秒の判断は一般化して KEEP / SKIP と描いた（今の実験の出力は CHANGE / NONE）

## 作り直すとき

```bash
cd src && python3 make_method.py   # ../method.svg
cd .. && uvx --from cairosvg cairosvg method.svg -o method.pdf
uvx --from cairosvg cairosvg method.svg -o method.png -s 1.5
```

フォントは Liberation Sans（Arial と同じ字幅）と DejaVu Sans Mono。
