---
date: 2026-11-22
project: agentic-streaming-videoqa
type: experiment-spec
status: approved
topic: OneStreamer が記録を書くときの窓の長さだけを 32 秒から 16 秒に変える（StreamingBench Real-Time、50 本）
---

# OneStreamer の記録の窓を 16 秒にする実験（50 本）

## 1. 目的と経緯

- 11/20 の MTG で「記録を作るときの窓を 32 秒から 15 秒にすると良くなり、Counting だけ逆転した」と報告した。しかし実際にやったのは別の実験で、OneStreamer-4B に別の指示文で直前 15 秒から文章を 1 つ書かせたもの（資料 §3 の B）だった（[議事録の訂正](../meetings/2026-11-20-mtg.md)）
- そこで、**OneStreamer 本来の動作のまま、記録を書くときの窓の長さだけを変えた**ときに、正答率・時間・記録の中身がどう変わるかを確かめる
- 承認: 2026-11-22、林（「コード上で16秒分になるように確認が取れているなら進めてほしい」）。1 回ごとに履歴のターン数と映像の範囲も記録し、16 秒になっていることを実行でも確かめる
- 林の判断（2026-11-22）: まず窓 16 秒、動画 50 本で様子を見る。実行時間なども記録して、あとから分析できるようにする。同じ文の繰り返しの割合も比べる

## 2. 変えるもの・変えないもの

**変える値は 1 つだけ**: 設定 `caption.context_frames` を 128 → **64**（4 fps × 16 秒）。

OneStreamer は記録を書くとき、毎秒「その 1 秒の映像（4 枚）＋そのとき書いた出力」を 1 ターンとして会話の履歴に足し、`history[-max_rounds:]` で古いターンを捨てる（`caption_video.py`）。窓が W 秒なら、1 回書くときの入力は「今の 1 秒を含む W 秒分の映像」と「直前 W−1 回分の自分の出力（何も書かなかった回の `</Silence>` を含む）」。窓 16 秒では、映像も自分の出力も 16 秒より前は見えなくなる。これは OneStreamer 本来の窓の仕組みどおり。

**変えないもの**（86.28 を出した実行と同じ）:

- コード: `2026_11_hayashi_onestreamer` の `repro/reconstructed`（`b2d1839`）。作り直した注釈、OneStreamer-4B の重み、Python 環境（`envs/onestreamer-eval`）
- 1 秒ごとに 1 回書くこと、指示文・制御トークン、画像の大きさ、出力の上限、greedy デコード
- 質問の時刻に出させるまとめ（summary、履歴には戻さない）
- `</Silence>` を履歴に残すこと（答えるときの記録には、もともと入らない）
- 答える処理（記録すべて最大 12,000 トークン＋直近 16 枚 1 fps＋質問）、採点
- GPU は RTX A6000、1 枚に 1 プロセス

## 3. データ

- StreamingBench Real-Time（作り直した注釈）の**動画 50 本、その全問（250 問）**
- 50 本は Step 5・Step 8 と同じもの（`2026_11_hayashi_short_term_memory/outputs/rs-os4b/videos.json`）。問題の内訳: Object 51、Attribute 38、Action 37、Prospective 25、Clips Summarize 25、Text-Rich 20、Spatial 19、Event 14、Counting 12、Causal 9。**Counting は 12 問しかない**ので、Counting について言えることは弱い
- 動画ごとに全問を回すのは、まとめを出させる時刻（質問の時刻）を 32 秒の実行と同じにするため
- 窓 32 秒の既存の結果（`recon2-3-4` を合わせたもの）で、この 250 問は 87.6%

## 4. 実装

新しいブランチ `exp/record-window` を `repro/reconstructed`（`b2d1839`）から作る。worktree は `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window`。公式の設定ファイルは書き換えない。

1. **窓の上書き**（`Eval/run_script/recipes.py` の `protocol`）: 環境変数 `ONESTREAMER_CONTEXT_FRAMES` があるときだけ、`caption.context_frames` をその値にする。ないときは今と全く同じ。設定は manifest と記録のキャッシュの指紋に入るので、32 秒の記録とは混ざらない
2. **時間などの記録**（`caption_optimized.py` の `run_shared_caption_pass`）。測るだけで、モデルの入力・出力は変えない
   - 1 回書くごとに: かかった時間（`step_seconds`）、入力トークン数（`input_tokens`）を出力の記録に足す
   - 質問の時刻のまとめ: かかった時間（`finalize_seconds`）
   - 動画ごとに: GPU の名前、GPU メモリの最大値（`peak_gpu_memory_mb`）
   - 答える処理の時間とトークン数は、もともと記録される
3. **起動**（`repro/window/`）: 問題の一覧 `ids50.txt` と、試走 → 窓 16 秒の全 250 問 → 窓 32 秒の回し直し（同じ 250 問）を順に回すスクリプト。中では既存の `repro/run.sh`（公式の `eval_queue.py`）を使う
4. **まとめ**（`repro/window/analyze_window.py`）: 次の 3 つを並べた表を作る
   - 窓 32 秒（既存の結果）、窓 32 秒（回し直し）、窓 16 秒
   - 正答率: 全体とサブタスク別
   - 時間: 動画 1 秒あたりの記録の処理時間、1 回書く時間の分布、入力トークン、GPU メモリの最大値、答える時間
   - 記録の中身: 出力の種類（standby / response / summary）の回数、response の平均の長さ、**同じ文の繰り返しの割合**（直前 5 回の response のどれかと同じ文の割合。繰り返しの間隔の分布も）、答えるときの記録のトークン数

窓 32 秒の回し直しをするのは、(a) 時間を記録する処理を足しても出力が変わらないことを、既存の記録と比べて確かめるため、(b) 同じ条件で 1 回ごとの時間を比べる対照を作るため。

## 5. 確かめること

- [ ] 窓 16 秒の manifest の設定を、86.28 の実行の manifest と比べて、違いが `caption.context_frames` だけ（と run-id・問題の一覧）であること
- [ ] 試走（各ジョブ 1 問）が通り、出力の記録に `step_seconds`・`input_tokens` が入り、窓 16 秒の入力トークンが 32 秒より少ないこと
- [ ] 窓 32 秒の回し直しの出力が、既存の記録と一致する割合を報告する（一致しない場合も、その割合と例を報告する）
- [ ] 250 問の両方の実行が終わり、まとめの表ができていること

実装の成功は上の 4 つ。科学的な結果（16 秒が良いか悪いか）は、どちらでも報告する。

## 6. 実行

- サーバー 139 の GPU 0〜3、tmux のセッション `os-window`。同じ出力先で動いているものがないか確かめてから起動する
- run-id: `win16-50`（窓 16 秒）、`win32-50`（窓 32 秒の回し直し）。出力は worktree の `Eval/outputs/OneStreamer-4B/streamingbench/<run-id>-*`（git の追跡外）。止まったら同じコマンドで続きから回る
- 時間の見込み: 50 本は動画 6.1 時間分。窓 32 秒の実測（動画 1 秒あたり 1.59 秒）から、GPU 4 枚で窓 16 秒が 1.5〜2 時間、32 秒の回し直しが約 2.5 時間（推定）
- 実験の記録は `experiments/2026-11-22-onestreamer-record-window.md` に書く

## 7. 対象外

- 窓 16 秒以外の長さ（5・10・20 秒など）、全 2,500 問、ほかのベンチマーク。50 本の結果を見てから決める
- `</Silence>` を履歴から外すなど、窓以外の変更
- 答える処理の変更（記録だけで答える、画像なしなど）
