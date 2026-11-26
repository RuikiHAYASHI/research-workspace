---
date: 2026-11-26
project: agentic-streaming-videoqa
type: experiment-note
topic: 記録の窓の実験が、論文・公式コードとどこまで同じか（GPU 4 枚での動かし方、足したログ、まとめ方）
tags: [onestreamer, streamingbench, record-window, reproduction]
---

# 記録の窓の実験は、どこまで論文どおりか

- 書いた人: AI（Claude）、2026-11-26。林の依頼（「窓の結果の表を作る前に、論文をどれだけ再現できているか、GPU 4 枚でどう動かしたか、実験設定・出力・まとめ方を AI がどこから集め、何を足したかを、初心者向けに」）
- 読み手: OneStreamer のコードを読んだことのない人
- 元の記録: [再現の実行ログ](2026-11-03-onestreamer-reproduction.md)、[窓の実験の計画](../specs/2026-11-22-onestreamer-record-window-spec.md)、[窓の実験の記録](2026-11-22-onestreamer-record-window.md)
- この文書で「確かめた」と書いたものは、コードを読んだか実行して確かめたもの。「AI の読み」と書いたものは確かめていない

## 要点

1. **GPU 8 枚 → 4 枚は、公式のコードがもともと受け付ける使い方で、worker は書き換えていない**。公式の `run_eval_8gpu.sh` は「GPU がちょうど 8 枚か確かめる」だけの 4 行のファイルで、中身の処理（`eval_queue.py`）は GPU の番号の一覧（`--gpus`）を受け取る。4 枚を渡すと、問題を 4 つに分け、worker を 4 つ立てるだけ。各問題への入力と設定は変わらない
2. **論文との一番大きな違いは、GPU の枚数ではなく注釈**。公式のコードが読む StreamingBench の問題ファイル（`StreamingBench.tsv`）が公開されておらず、元のベンチの公開注釈から作り直した。この注釈で、窓 32 秒（公式の設定）の正答率は 86.28（論文 86.9、差 −0.6）
3. **窓の実験では、公式のコードのファイル 2 つに少し足している**。再現（86.28）の段階では、公式のコードはデータと重みの場所の設定ファイル以外変えていない。窓の実験では、(a) 窓の長さを外から変えるスイッチと、(b) 時間などを測るログを足した。(a) は使わなければ何もせず、(b) は測るだけ。窓 32 秒で回し直して、50 本の動画のすべての秒で出力が前と同じだったので、足したことで結果は変わっていない

## 1. 3 つの層: 論文・公式のコード・林の実行

| 層 | 中身 | AI がここから取ったもの |
|---|---|---|
| 論文（OneStreamer） | StreamingBench Real-Time の正答率 86.9 など、Table 1 の数値 | 比べる相手の数値だけ |
| 公式のコード（`MCG-NJU/OneStreamer` の `338e5fe`） | 評価の手順・設定・採点がすべてコードと設定ファイルに固定されている。説明は `Eval/README.md` と `Eval/docs/` | 実験の設定はほぼすべてここから。窓 32 秒（`context_frames: 128` ÷ 4 fps）も、公式の設定ファイル `Proactive_Eval/OneStreamer/configs/streamingbench.json` の値 |
| 林の実行（139 の RTX A6000 × 4） | 公式のコードを林の非公開リポジトリに複製し、ブランチを分けて動かした | — |

実験の設定は、論文の本文から読み取ったものではなく、公式のコードと設定ファイルから取っている。論文に書かれていない設定（例: OVO-Timing だけ乱数で答えを作る）も、コードに書かれていればそのとおりに動く。

ブランチの関係:

```text
公式 338e5fe（main、触らない）
 └─ repro/table1         … データと重みの場所だけ書き換え（paths.json・models.json）＋起動スクリプト repro/run.sh
     └─ repro/reconstructed … 作り直した注釈を読むように paths.json を向け直す（86.28 を出した実行）
         └─ exp/record-window … 窓のスイッチと、時間などのログを足す（窓 16・8・4 秒の実行）
```

## 2. GPU 8 枚 → 4 枚の対処

### 公式の 8 枚用スクリプトの中身

`Eval/run_script/run_eval_8gpu.sh` は、これで全部:

```bash
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
exec "${EVAL_PYTHON:-python}" "$ROOT/run_script/eval_queue.py" --require-eight "$@"
```

`--require-eight` は「GPU がちょうど 8 枚でなければ止める」という確認だけ。本体の `eval_queue.py` は `--gpus`（初期値 `0,1,2,3,4,5,6,7`）で使う GPU を受け取る。公式も 8 枚以外の使い方を用意していて、README に `--gpus 0`（1 枚）の例があり、StreamingBench 専用の起動スクリプト `Proactive_Eval/OneStreamer/scripts/run_streamingbench.sh` には 8 枚の確認がない。

AI が作った `repro/run.sh`（`Eval/` の外）は、この `eval_queue.py` を `--gpus 0,1,2,3` で呼ぶ。足したのは使い勝手の部分だけ:

- `dry`（GPU を使わず件数と動画の有無を確かめる）・`smoke`（各 1 問の試走）・`full`（全問）の切り替え
- run-id（出力のフォルダ名）を `RUN_TAG` から作る
- 同じ run-id の出力があれば `--resume`（続きから）を付ける
- `SAMPLE_IDS_FILE` で問題を絞る（公式の `--sample-ids` に渡す）
- 起動ログを `Eval/outputs/_launcher_logs/` に残す

つまり `repro/run.sh` で回すのは、公式の `run_streamingbench.sh --gpus 0,1,2,3 --mode infer ...` と同じ処理。

### worker の仕組みと、書き換えが要らなかった理由

公式のコードは、次の順に動く（`eval_queue.py`・`recipes.py`・`worker.py`）。

```text
eval_queue.py（親）
  1. 問題の一覧を読む（2,500 問）
  2. partitions(): 問題を「GPU の枚数」個の組（shard）に分ける
  3. 設定・問題・分け方などを manifest.json に書き、全体から指紋（fingerprint）を作る
  4. shard ごとに worker.py を 1 つ立てる。shard k の worker には GPU gpus[k] だけを見せる（CUDA_VISIBLE_DEVICES）
        worker.py 0（GPU 0）… 自分の shard の問題を 1 問ずつ解き、shards/predictions-000.jsonl に 1 行ずつ足す
        worker.py 1（GPU 1）… predictions-001.jsonl
        worker.py 2（GPU 2）… predictions-002.jsonl
        worker.py 3（GPU 3）… predictions-003.jsonl
  5. 全員が終わったら、抜け・重複・指紋の違いがないか確かめて predictions.json にまとめる
  6. 採点して judge_outputs/.../metrics.json に書く
```

worker は「manifest と自分の番号」を受け取り、自分の shard の問題を解くだけで、GPU が全部で何枚あるかを知らない。GPU の枚数は親が shard を何個作るかにしか効かないので、worker を書き換える必要がなかった（確かめた: コードを読んだ）。

### 問題の分け方（`recipes.partitions`）

- StreamingBench では、**同じ動画の問題は必ず同じ shard に入る**。OneStreamer は動画を先頭から 1 秒ずつ見て記録を書き、その動画の質問すべてがこの 1 本の記録を共有するため
- 動画を「最後の質問の時刻」が遅い順に並べ、そのときいちばん空いている shard に入れる（長い動画から順に配って、仕事量をならす）
- 窓 4 秒の実行では、4 つの shard に 626・626・621・627 問（manifest で確認）

### GPU の枚数で変わるもの・変わらないもの

| | 変わるか | 理由・根拠 |
|---|---|---|
| 各問題への入力（映像、指示文、設定）と、答えの出し方（greedy） | 変わらない | 動画ごとに独立に処理し、動画は shard をまたがない（確かめた: コードを読んだ） |
| 出力の中身 | 変わらなかった | 窓 32 秒の回し直し（50 本）は、最初の実行と shard の組み合わせが違うが、50 本のすべての秒で出力が一字一句同じだった（確かめた: 実行、11/25） |
| 全体の所要時間 | 変わる | 4 枚なら 8 枚のおよそ 2 倍。2,500 問で 14〜19 時間かかった |
| 「動画 1 秒を処理するのにかかる時間」 | 変わらない | 1 枚の GPU で 1 本ずつ処理する速さなので、枚数ではなく GPU の種類で決まる |
| 途中から続きを回せるか | 枚数を変えると回せない | shard の分け方が manifest の指紋に入るので、枚数が変わると公式のコードが「設定が変わった」と止める。11/04 に GPU を 2 枚にしたときは、run-id を変え（`recon4`）、動画ごとに全問済んだ分だけ使って残りを回した |

残る不確かさ: GPU の種類（論文側と A6000）や、1 回に処理する並びの違いで、計算の最後の桁が変わり、まれに出力が変わる可能性はある。確かめようがないので、論文との差（−0.6）の一部がこれかどうかは分からない（AI の読み）。

## 3. 窓 32 秒（86.28）が論文と違うところ

窓の実験の基準（窓 32 秒）は、11/03〜04 に回した 86.28 の実行をそのまま使っている。論文との違いはすべてここに入っている。

| 違い | 何をしたか | 効き方（AI の見立て） |
|---|---|---|
| **問題ファイルを作り直した** | 公式が読む `StreamingBench.tsv` が、公式リポジトリ・Hugging Face・StreamingBench 公式のどこにもなかった。StreamingBench 公式の `questions_real.json`（499 本・2,500 問）から、公式のコードが読む形に作り直した（`repro/reconstruct/build_annotations.py`） | 小〜中。問題の数と内訳は一致。分からないのは、公式のファイルが質問の区間の始まりを 0 以外にしていないか、選択肢の書き方の細部 |
| 3 問の区間の終わりを動画の長さで止めた | 注釈の書き間違い（`00:12450`）の 1 問と、動画より 1 秒長い 2 問 | 小。StreamingBench 公式の評価コードも、動画の終わりまでしか切り出せない |
| 壊れた動画（sample_332）の 2 問を 246 秒で止めた | 配布の動画が 246.4 秒より後で読めない | 小。2,500 問のうち 2 問 |
| 3 回に分けて回して合わせた | 途中で 2 回止まり、`recon2`・`recon3`・`recon4` を合わせて、公式の集計関数で採点した。動画ごとに全問済んだ分だけ使った | なし。上の表のとおり、分け方は出力を変えない |
| GPU の種類と枚数 | RTX A6000 × 4（`recon4` だけ 2 枚） | 上の表のとおり |
| flash-attn の入れ方 | 139 にコンパイラがないので、公式が配っているビルド済みの版を入れた。ほかのライブラリの版は公式の指定とすべて同じ | 小（AI の読み） |

変えていないもの: 公式のコード（推論・採点・設定ファイル）、OneStreamer-4B の重み（Hugging Face の `fba29e6`）、指示文、画像の大きさ、出力の上限、greedy、答えるときの入力（記録すべて最大 12,000 トークン＋直近 16 枚 1 fps＋質問）。

## 4. 窓の実験で、AI が公式のコードに足したもの

ここは「公式のコードは書き換えていない」の例外。ブランチ `exp/record-window` で、`Eval/` の中の 2 つのファイルに足した（`fa2f057`）。別の worktree（`/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window`）で回していて、86.28 の実行のフォルダには触っていない。

### (a) 窓の長さのスイッチ（`Eval/run_script/recipes.py`）

- 環境変数 `ONESTREAMER_CONTEXT_FRAMES` があるときだけ、設定の `caption.context_frames` をその値にする。なければ公式の 128 のまま
- 値はフレーム数（4 fps）なので、窓 W 秒なら 4 × W: 16 秒は 64、8 秒は 32、4 秒は 16
- 窓の実際の働き（公式の `caption_video.py`）: 記録を書くとき、毎秒「その 1 秒の映像 4 枚＋そのとき自分が書いた出力」を 1 ターンとして会話の履歴に足し、`context_frames ÷ 4` ターンを超えた古いターンを捨てる。窓 W 秒なら、1 回書くときに見えるのは直近 W 秒の映像と、直前 W−1 回分の自分の出力。**答えるときの入力は変えていない**
- 変えた値は manifest に入り指紋も変わるので、窓の違う実行の出力が混ざることはない

### (b) 時間などを測るログ（`Eval/Proactive_Eval/OneStreamer/src/onestreamer/caption_optimized.py`）

モデルへの入力と出力には触らず、時計を読んで記録に書き足すだけ。

| 足した項目 | 単位 | 中身 | 何に使ったか |
|---|---|---|---|
| `step_seconds` | 1 秒ごと | 記録を 1 回書くのにかかった時間 | 1 回書く時間の分布 |
| `input_tokens` | 1 秒ごと | そのとき書くための入力の長さ（トークン） | 窓が短いと入力が短くなることの確認 |
| `context_rounds` | 1 秒ごと | 履歴に残っているターンの数 | 窓どおりに止まっているかの確認（4 秒なら最大 4） |
| `context_video_start`・`_end` | 1 秒ごと | 履歴に残っている映像の範囲 | 同上（4 秒なら幅の最大 4.0 秒） |
| `finalize_seconds` | 質問の時刻ごと | 質問の時刻に出させるまとめにかかった時間 | 記録の処理時間の内訳 |
| `gpu_name`・`peak_gpu_memory_mb` | 動画ごと | GPU の名前と、使ったメモリの最大 | GPU メモリの比較 |

公式のコードがもともと書いていたもの（足していない）: 動画ごとの記録の処理時間（`runtime_seconds`）、毎秒の出力の全文と種類（standby・response・summary）、答えるときの時間・入力トークン・記録のトークン数、正誤（`hit`）。

### 足しても結果が変わらないことの確かめ方

- 試走（1 問、45 秒の動画）: 窓 32 秒で 45/45 秒、既存の出力と一致
- 窓 32 秒の回し直し（`win32-50`、50 本・250 問）: すべての秒で既存の出力と一致し、正誤も 250/250 同じ。記録の処理時間も 1.581 → 1.569 と 1% 以内
- 窓を変えた実行の manifest を比べ、設定（protocol）の違いが `caption.context_frames` だけであることを毎回確かめた

## 5. 出力の置き場所と中身

すべて worktree の下で、git の追跡外。

```text
Eval/outputs/OneStreamer-4B/streamingbench/<run-id>-full/memory/streamingbench/   ← 公式のコードが作る
  manifest.json         … その実行の設定・問題・分け方・コード/重み/注釈/動画の指紋（公式）
  status.json           … running / inferred / failed（公式）
  logs/shard-00k.log    … worker ごとの画面出力（公式）
  shards/predictions-00k.jsonl … 1 問 1 行の答え・正誤・時間など（公式）
  memory/shared_timelines/OneStreamer-4B/stream-<指紋>.json … 動画ごとの記録（毎秒の出力）。AI が足したログもここに入る（公式＋AI）
  predictions.json      … 4 つの shard をまとめたもの（公式）
Eval/judge_outputs/OneStreamer-4B/streamingbench/<run-id>-full/…/metrics.json    ← 公式の採点
Eval/outputs/_launcher_logs/<日時>_OneStreamer-4B_streamingbench_full.log         ← repro/run.sh が残す起動ログ
Eval/outputs/window-analysis/<日時>-<名前>/summary.md・summary.json               ← AI のまとめのスクリプトが作る
```

run-id: 窓 32 秒は 86.28 の実行（`recon2`・`recon3`・`recon4` を合わせたもの）、16 秒は `win16-50` と `win16-rest` を合わせたもの、8 秒は `win8-all`、4 秒は `win4-all`。8 秒と 4 秒は林が自分で起動した。

## 6. まとめの表の数字は、どこから来ているか

表は `repro/window/analyze_window.py`（AI が作成）が、上の出力を読んで作る。数字の出どころは 4 種類ある。

| 表の項目 | 出どころ | 定義と注意 |
|---|---|---|
| 正答率（全体・サブタスク別） | 公式の採点 | 公式の正誤（`hit`）の数 ÷ 問題数。公式の集計関数の「全問のマイクロ平均」と同じ計算で、論文の 86.9 もこの数え方。8 秒は公式の `metrics.json`（0.8688）と一致 |
| 記録の処理時間 ÷ 動画の長さ | 公式のログ | 動画ごとの `runtime_seconds` の合計 ÷ 動画の長さの合計。1 より小さければ、GPU 1 枚で動画が流れる速さに追いつく。A6000 での値 |
| 答える時間、答えるときの記録のトークン | 公式のログ | 1 問あたりの平均 |
| 1 回書く時間、書くときの入力トークン、履歴のターン数・映像の幅、GPU メモリ | AI が足したログ（§4 (b)） | 窓 32 秒（既存）にはこのログがないので「—」。32 秒の値は回し直した 50 本でだけ分かる |
| response・summary の回数、response の平均の長さ | 公式のログを AI が数えた | 毎秒の出力の種類を数えたもの。standby は答えるときの記録に入らない |
| 直前 5 回と同じ文の割合、同じ文の間隔 | AI が決めた指標 | response から時刻とタグを外した文が、直前 5 回の response のどれかと同じなら「繰り返し」。5 回という幅は AI が決めたもので、根拠は弱い |
| 各秒の出力が既存と同じ割合 | AI が決めた指標 | 同じ動画・同じ秒の出力が一字一句同じか。回し直しの確認用 |
| 正誤が変わった問題の数、p 値 | AI がその場で計算 | 対応のある符号検定（正解に変わった問題と不正解に変わった問題の数を比べる）。**まとめのスクリプトには入っておらず、計算を再現できる形で残っていない** |

## 7. 表を作る前に決めたいこと（AI の提案）

1. **符号検定をまとめのスクリプトに入れる**。いまの p 値は、その場で計算した数字で、スクリプトから出し直せない。表に載せるなら、スクリプトに入れて出し直す
2. **論文の値をどう並べるか**。窓 32 秒の行に「論文 86.9 / 再現 86.28（作り直した注釈）」と並べ、窓を変えた結果は再現の 86.28 と比べる（論文の値とは比べない）、という書き方を提案する
3. **「記録なし・直近 16 枚だけ」（11/12、86.1）を窓 0 秒の点として置くか**。置くなら、11/12 の実行の答えさせ方が今と同じかを先に確かめる（まだ確かめていない）
4. **時間はどれを主にするか**。「記録の処理時間 ÷ 動画の長さ」は GPU の枚数によらないので、比べる値として向いている。全体の所要時間（4 枚で何時間）は、枚数と GPU の種類に左右されるので、参考として添える
5. 窓 4 秒（`win4-all`）は 2026-11-26 の時点で推論と公式の採点が終わっている（`metrics.json` で 0.8692）。まとめの表はまだ作っていない

林の判断（2026-11-26）: この 5 点は、§8〜10 の疑問が解決してから話し合う。

## 8. 環境変数で窓を変えられるようにした方法（林の質問、2026-11-26）

環境変数は、コマンドの頭に付けて渡す値で、そのコマンドが起動したプログラムにも引き継がれる。値は次の順に流れる（コードを読んで確かめた）。

```text
ONESTREAMER_CONTEXT_FRAMES=16 repro/run.sh streamingbench full   ← 林が打つコマンド（頭に値を付ける）
 └ repro/run.sh（bash）    … 値を引き継ぐだけ
    └ eval_queue.py（親）  … recipes.protocol() が値を読む  ← AI が足したのはここだけ
         設定 caption.context_frames を 128 → 16 にした設定を作り、manifest.json に書く（指紋も変わる）
       └ worker.py × 4     … 環境変数ではなく manifest.json の設定を読む
          └ local_runner.infer → run_shared_caption_pass → VideoCaptionSession（公式のまま）
               max_rounds = context_frames ÷ fps = 16 ÷ 4 = 4
               毎秒 history = history[-4:] で古いターンを捨てる
```

足したコード（`Eval/run_script/recipes.py` の `protocol`、98〜110 行目あたり）:

```python
config=read(.../configs/streamingbench.json) | dict(recent_frames=16, ...)   # ここまで公式と同じ
frames=os.environ.get('ONESTREAMER_CONTEXT_FRAMES')    # 環境変数を読む。なければ None
if frames:                                             # 付いていたときだけ
    frames=int(frames)
    if frames<=0 or frames%int(config['caption']['fps']):   # 4（fps）の倍数でなければ止める
        raise ValueError(...)
    config['caption']=dict(config['caption'],context_frames=frames)   # この 1 項目だけ置き換える
return config
```

- 公式の設定ファイル（`streamingbench.json`）は書き換えていない。読み込んだあとの値を、プログラムの中で 1 項目だけ置き換える
- 環境変数を付けなければ、公式と同じ 128（32 秒）で動く
- 置き換えた値は manifest に入る。続きから回すとき（`--resume`）に環境変数を付け忘れると、設定が変わったと公式のコードが判断して止まるので、窓の違う実行が混ざらない
- 実際に窓が効いたかは、動画ごとの記録の `caption_context_frames`（16）と、毎秒の `context_rounds` の最大（4）で確かめた

## 9. StreamingBench.tsv の作り直し（林の質問、2026-11-26）

### 中身が分からないのに作れるのか

公式の本物のファイルは見ていないので、**値**は分からない。ただし**形**（どの列があり、各列がどう使われるか）は、ファイルを読む公式のコードから分かる。記入欄が分かっている申込書に、別の公開資料から値を書き写すのに近い。

1. 列の名前: `recipes.records` が列の名前を指定して読む（`task, subtask, video, start, end, question, answer, answer_text`、`index`、`A〜E`、`eval_mode`）。この列がないとエラーで止まるので、本物にもこの列がある（`E` と `eval_mode` はなくても動く）
2. 各列の意味: コードでの使われ方から分かる（下の表）
3. 値: StreamingBench 公式の注釈 `questions_real.json`（`THUNLP-MT/StreamingBench@8929923`）と、StreamingBench 公式の評価コード

分からないこと: `start` を全問 0 にしてよいか、選択肢の文の細部、問題の並び順（`index`）、コードが読まない列があったか（あっても結果には効かない）。

近いと考える根拠: 問題 2,500・動画 499 本が StreamingBench の Real-Time と一致する。公式のコードの問題の名前が `streamingbench-realtime-<番号>` で、Real-Time 部分だけの表だと読める。同じやり方で作り直した OVO-Bench は 72.10（論文 72.1）、StreamingBench は 86.28（論文 86.9）。

### 元の注釈の形

`questions_real.json` は 2,252 件の配列で、1 件が「動画の 1 区間」。問題は合わせて 2,500 問、動画は 499 本。

```json
{"video_path": "./videos/sample_348_real.mp4", "time": "[0:00:00 - 0:00:10]", "video_categories": "preparation_of_meals",
 "questions": [{"task_type": "Clips Summarize",
   "question": "Which of the following options best summarizes the actions of the individual taken just now?",
   "time_stamp": "00:00:31", "answer": "C",
   "options": ["A. The individual organized serving trays ...", "B. ...", "C. The individual replenished bread inventory ...", "D. ..."],
   "required_ability": "episodic memory"}]}
```

### 作った StreamingBench.tsv の列（2,500 行 × 15 列）

| 列 | 公式のコードでの使われ方 | 作り直した値 | 正答率への効き |
|---|---|---|---|
| `index` | 問題の番号。`streamingbench-realtime-0000` のような名前になる | 0〜2,499（`questions_real.json` の順） | なし。公式の番号と同じとは限らない |
| `task` | 集計の大分類 | 全問 `Real-Time Visual Understanding` | なし。StreamingBench の全体の値は全問の平均で、この列を使わない |
| `subtask` | サブタスク別の集計 | `task_type`（10 種） | 全体の値にはなし |
| `video` | 読む動画 | `videos/sample_N_real.mp4` | 大 |
| `start` | 記録を書き始める時刻。`video` と `start` が同じ問題は、1 本の記録を共有する | 全問 0（StreamingBench 公式の評価コードと同じ） | 大。**ここが一番不確か** |
| `end` | 質問の時刻。ここまでの記録と直近 16 枚で答える | `time_stamp` を秒に（5 問は動画の読める終わりで止めた） | 大 |
| `question` | 質問文 | そのまま | 大 |
| `A〜E` | 選択肢。コードが `A. ` を付けてモデルに見せる | `options` の頭の `A. ` を外したもの（付けたままだと `A. A. …` になる）。E は空 | 大 |
| `answer` | 正解の文字 | そのまま | 大（採点） |
| `answer_text` | 正解の文 | 正解の選択肢の文 | 答えさせる入力の文（`build_question_text`）には入らない |
| `eval_mode` | 答えさせ方と採点の方式 | `mcq_letter`（選択肢の文字で答えさせる） | 大 |

使っていない元の項目: `time`（`[0:00:00 - 0:00:10]` など。StreamingBench 公式の評価コードも使わず、区間は [0, `time_stamp`]）、`video_categories`、`required_ability`。

作ったファイル: `/mnt/HDD18TB/hayashi/data/_onestreamer_reconstructed/StreamingBench/StreamingBench.tsv`。作るスクリプト: ブランチ `repro/reconstructed` の `repro/reconstruct/build_annotations.py` の `streamingbench()`。

## 10. ログを書く部分（林の質問、2026-11-26）

場所: `Eval/Proactive_Eval/OneStreamer/src/onestreamer/caption_optimized.py` の `run_shared_caption_pass`（StreamingBench で 1 本の動画の記録を作る関数）。OVO-Bench 用の `run_caption_pass` には足していない。

この関数は公式では次の形で、AI は ①〜④ を足した。

```text
run_shared_caption_pass(動画 1 本)
  ① GPU メモリの最大値の記録を 0 に戻す                   torch.cuda.reset_peak_memory_stats()
  for 毎秒:
      ② 時計を見る → raw = session.step(その 1 秒の映像) → 時計を見る → step_seconds
         公式の session が持っている値を読んで書き足す:
           input_tokens  = session.last_input_tokens   （公式のコードが毎回計算していたが、保存していなかった）
           context_rounds = len(session.history)
           context_video_start / end = 履歴の最初のターンの start / 最後のターンの end
      outputs.append(その秒の記録)                          ← 公式
      if 質問の時刻なら:
          ③ 時計を見る → まとめ（finalize）→ 時計を見る → finalize_seconds[時刻]
  return {…公式の項目…, runtime_seconds（公式）,
          ④ finalize_seconds, gpu_name, peak_gpu_memory_mb}
```

- 新しいファイルは作っていない。返した辞書を公式のコード（`cache.py`）がそのまま JSON にして、`memory/shared_timelines/OneStreamer-4B/stream-<指紋>.json` に保存する。足した項目もそこに入る
- 結果が変わらない理由: 足したのは、時計を読む・すでにある値を読む・GPU メモリの最大値の目盛りを戻すことだけで、モデルへの入力に触らない。窓 32 秒の回し直しで、50 本のすべての秒の出力が前と同じだった
- `step_seconds` は `session.step` の中（映像を入力の形にする処理と、文章の生成）の時間で、動画を読み出す時間は入らない。読み出しも含めた全体は公式の `runtime_seconds`

実例（窓 4 秒、`sample_96`、10〜11 秒の 1 回）:

```json
{"round": 10, "start": 10.0, "end": 11.0, "kind": "standby", "output": "</Silence>",
 "step_seconds": 0.286, "input_tokens": 1083,
 "context_rounds": 4, "context_video_start": 7.0, "context_video_end": 11.0}
```

上の 4 行目が AI が足した項目。履歴が 4 ターン、映像が 7〜11 秒の 4 秒分になっていて、窓 4 秒が効いていることが分かる。

## 11. 足した 7 行が何をしているか（林の質問、2026-11-26）

`Eval/run_script/recipes.py` の `protocol()`。公式では 101 行目が `return read(...) | dict(...)` の 1 行で、AI はこれを `config=` に受けてから 104〜109 行目を足し、`return config` にした（ほかに 1 行目の `import os`）。

```python
101  config=read(ROOT/'Proactive_Eval/OneStreamer/configs'/f'{bench}.json') | dict(recent_frames=16, ...)
104  frames=os.environ.get('ONESTREAMER_CONTEXT_FRAMES')
105  if frames:
106      frames=int(frames)
107      if frames<=0 or frames%int(config['caption']['fps']):
108          raise ValueError(...)
109      config['caption']=dict(config['caption'],context_frames=frames)
110  return config
```

| 行 | していること |
|---|---|
| 101 | （公式と同じ）設定ファイル `streamingbench.json` を読み、辞書にする。`\|` は辞書の足し合わせで、答えるときの直近 16 枚などの項目を足す |
| 104 | 環境変数 `ONESTREAMER_CONTEXT_FRAMES` を文字列で読む。付けていなければ `None` |
| 105 | 付けていなければ 106〜109 を飛ばす。設定は公式のまま（128） |
| 106 | 文字列 `"16"` を数の 16 にする |
| 107〜108 | 0 以下や、fps（4）で割り切れない値なら止める。公式の `VideoCaptionSession` は「秒の整数倍」を前提にしているため |
| 109 | **ここが実際に窓を変える行**。設定の `caption` の中の `context_frames` だけを置き換えた新しい辞書を作り、元と入れ替える。ほかの項目（fps、指示文、出力の上限など）はそのまま |
| 110 | 設定を返す |

なぜこの 1 か所だけでよいか: 公式のコードでは、窓の長さを含む設定は、親（`eval_queue.py`）の 223 行目で `protocol(job)` を 1 回呼んで作り、`manifest.json` に書く。worker はこの manifest を読むだけで、`protocol()` を呼ばず、環境変数も見ない。設定は次の順に渡る。

```text
eval_queue.py 223 行目   job['protocol'] = protocol(job)    → manifest.json（窓 4 秒の実行で caption.context_frames = 16 と確認）
local_runner.py 13〜16 行目  p = job['protocol'];  ExperimentConfig(caption = p['caption'])
caption_optimized.py 76 行目  VideoCaptionSession(engine, sample, caption_config)
caption_video.py 42〜45 行目  max_frames = 16;  max_rounds = 16 // 4 = 4
caption_video.py 126 行目    history = history[-4:]          ← 窓がここで効く（公式のまま）
```

つまり、設定ができる最初の場所で値を差し替えれば、あとは公式のコードがその値を運んで使う。

## 12. StreamingBench.tsv の実際の中身と、変換の正しさ（林の質問、2026-11-26）

### 実際の中身

公式の本物の `StreamingBench.tsv` は手に入っておらず、中身は誰も見ていない。見られるのは作り直したファイル（`/mnt/HDD18TB/hayashi/data/_onestreamer_reconstructed/StreamingBench/StreamingBench.tsv`）で、タブ区切りの 1 行 1 問、2,501 行（見出し 1 行＋2,500 問）。ファイルの先頭はそのまま:

```text
index	task	subtask	video	start	end	question	answer	answer_text	A	B	C	D	E	eval_mode
0	Real-Time Visual Understanding	Clips Summarize	videos/sample_348_real.mp4	0.0	31.0	Which of the following options best summarizes the actions of the individual taken just now?	C	The individual replenished bread inventory by placing new buns onto the shelves.	The individual organized serving trays …	The individual retrieved produce …	The individual replenished bread inventory …	The individual checked inventory levels …		mcq_letter
```

3 行を表にしたもの:

| 列 | 0 行目 | 50 行目（Counting） | 310 行目（区間を直した問題） |
|---|---|---|---|
| `index` | 0 | 50 | 310 |
| `task` | Real-Time Visual Understanding | 同じ | 同じ |
| `subtask` | Clips Summarize | Counting | Clips Summarize |
| `video` | videos/sample_348_real.mp4 | videos/sample_91_real.mp4 | videos/sample_132_real.mp4 |
| `start` | 0.0 | 0.0 | 0.0 |
| `end` | 31.0 | 16.0 | 969.0（元は `00:12450`。動画の終わりで止めた） |
| `question` | Which of the following options best summarizes the actions of the individual taken just now? | How many times in total have movie clips been inserted during this person's explanation so far? | Which of the following best summarizes the painting process just shown in the video? |
| `answer` | C | D | C |
| `answer_text` | The individual replenished bread inventory by placing new buns onto the shelves. | 0. | The video captures the detailed process of painting background of a portrait … |
| `A` | The individual organized serving trays and sanitized the preparation area. | 2. | The artist is organizing painting tools in a vibrant studio. |
| `B` | The individual retrieved produce from the refrigerator and began chopping vegetables. | 3. | The painter is applying broad strokes to a landscape painting. |
| `C` | The individual replenished bread inventory by placing new buns onto the shelves. | 4. | （正解の文） |
| `D` | The individual checked inventory levels and noted items lacking in stock. | 0. | The artist is blending colors on the palette … |
| `E` | （空） | （空） | （空） |
| `eval_mode` | mcq_letter | mcq_letter | mcq_letter |

モデルに見せる質問の形（公式の `build_question_text`）: `Question:\n<question>\nOptions:\nA. <A>\nB. <B>\nC. <C>\nD. <D>\n<決まった指示文>\nBest option:(`。`answer_text` は見せない。

### 変換の正しさ: 確かめられたことと、確かめられないこと

正しさは 3 段に分かれる。

| 段 | 問い | 状態 |
|---|---|---|
| 1. 写し間違い | 作った TSV は元の注釈 `questions_real.json` を正しく写しているか | **確かめた**（2026-11-26、全 2,500 行） |
| 2. 元の注釈 | 公式の TSV も同じ注釈から作られたか | 間接的な根拠だけ |
| 3. 読み方 | `start` を 0 にするなど、元の注釈を公式と同じ読み方で TSV にしたか | **確かめられない** |

**1. 写し間違い（確かめた）**: 元の注釈と TSV を 1 行ずつ機械で突き合わせた（スクリプトは作業用の一時ファイルで、リポジトリには入れていない）。動画・質問・サブタスク・正解の文字・4 つの選択肢・正解の文は 2,500 行すべて一致、`start` はすべて 0。違うのは、わざと変えた `end` の 5 問だけ:

| 行 | 動画 | 元の `time_stamp` | TSV の `end` | 理由 |
|---|---|---|---|---|
| 310 | sample_132 | `00:12450`（12,450 秒） | 969 | 注釈の書き間違い。動画の終わりで止めた |
| 1020 | sample_197 | 00:11:49（709 秒） | 708 | 動画より 1 秒長い |
| 1277 | sample_103 | 00:04:00（240 秒） | 239 | 動画より 1 秒長い |
| 1075・1076 | sample_332 | 0:05:29・0:08:20 | 246 | 動画が 246 秒より後で壊れている |

ほか: 選択肢は全問 4 つで、元の `A. ` などの頭の文字はすべて位置どおりだった（外しても順番は崩れない）。正解の文字は A〜D が 625 問ずつ。

**2. 元の注釈（間接的な根拠）**:

- 問題 2,500・動画 499 本・10 サブタスクが、StreamingBench の Real-Time 部分と一致する
- 論文の付録の表 9 にあるサブタスク別の値と、作り直した注釈での値（窓 32 秒、86.28 の実行）を並べると、10 のうち 9 つは差が ±1.3 以内:

| サブタスク（問題数） | 論文 | 再現 | 差 |
|---|---|---|---|
| Object（367） | 90.7 | 91.0 | +0.3 |
| Attribute（306） | 93.1 | 91.8 | −1.3 |
| Action（353） | 85.3 | 85.3 | 0.0 |
| Text-Rich（321） | 94.1 | 94.4 | +0.3 |
| Spatial（246） | 80.1 | 79.7 | −0.4 |
| Clips Summarize（317） | 95.9 | 96.2 | +0.3 |
| Event（161） | 84.4 | 83.9 | −0.5 |
| **Counting（193）** | **61.7** | **54.9** | **−6.8** |
| Causal（128） | 80.5 | 79.7 | −0.8 |
| Prospective（108） | 87.0 | 87.0 | 0.0 |
| 全体（2,500） | 86.9 | 86.3 | −0.6 |

（論文のサブタスクの名前は Object Perception などで、対応づけは AI が行った。`repro/analysis/compare_paper_subtasks.py`）

- 全体の差 −0.6 は約 15 問分で、Counting の −6.8 は約 13 問分。全体の差のほとんどが Counting から来ている

**3. 読み方（確かめられない）**: 一番の候補は `start`。公式のコードは `video` と `start` の組ごとに記録を共有するので、公式の TSV が `start` を 0 以外（例: 元の注釈の `time` の区間の始まり）にしていたら、記録の長さが変わる。Counting は動画の始めから数える問題が多く、記録の長さに最も左右されるので、Counting だけ差が大きいことと合う。ただし、193 問での 6.8 ポイント（約 13 問）は偶然でも起こりうる大きさで、原因は分からない（AI の読み）。

まとめ: **写し間違いがないことは確保できている。公式の TSV と同じであることは確保できていない**。確保するには、著者に本物の TSV を頼むしかない（GitHub の Issue など。外部への投稿なので林の判断）。窓の実験は、すべての窓で同じ作り直した TSV を使っているので、窓どうしの比較にはこの不確かさは効かない。効くのは論文の値との比較だけ。

## 13. 保存される JSON の中身（林の質問、2026-11-26）

3 種類あり、すべて公式のコードが書く。「AI」の印がある項目だけ AI が足した。値は窓 4 秒の実行（`win4-all`）の実物。

### 1 ターン（1 秒）: 動画ごとの記録の `outputs` の 1 要素

場所: `memory/shared_timelines/OneStreamer-4B/stream-<指紋>.json` の `outputs`（動画の秒数ぶん並ぶ。802 秒の動画なら 802 個）

| 項目 | 例 | 意味 |
|---|---|---|
| `round` | 10 | 何回目か（0 から） |
| `start`・`end` | 10.0・11.0 | この回に見せた 1 秒の範囲 |
| `kind` | standby | 出力の種類。standby（`</Silence>`、何も書かない）・response（観察を書いた）・summary（まとめ） |
| `memory_start`・`memory_end` | 10.0・11.0 | この出力が記録として指す時間の範囲 |
| `output` | `</Silence>` | モデルの出力そのもの。response なら `</Observe> [1s] The person places a metal tray …` |
| `step_seconds`（AI） | 0.286 | この 1 回にかかった時間（秒） |
| `input_tokens`（AI） | 1083 | この 1 回の入力の長さ |
| `context_rounds`（AI） | 4 | 履歴に残っているターンの数（窓 4 秒なら最大 4） |
| `context_video_start`・`_end`（AI） | 7.0・11.0 | 履歴に残っている映像の範囲 |

### 1 問: `shards/predictions-00k.jsonl` の 1 行

AI が足した項目はない（すべて公式）。

| 項目 | 例 | 意味 |
|---|---|---|
| `index`・`sample_id` | 0・streamingbench-realtime-0000 | 問題の番号と名前 |
| `task`・`subtask` | Real-Time Visual Understanding・Clips Summarize | TSV の列 |
| `video`・`media` | videos/sample_348_real.mp4・（絶対パス） | 動画 |
| `start`・`end`・`cost` | 0.0・31.0・31.0 | 区間と、その長さ（shard を分けるときの重さ） |
| `question`・`options`・`answer`・`answer_text`・`eval_mode` | … | TSV の列（`options` は A〜D をまとめた辞書） |
| `prediction`・`parsed_output` | C・C | モデルの答えと、そこから読み取った選択肢 |
| `hit` | 1 | 正解なら 1。正答率はこれの平均 |
| `variant` | r16_fps1_source_hierarchical | 答えさせ方（直近 16 枚・1 fps・元の解像度・記録あり） |
| `memory_text` | `<LONG_TERM_VIDEO_MEMORY> … <EVENT_CAPTIONS> [1s-2s] [1s] The person places …` | 答えるときに渡した記録の全文 |
| `memory_meta` | tokens 309・events 8・truncated false | 記録の長さ、出来事の数、12,000 トークンを超えて削ったか |
| `caption_cache` | …/stream-9ecefe113d210e5e.json | この問題が使った動画の記録のファイル |
| `caption_counts` | rounds 31・captions 8・summaries 0 | 質問の時刻までの回数・記録の数・まとめの数 |
| `recent_timestamps`・`recent_image_sizes` | 16.0, 17.0, … 31.0・1920×1080 | 答えるときに渡した直近 16 枚の時刻と大きさ |
| `input_image_sizes`・`image_grid_thw` | 1920×1088・[1, 68, 120] | モデルの中での画像の大きさ |
| `runtime_seconds` | 10.27 | 答える処理にかかった時間（記録づくりは含まない） |
| `input_tokens`・`visual_tokens`・`text_tokens` | 33,398・32,640・758 | 答えるときの入力の長さ（画像と文字の内訳） |
| `model_alias` | OneStreamer-4B | モデル |
| `status`・`fingerprint` | ok・0204…4449 | worker が付ける。manifest の指紋と同じでないと、まとめるときに弾かれる |

### 1 動画: `memory/shared_timelines/OneStreamer-4B/stream-<指紋>.json`

その動画の質問すべてで共有する記録。

| 項目 | 例 | 意味 |
|---|---|---|
| `sample_id` | stream-9ecefe113d210e5e | 記録の名前（動画と始まりの時刻から作る） |
| `video` | …/sample_348_real.mp4 | 動画 |
| `stream_start`・`stream_end` | 0.0・802.0 | 記録を書いた範囲（最後の質問の時刻まで） |
| `boundaries` | [31, 206, 403, 607, 802] | この動画の質問の時刻 |
| `caption_fps`・`caption_context_frames` | 4.0・16 | 1 秒の枚数と窓（16 枚 = 4 秒） |
| `caption_control_protocol` ほか | silence_observe_summary_v50_training_user | 指示文の版 |
| `runtime_seconds` | 627.7 | この動画の記録づくりにかかった時間。表の「記録の処理時間 ÷ 動画の長さ」はこれを使う |
| `finalize_seconds`（AI） | {"31": 0.0002, …} | 質問の時刻ごとの、まとめにかかった時間 |
| `gpu_name`（AI） | NVIDIA RTX A6000 | GPU |
| `peak_gpu_memory_mb`（AI） | 8768.8 | この動画で使った GPU メモリの最大 |
| `outputs` | 802 個 | 1 秒ごとの出力（上の「1 ターン」） |
| `causal_events` | 234 個 | response と summary だけを抜き出したもの（記録の本体）。例: `{"kind": "response", "start": 1.0, "end": 2.0, "text": "[1s] The person places a metal tray …"}` |
| `boundary_results` | 質問の時刻ごとの辞書 | その時刻で答えに使える記録（`events`）、数（`counts`）、その時刻に書かせたまとめ（`boundary_outputs`。何も書かなければ空） |
| `fingerprint`・`model_alias`・`model_path` | … | 設定の指紋とモデル。窓が違うと指紋が変わり、別のファイルになる |
