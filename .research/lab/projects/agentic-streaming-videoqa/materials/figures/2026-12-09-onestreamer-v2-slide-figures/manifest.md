# OneStreamer v2 のスライド 10・11 枚目の図（2026-12-09、たたき台）

12/19 の発表スライド（`20261219___________.pptx`）の 10 枚目（提案手法の全体像）と 11 枚目（タスク別のフレーム選択）の図。林が先輩と話し合って作った図の構成（入力動画 → タスク別フレーム選択 → 画像列、テキストメモリ、質問 → VLM（OneStreamer）→ 回答）はそのままにし、入力動画を実際の Counting の動画に替え、テキストメモリなどの塊をアイコンと中身のある形に描き直した。AI（Claude）が描いたたたき台で、林はまだ確認していない。

| ファイル | 中身 |
|---|---|
| `slide10_overview.svg` / `.png` | 10 枚目の全体像（PNG は 1.5 倍、2400 px） |
| `slide11_detail.svg` / `.png` | 11 枚目のタスク別のフレーム選択（PNG は 1.5 倍、2400 px） |
| `slide10-11.pptx` | 同じ 2 枚を PowerPoint の図形（文字・四角・線・画像）で組んだもの。文字や色をそのまま直せる |
| `src/extract_frames.sh` | 動画から図に使うフレームを取り出す |
| `src/make_figs.py` | 図を作るスクリプト（配置はここで決める） |
| `src/make_pptx.py` | `make_figs.py` の配置のまま、描く先を PowerPoint にして pptx を作る |
| `slide10_v2.svg` / `.png`、`slide10-v2.pptx` | 10 枚目の 2 版（林が作り直した 10 枚目をもとに描き直したもの）。下の「10 枚目の 2 版」 |
| `src/make_slide10_v2.py` | 10 枚目の 2 版を作るスクリプト（SVG と pptx の両方） |
| `slide10_v3.svg` / `.png`、`slide10-v3.pptx` | 10 枚目の 3 版（下の答える段階を左右対称に並べ直したもの）。下の「10 枚目の 3 版」 |
| `src/make_slide10_v3.py` | 10 枚目の 3 版を作るスクリプト（SVG と pptx の両方、位置の一覧も出す） |

## 図の中身と根拠（すべて実データ）

- 動画: StreamingBench Real-Time の `sample_75_real`（講師の解説の途中に映画が差し込まれる）。問は 271 秒の Counting（"How many times in total have movie clips been inserted during this person's explanation so far?"、正解 B = 5）
- 映画の差し込み（黄色の帯、1〜5）: 林の人手の注釈（`/mnt/HDD18TB/hayashi/data/_annotations/streamingbench_movie_insertions/sample_75_real.json`）の 21–27・50–55・169–199・209–214・230–243 秒
- 残したフレーム 30 枚（桃色）: `fsel-p1-10` の `select/sample_75_real.json` の `kept_times` のうち 271 秒までのもの。各枚が講師か何回目の差し込みかは、取り出した画像を目で見て付けた（`make_figs.py` の `LAB`）。200.75 秒は講師、209.75 秒は差し込み 4 の映画
- 直近 16 枚: 255〜270 秒（1 fps）。すべて講師
- テキストメモリの文: 既存の予測（`merged-recon2-3-4-predictions.jsonl`）のこの問の `memory_text` から 4 行を抜き出し、一部を「…」で省略した
- 回答: v2（`fsel-p1-10/answer/v2`）は B = 5 で正解、既存（窓 32 秒の記録＋直近 16 枚）は C = 3 で不正解。11 枚目の下の「参考」はこの既存の答え
- この問は v2 が当たった例。10 本 50 問では v2 29 問・既存 28 問の正解で、差はまだ判断できない（[実験の記録](../../../experiments/2026-12-08-onestreamer-v2-frame-select.md)）。スライドでは例として載せる

## 描き方

- 色はスライドに合わせた: 提案で足した部分は桃色（`#A02A93`）、OneStreamer のままの部分は緑・灰（`#155B50`・`#A9BAC7`）、質問は赤、映画の差し込みは黄色
- フレーム選択は質問を知らない段階で 1 秒ごとに行うので、桃色の枠と判定の目盛りは質問の線（271 秒）の左で止めた
- アイコン（文書・写真・チップ）は図形で描いた線画（1 色）
- フォントは Noto Sans CJK JP と DejaVu Sans Mono
- 映画のフレームは StreamingBench の動画から取った。スライドには出典（StreamingBench sample_75）を添える

## pptx（2026-12-09 追加）

- 発表スライド（`20261219___________.pptx`）を型として読み、10・11 枚目だけを残してタイトル以外を消し、図を描いた。スライドの大きさ・テーマ・レイアウト・フォントは発表スライドと同じなので、10・11 枚目に貼り替えられる。発表スライド自体は変えていない
- 10 枚目の本文（「回答時に渡すフレームをタスクによってかえるよ」）と、11 枚目の右の 10 枚目の縮小図は消した。スピーカーノートは元のまま
- 図は幅 33.0 cm（1 px = 0.0206 cm、文字の大きさは px × 0.585 pt）。小さい文字（時刻の目盛り、フレームの秒数）は 7〜8 pt
- まとまりごとにグループにした（入力動画のフィルム、時間軸と映画の差し込み、残した時刻の目盛り、残したフレーム 30 枚、テキストメモリ、1 秒ごとの判定、直近 16 枚、各アイコン）
- フレームは幅 640 px で取り出して入れた（SVG・PNG は 320 px）
- 確かめたこと: XML がすべて整形式で参照先がすべてあること、セクションの一覧に外したスライドの番号が残っていないこと、pptx を読み戻して図形の位置・大きさ・切り抜きを描き直すと SVG 版と同じ配置になること。**PowerPoint・LibreOffice で開いての確認はしていない**（この環境に入っていない）。文字の縦の位置は Noto Sans JP の字形の値から決めたので、少しずれることがある

## 10 枚目の 2 版（2026-12-09）

林が 1 版の pptx をもとに 10 枚目を作り直した（入力動画のフィルムの上に横長の VLM、その下に「【提案手法】タスク別フレーム選択」、下にテキストメモリ → VLM、画像列 → VLM）。そのスクリーンショットから位置を測って同じ配置で描き、次を足した（林の指示）。

- 入力動画の各フレームから下への矢印（質問より前の 14 枚。1 版では 1 枚目にだけあった）と、その下のフレームの列。残すフレームはそのままの画像、捨てるフレームには「捨てるマーク」（60% の白で薄めて赤い × を重ねたグループ）をかぶせる。林が自分でマークをかぶせるので、ここでは左から 1 枚目だけにマークを付けた。**どのフレームにマークを付けるかは、実際の選択の結果ではなく説明用**
- 下の VLM に質問（右から）を入れ、回答（下へ）を出す形にした。質問と回答は 1 版と同じ実データ（271 秒の問、v2 の答え B = 5）
- 林の版から変えたところ: 桃色の枠と上の VLM の帯を右へ 38 px（0.78 cm）広げた（下の列の 14 枚目は質問の時刻をまたぐので、枠からはみ出さないように）。上の VLM の文字は矢印と重ならないよう 7・8 本目の矢印のあいだに置いた
- フィルムの位置・大きさは 1 版と同じなので、`slide10-v2.pptx` の図形をコピーして林のスライドに貼ると位置が合う
- フィルムの各フレームは、20 秒ごとの区間の真ん中（10, 30, …, 270 秒）。動画は `/mnt/HDD18TB/hayashi/data/StreamingBench/videos/sample_75_real.mp4`
- 確かめたこと: 1 版と同じ（XML・参照先・セクション、読み戻しの配置）。PowerPoint で開いての確認はしていない

## 10 枚目の 3 版（2026-12-09）

林が 2 版をもとに 10 枚目を直した（捨てるマークをゴミ箱のアイコンにし、左から 1・2・5・6・7・8・14 枚目に付けた。質問の赤い破線を、下の列の 14 枚目の右端の時刻から枠の上を通して下ろした。下はテキストメモリ → VLM ← 質問、VLM → 回答）。下（答える段階）が右に寄ってバランスが悪いので、並べ直してほしいという林の指示で直した。上半分はスクリーンショットから測った林の版のまま。

- 下の 4 つを、桃色の枠の中心（左から 15.74 cm）を軸に左右対称にした。画像列は枠の下の中心からまっすぐ VLM へ下ろす
- テキストメモリと質問の箱を同じ大きさにし、VLM からの間隔をそろえた。質問の箱は中身（? の丸と「質問」）を中央に置いた
- 質問の破線は、質問の時刻から下りて、右から質問の箱へ入る（1 回曲がる）
- 回答は VLM の真下。枠 → VLM と VLM → 回答の矢印の長さをそろえた
- ゴミ箱と ? の丸は、林のアイコンに近い形を図形で描いた（林のスライドではアイコンを使っている）
- 2026-12-09 追記（林の指示）: 捨てるフレームには、フレームと同じ大きさの白い四角（不透明度 60%、PowerPoint の透過性 40%）をかぶせて画像を薄くし、その上にゴミ箱を置いた。白い四角とゴミ箱は 1 つのグループ「捨てるマーク」
- 確かめたこと: 2 版と同じ。PowerPoint で開いての確認はしていない

林のスライドの図形を動かすときの位置（PowerPoint の「サイズと位置」の値。スライドの左上から）:

| 図形 | 左（cm） | 上（cm） | 幅（cm） | 高さ（cm） |
|---|---|---|---|---|
| VLM（答える） | 14.54 | 12.33 | 2.39 | 1.36 |
| テキストメモリの箱 | 7.28 | 12.33 | 5.53 | 1.36 |
| 質問の箱 | 18.67 | 12.33 | 5.53 | 1.36 |
| 回答の箱 | 13.47 | 15.15 | 4.54 | 1.36 |

## 作り直すとき

フレームは git で追跡しない場所に取り出す。

```bash
bash src/extract_frames.sh /tmp/onestreamer-v2-slide-frames
cd src && python3 make_figs.py /tmp/onestreamer-v2-slide-frames .. && cd ..
uvx --from cairosvg cairosvg slide10_overview.svg -o slide10_overview.png -s 1.5
uvx --from cairosvg cairosvg slide11_detail.svg -o slide11_detail.png -s 1.5
```

pptx は幅 640 px のフレームで作る。

```bash
bash src/extract_frames.sh /tmp/onestreamer-v2-slide-frames640 640
uvx --with python-pptx python src/make_pptx.py <発表スライド.pptx> /tmp/onestreamer-v2-slide-frames640 slide10-11.pptx
```

10 枚目の 2 版:

```bash
python3 src/make_slide10_v2.py svg /tmp/onestreamer-v2-slide-frames .
uvx --from cairosvg cairosvg slide10_v2.svg -o slide10_v2.png -s 1.5
uvx --with python-pptx python src/make_slide10_v2.py pptx <発表スライド.pptx> /tmp/onestreamer-v2-slide-frames640 slide10-v2.pptx
```

10 枚目の 3 版（最後の引数に位置の一覧の出力先を渡す）:

```bash
python3 src/make_slide10_v3.py svg /tmp/onestreamer-v2-slide-frames .
uvx --from cairosvg cairosvg slide10_v3.svg -o slide10_v3.png -s 1.5
uvx --with python-pptx python src/make_slide10_v3.py pptx <発表スライド.pptx> /tmp/onestreamer-v2-slide-frames640 slide10-v3.pptx /tmp/layout.md
```

2026-12-09 に、フレームを取り出し直して作り直した図が、元の図と画素まで同じになることを確かめた。
