---
date: 2026-11-20
project: agentic-streaming-videoqa
topic: Step 8 Step 7 の 30 問の動画を最初から読み、4 つの記録の作り方の効率（メモリ・処理時間）と性能を比べる
status: approved
tags: [spec, streaming, efficiency, onestreamer, short-term-memory, streamingbench]
---

# Step 8: 30 問の動画で、記録の作り方ごとの効率と性能を、最初から読んで比べる

- 全体: [計画の全体](2026-11-19-stm-00-overview-spec.md)
- 林の指示（2026-11-20 02:45、寝る前）: 30 問を優先して（時間があればさらに）、動画を最初から読んで記録を書いていく実験。知りたいのは、メモリの効率・処理時間・性能の比較。比べるのは 3 つの記録の作り方と、OneStreamer 本来の使い方のやり直し。終わったら、実験の設定（目的・立ち位置・なぜ 30 問か・将来の拡張）と結果を HTML にまとめて Claude の artifact に置く
- 承認: 上の指示で、計画から実行までを任された（林は寝ている）。下の「AI が決めたこと」は、林が起きてから確かめる
- 立ち位置: Step 7（8B で証拠をあぶり出し、記録に取れているかを確かめる）、Step 3（直近の記録だけで全問を解かせて精度を比べる）に続く 3 つ目。**記録の作り方を最初から試したときの、メモリや処理時間などの効率**を測る。時間がかかるので 30 問（の動画）に絞る

## 対象

- まず: Step 7 の 30 問（`configs/experiments/step7_sample.json`）の動画 28 本。各動画の質問すべて（142 問）に答える
- 時間があれば: Step 5 の 50 本（`outputs/rs-os4b/videos.json`、A・B は Step 5 で回し済み）に、OneStreamer 本来の記録を足す

## 比べる 4 つ

| 名前 | 記録の作り方 | 質問の時刻 t に持っているもの |
|---|---|---|
| A（区切って書く） | 15 秒ごとに区切り、終わった区切りの映像（1 fps）から文章を 1 つ書く。指示文 `prompts/record_clip_v1.txt`、OneStreamer-4B の重み | 最後に書き終わった 1 つ |
| B（毎秒書き直す） | 手が空いたら、届いている最新の秒から 15 秒前までの映像で文章を 1 つ書き直す | 最後に書き終わった 1 つ |
| C（OneStreamer の記録を直近だけ残す） | OneStreamer 本来と同じ書き方（下）。書く手間は同じ | 記録のうち直近 15 秒のもの |
| OneStreamer 本来 | 公式の書き方そのまま（1 秒ごとに、直近 32 秒・4 fps の映像を見て Silence・Observe・Summary を判断して書く） | 記録すべて（12,000 トークンの予算）＋直近 16 枚の画像（元の大きさ） |

- A・B は Step 5 と同じ仮想の時計（遅れたら古い入力を飛ばす）。`experiments/real_streaming.py` に動画の一覧を渡せるようにする。画像は動画を先頭から 1 回だけ順に読む（Step 7 で確かめたとおり、seek と同じ画素）
- OneStreamer 本来は、公式の `run_shared_caption_pass` と同じ順で `VideoCaptionSession.step` と `finalize_caption_boundary` を呼び、1 秒ごとの処理時間・GPU メモリの最大・入力トークン数を測る（新しいスクリプト `experiments/onestreamer_stream.py`）。書いた記録が本番の記録と同じかも確かめる

## 答えさせ方（公式の答えさせ方、最大 16 トークン、温度 0）

- A・B: 記録だけ（画像なし）・記録＋今の 1 枚（Step 5 と同じ）
- OneStreamer 本来・C: 画像なし・今の 1 枚・直近 16 枚（本番）。それぞれ 2 つの条件で答える
  - **上限**: 計算が間に合う前提。t までに書いた記録すべて（本番と同じ）
  - **実時間**: t までに処理が終わった秒の記録だけ（AI が決めたこと 1）

## 測るもの

- 性能: 正答率（Step 7 の 30 問と、28 本の全 142 問）
- 処理時間: 書く処理の GPU 時間 ÷ 動画の長さ（1 を超えると追いつかない）、遅れ
- メモリ: 答えるときのメモリの文のトークン数、書くときの入力トークン数、書くとき・答えるときの GPU メモリの最大

## AI が決めたこと（林が起きてから確かめる）

1. OneStreamer 本来が追いつかないとき、入力を飛ばさず順番に処理する（順番待ち）。飛ばすと OneStreamer の会話の履歴が変わり、本来の使い方ではなくなるため。秒 s の処理が終わる時刻 = max(s+1, 前の処理が終わった時刻) + その秒の処理時間。質問への答えは、t までに処理が終わった秒の記録で作る（質問の時刻に出す Summary の締め（STREAM_END）は実時間の条件では使わない）
2. N は 15 秒だけ（Step 3 で 5・10・15 の差が小さかったため。時間を優先）
3. 画像を読む時間は処理時間に入れない（A・B・OneStreamer 本来のどれも）

## Microsteps

- [x] 8.1 `real_streaming.py` に動画の一覧（`--videos`）と、画像の読み方の変更（11cc919）
- [x] 8.2 `experiments/onestreamer_stream.py`（公式の書き方の時間・メモリの計測、上限と実時間で答える）と、1 本の試走（本番の記録と一致するか）（11cc919。sample_71 の 60 秒まで: 質問の時刻 2 つとも本番の記録と一致、1 秒あたり約 1.0 秒）
- [x] 8.3 GPU 0〜3 のキューで回す（30 問の動画 → 50 本）（03:15 開始、`outputs/queue-step8/`、tmux `step8-gpu0〜3`。28 本は 06:32 に終わった。50 本の OneStreamer 本来は回している途中）
- [x] 8.4 まとめ（`analysis/step8_summary.py`）と research-workspace への記録（[実験の記録](../experiments/2026-11-19-short-term-memory-and-evidence-distance.md) の Step 8）
- [x] 8.5 HTML のまとめ（Claude の artifact。Notion に埋め込むことも考える）（https://claude.ai/artifact/L4tYv7Q2daDZo61rteMTEg、元の HTML は `artifacts/short-term-memory-report/index.html`）

## 対象外

- A・B の指示文の改善、N を変えること、間引き・軽いモデルとの連携
