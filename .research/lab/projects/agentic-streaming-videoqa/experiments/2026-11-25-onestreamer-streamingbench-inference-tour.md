---
date: 2026-11-25
project: agentic-streaming-videoqa
type: code-reading
status: part-1
tags: [onestreamer, streamingbench, code-tour]
---

# OneStreamer StreamingBench 推論ツアー（前半: 起動から、記録を 1 行書くところまで）

OneStreamer の本家（MCG-NJU/OneStreamer）のコードで、StreamingBench の推論がどう流れるかを、VS Code で Ctrl+クリックしながらたどるための道案内。前半は `execute()` から、モデルが記録を 1 行書く `step()` まで。後半（`step()` の中身、答える、採点）は別に書く。

## Stop 0｜読み方と、ツアーの主人公

### 読み方

- コードは `/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window` を VS Code で開いて見る。本家のコードは `Eval/` の中
- このファイルのコードは、本物から**写したもの**に説明を書き込んだもの。本物には書き込まない（`Eval/` の `.py` を 1 文字でも変えると、実験の指紋 `code_fingerprint` が変わり、続きから回せなくなる）
- `# L62` は VS Code の行番号。`Ctrl+G` で飛べる
- 本家のコードは `;` で 1 行に何文も詰めているので、文ごとに改行して写している。中身は変えていない
- 推論の道筋に関係ない行は `# … L263〜275 省略: 〜` と 1 行で残している。気になったら VS Code で見る
- `exp/record-window` で AI が足した行（時間の計測、窓の上書き）は省き、そうと書いている。このツアーは本家の動きを読むためのもの

VS Code の操作:

| やりたいこと | 操作 |
|---|---|
| ファイルを開く | `Ctrl+P` でファイル名 |
| 行へ飛ぶ | `Ctrl+G` で行番号 |
| 関数の定義へ飛ぶ | 関数名を `Ctrl+クリック` |
| 元の場所へ戻る | `Ctrl+Alt+-` |

### 全体図

```text
repro/run.sh                           [AI]   GPU・run-id・問題の一覧を渡して本家を呼ぶ
 └ eval_queue.py  main()               [本家]
    └ execute()                        Stop 1  ジョブの一覧を作り、二重起動を防ぐ鍵をかける
       └ execute_jobs()                Stop 2  ★設定（protocol）・割り振り（shards）を作って manifest に書く
          └ run_workers()              Stop 3  GPU の数だけ作業員を起動して見張る
             ═══ ここから別プログラム（Ctrl+クリックで飛べない） ═══
             └ worker.py  main()       Stop 4  manifest を読み、担当分を infer() に渡す
                └ local_runner.py  infer()                    Stop 5  モデルを載せ、1 問ずつ回す
                   └ cache.py  load_or_create_shared_caption() Stop 6  記録があれば読む、なければ書く
                      └ caption_optimized.py  run_shared_caption_pass()   Stop 7  動画を 1 秒ずつ進める
                         └ caption_video.py  step()           Stop 8  ★窓を切って、モデルに 1 行書かせる
```

### ツアーの主人公

本家の設定（窓 32 秒、`context_frames = 128`）で回した実行 `win32-50-full`（StreamingBench の動画 50 本・250 問、2026-11-23）のうち、GPU 0 が担当した動画 `sample_153` を追う。

| | |
|---|---|
| 動画 | `videos/sample_153_real.mp4`（140 秒。白いシャツの男性が、黒いスーツの男性に着付けを手伝ってもらう） |
| 質問 | 5 問。質問の時刻は 5・64・70・135・140 秒目（ID 1036〜1040）。5 問とも正解 |
| 1 問目（1036） | 5 秒目「What is the distinctive feature of the man's appearance?」A: 頬の傷、B: 口ひげ、C: 片眼鏡、D: 蝶ネクタイ。正解 B、答え B |
| 出力の場所 | `Eval/outputs/OneStreamer-4B/streamingbench/win32-50-full/memory/streamingbench/` |

この実行のコマンド（`repro/run.sh` が実際に呼んだもの）:

```bash
python run_script/eval_queue.py --model OneStreamer-4B --bench streamingbench --mode infer \
  --gpus 0,1,2,3 --run-id win32-50-full --sample-ids <250 問の ID を「,」でつないだもの> --resume
```

`--resume` は、この実行を途中で一度止めて、続きから回したため（`run.sh` が自動で付けた）。

---

## Stop 1｜ジョブの一覧を作る — `eval_queue.py` の `execute()`

`Eval/run_script/eval_queue.py` を開き、266 行目の `main()` の `execute(*arguments())` の `execute` を Ctrl+クリック。

```python
def main():                                                                   # L262
    """コマンドの引数を読んで（arguments()）、execute() に渡すだけ。"""
    # … L263〜265 省略: 止める合図（SIGTERM）が来たら、きれいに終われるようにする
    execute(*arguments())                                                     # L266
    # arguments() の戻り値（L20〜53）:
    #   args    = コマンドの引数一式（args.run_id = "win32-50-full", args.mode = "infer", args.resume = True など）
    #   benches = ["streamingbench"]
    #   gpus    = ["0", "1", "2", "3"]


def execute(args, benches, gpus):                                             # L189
    """
    【役割】
    ベンチマークの「名前」から、やる仕事（ジョブ）の一覧を作り、
    同じ実験を 2 つ同時に回さないよう鍵をかけてから、execute_jobs() に渡す。
    この関数ではまだデータセットを読まない（読むのは Stop 2）。

    【引数】
    args    : コマンドの引数一式
    benches : ["streamingbench"]
    gpus    : ["0", "1", "2", "3"]

    【戻り値】なし
    """
    output_root, judge_root = output_roots(args)                              # L190
    # 出力の置き場所 2 つ（run_script/configs/paths.json の "outputs" と "judge_outputs"）:
    #   output_root = ".../Eval/outputs"         ← 推論の結果（答え・記録）
    #   judge_root  = ".../Eval/judge_outputs"   ← 採点の結果（正答率）

    all_jobs = []                                                             # L191
    models = [args.model]                     # ["OneStreamer-4B"]
    for model in models:                                                      # L192
        all_jobs.extend(jobs(benches, model, args.setting, args.asr, None))
    # ★jobs()（recipes.py L9）がベンチマークの名前からジョブを作る。StreamingBench はジョブ 1 つだけ:
    #   all_jobs = [{"bench": "streamingbench", "model": "OneStreamer-4B",
    #                "model_path": "/mnt/HDD18TB/hayashi/2026_10_public_text_memory_baselines/models/OneStreamer-4B",
    #                "profile": "memory", "task": "streamingbench"}]
    #   profile = "memory" は「記録を使って答える」設定（OVO-Bench には記録なしの "recent16" もある）

    # … L193 省略: validate_resources() で、データとモデルの置き場所が本当にあるかを確かめる
    # … L194〜195 省略: 1 GPU に複数の作業員を置く設定のときのチェック

    groups = {job_directory(root, job, args.run_id).parents[1] for root in (output_root, judge_root) for job in all_jobs}   # L196
    # 鍵をかけるフォルダ: .../outputs/OneStreamer-4B/streamingbench/win32-50-full
    #                     .../judge_outputs/OneStreamer-4B/streamingbench/win32-50-full
    with ExitStack() as stack:                                                # L197
        for group in sorted(groups):
            # … L199〜201: 各フォルダに .queue.lock を作って鍵をかける。
            #   同じ run-id でもう 1 つ回そうとすると、ここで止まる
            ...
        if args.mode == 'judge':                                              # L202
            execute_judge_jobs(...)        # 推論せず、保存済みの答えを採点し直すだけのとき
        else:
            execute_jobs(args, all_jobs, gpus, output_root, judge_root)       # L203 ★今回はこちら
```

**実物: 鍵のファイル**（`Eval/outputs/OneStreamer-4B/streamingbench/win32-50-full/` の中）

```text
.queue.lock      ← 中身は空。存在して鍵がかかっていることに意味がある
memory/          ← job_directory() の続き（profile/task）
summary.json     ← Stop 2 の refresh_summary() が書く進み具合の一覧
```

> **つまずきポイント**: 「ジョブ」は「問題」ではない。ジョブは「どのモデルで、どのベンチマークの、どの設定を回すか」の単位で、StreamingBench は 1 ジョブ・250 問（全問なら 2,500 問）。

👉 **L203 の `execute_jobs` を Ctrl+クリック**

---

## Stop 2｜設定と割り振りを作って manifest に書く — `eval_queue.py` の `execute_jobs()`

```python
def execute_jobs(args, all_jobs, gpus, output_root, judge_root):              # L205
    """
    【役割】
    ジョブごとに、①データセット（問題）を読み、②設定（protocol）と GPU への割り振り（shards）を作り、
    ③全部を manifest.json に書き、④作業員に推論させ、⑤結果をまとめて採点する。
    推論の「運営」の中心。どのベンチマークでも同じ手順で回す。

    【引数】
    all_jobs    : Stop 1 のジョブ 1 つ
    gpus        : ["0", "1", "2", "3"]
    output_root : ".../Eval/outputs"、judge_root: ".../Eval/judge_outputs"

    【戻り値】なし（結果はファイルに書く）
    """
    code_hash = code_fingerprint()                                            # L206
    # Eval/ の中の .py・.sh・.txt・configs/ を全部ハッシュした値（コードの指紋）。
    # コードが 1 文字でも違えば変わる
    # … L206〜208 の残り: 注釈ファイルの指紋、モデルの重みの指紋も作る

    for job in all_jobs:                                                      # L209
        directory = job_directory(output_root, job, args.run_id)              # L210
        # → ".../Eval/outputs/OneStreamer-4B/streamingbench/win32-50-full/memory/streamingbench"
        #     （= root / model / bench / run_id / profile / task）
        judge_directory = job_directory(judge_root, job, args.run_id)         # L211
        # → ".../Eval/judge_outputs/OneStreamer-4B/streamingbench/win32-50-full/memory/streamingbench"
        # … L212〜213 省略: データセット用の一時フォルダ（dataset_cache）を用意する

        # ───── ① 問題を読む ─────
        source_rows = records(job)                                            # L214
        rows = source_rows
        # ★records()（recipes.py L49）が注釈ファイル StreamingBench.tsv を読み、1 問 1 dict にする。
        #   source_rows は全 2,500 問。1 問の実物は下の「実物」
        if args.sample_ids:                                                   # L215
            selected = set(args.sample_ids.split(','))                        # L216
            rows = [r for r in rows if r['sample_id'] in selected]
            # → 250 問に絞る（run.sh の SAMPLE_IDS_FILE から）
            # … L217 省略: 一覧に存在しない ID があれば止める
        # … L218〜222 省略: --selection・--limit（試走の 1 問）での絞り込み、重複のチェック

        count = len(gpus) * args.processes_per_gpu                            # L221
        # → 4 × 1 = 4（作業員の数）

        # ───── ② 設定と割り振りを作る ─────
        job.update(                                                           # L223
            protocol=protocol(job),
            # ★推論の設定（recipes.py L98）。configs/streamingbench.json ＋ 直近の画像の設定。実物は下
            samples=rows,                       # 250 問の注釈そのもの
            source_samples=len(source_rows),    # 2500（絞る前の問題数）
            directory=str(directory),
            shards=partitions(rows, count, job['bench'] == 'streamingbench'), # L224
            # ★各 GPU の担当問題（recipes.py L132）。[[65 問], [65 問], [60 問], [60 問]]
            #   3 つ目の引数 True = 同じ動画の質問は同じ GPU にまとめる（記録を共有するため）。
            #   長い動画から順に、担当の合計時間がいちばん少ない GPU に渡す
            code_fingerprint=code_hash,         # 以下 4 つは指紋                    # L224〜225
            model_fingerprint=...,              # モデルの重み
            annotation_fingerprint=...,         # 注釈（2,500 問）
            media_fingerprint=...,              # 動画ファイルの大きさと更新日時
        )
        # … L226〜228 省略: OmniMMI 用
        job['fingerprint'] = digest(job)                                      # L229
        # ★上の全部をまとめた「実験の指紋」。設定・問題・割り振り・コード・モデル・動画のどれかが違えば変わる

        # ───── ③ manifest に書く ─────
        manifest = directory / 'manifest.json'                                # L230
        if manifest.exists():                                                 # L231
            # すでにある（= 続きから回すとき）なら、指紋が同じかを確かめる
            if read(manifest)['fingerprint'] != job['fingerprint']:           # L232
                raise RuntimeError('Run configuration changed: ...; use a new run ID')
                # ★設定やコードを変えて同じ run-id で回そうとすると、ここで止まる
            # … L233 省略: --resume がなければ止める（run.sh が自動で付ける理由）
        else:
            atomic(manifest, job)       # まだなければ書く。job の中身がそのまま manifest になる     # L234

        print(f"... {len(rows)}/{len(source_rows)} samples")                  # L238
        # → tmux の画面の "OneStreamer-4B / streamingbench / memory / streamingbench: 250/2500 samples"
        # … L235〜237, L239〜243 省略: 進み具合の報告（report）を用意する、--dry-run のときはここで終わる

        # ───── ④ 推論させる ─────
        try:                                                                  # L244
            atomic(directory / 'status.json', dict(report, status='running', ...))   # L245
            refresh_summary(group)       # 実験フォルダ直下の summary.json を更新          # L246
            run_workers(job, gpus, args.phase)                                # L247
            # ★作業員 4 人を起動し、全員が終わるまで待つ（Stop 3）。ここが推論の本体で、何時間もかかる

            # ───── ⑤ まとめて採点する ─────
            rows = merged(job, args.phase)                                    # L248
            # 4 人分の shards/predictions-00N.jsonl を確かめて 1 つにまとめ、predictions.json に書く
            report['status'] = 'inferred'                                     # L249
            atomic(directory / 'status.json', report)                         # L250
            # … L251〜253: summary.json を更新。StreamingBench は AI の判定（judge）が要らないので採点へ進む
            score_job(job, rows, judge_config, judge_report, code_hash)       # L254
            # ★全問の hit の平均（正答率）を judge_outputs/…/metrics.json に書く（後半のツアーで読む）
        except BaseException as error:                                        # L255
            # … L256〜258: status.json に "failed" とエラーの内容を書いて止まる
            raise
```

**実物: `records()` が作った 1 問**（manifest の `samples` の中の 1036 番）

```json
{
  "task": "Real-Time Visual Understanding",
  "subtask": "Attribute Recognition",
  "video": "videos/sample_153_real.mp4",
  "start": 0.0,
  "end": 5.0,
  "question": "What is the distinctive feature of the man's appearance?",
  "answer": "B",
  "answer_text": "A handlebar mustache.",
  "index": 1036,
  "sample_id": "streamingbench-realtime-1036",
  "options": {"A": "A scar on his cheek.", "B": "A handlebar mustache.", "C": "A monocle.", "D": "A bow tie."},
  "eval_mode": "mcq_letter",
  "cost": 5.0,
  "media": "/mnt/HDD18TB/hayashi/data/_onestreamer_reconstructed/StreamingBench/videos/sample_153_real.mp4"
}
```

- `start`〜`end` が「動画のどこからどこまでを見せてから質問するか」。StreamingBench は全問 `start = 0`、`end` が質問の時刻
- `cost` は `end − start`。`partitions()` が GPU の負担をそろえるときに使う

**実物: `protocol(job)` の戻り値**（manifest の `protocol`。本家の設定のまま）

```jsonc
{
  "caption": {                       // 記録を書くときの設定（configs/streamingbench.json の "caption"）
    "control_protocol": "silence_observe_summary_v50_training_user",   // 指示文と出力タグの決まり（prompts.py）
    "fps": 4,                        // 1 秒に 4 枚読む
    "context_frames": 128,           // ★窓。128 ÷ 4 = 32 秒（32 ターン）
    "max_new_tokens": 128,           // 1 回に書く長さの上限
    "flush_summary": true,           // 質問の時刻でまとめを書かせる（Stop 7 の寄り道）
    "input_mode": "video_per_second",// 1 秒分を 1 ターンとして渡す
    "max_pixels": 100352, ...        // 画像の大きさの上限など
  },
  "answer": {                        // 答えるときの設定
    "memory_max_tokens": 12000,      // 記録は 12,000 トークンまで
    "max_new_tokens": 16             // 答えは 16 トークンまで
  },
  "recent_frames": 16, "recent_fps": 1.0,   // 答えるときに直前 16 秒を 1 秒 1 枚で見せる（recipes.py で足している）
  "recent_resize_policy": "source_pixels"
}
```

**実物: manifest の中身の一覧**（`manifest.json` のキー）

| キー | 中身 |
|---|---|
| `bench`・`model`・`model_path`・`profile`・`task` | Stop 1 のジョブ |
| `protocol` | 上の設定 |
| `samples` | 250 問の注釈（上の 1 問 × 250） |
| `source_samples` | 2500 |
| `directory` | 出力フォルダ |
| `shards` | `[[65 問], [65 問], [60 問], [60 問]]`。GPU 0 の先頭は `["streamingbench-realtime-1985", "streamingbench-realtime-1986", …]` |
| `code_fingerprint`・`model_fingerprint`・`annotation_fingerprint`・`media_fingerprint` | 指紋 4 つ |
| `fingerprint` | 全部をまとめた指紋 `067de637…` |

> **つまずきポイント**: 窓の実験で `ONESTREAMER_CONTEXT_FRAMES=32` を付けたときは、L223 の `protocol(job)` の中（`recipes.py` L102〜109、AI が足した部分）で `context_frames` が 128 から 32 に差し替わる。だから設定が変われば `fingerprint` も変わり、32 秒の実行と混ざらない。

👉 **L247 の `run_workers` を Ctrl+クリック**

---

## Stop 3｜作業員（worker.py）を起動する — `eval_queue.py` の `run_workers()`

```python
def run_workers(job, gpus, phase):                                            # L55
    """
    【役割】
    GPU の数だけ作業員（worker.py）を「別のプログラム」として起動し、全員が終わるまで見張る。
    ターミナルで `python worker.py manifest.json 0 --phase all` と打つのと同じことを、
    プログラムの中から 4 回やっている。

    【引数】（win32-50-full のときの実際の値）
    job   : Stop 2 で作った manifest の中身（dict）。ここで使うのは 2 つだけ
            job['directory'] = ".../Eval/outputs/OneStreamer-4B/streamingbench/win32-50-full/memory/streamingbench"
            job['shards']    = [[65 問の ID], [65 問], [60 問], [60 問]]    ← GPU 0〜3 の担当
    gpus  : ['0', '1', '2', '3']     ← run.sh の GPUS=0,1,2,3 から
    phase : 'all'                    ← 記録づくり → 答える → 採点 を全部やる

    【戻り値】
    なし。全員が正常に終わったら戻る。1 人でも失敗したら RuntimeError で止まる。
    答えは、作業員がそれぞれ shards/predictions-00N.jsonl に書く（この関数は受け取らない）。
    """
    directory = Path(job['directory'])                                        # L56
    processes = []   # 起動した作業員の名簿: [(プロセス, 担当番号), ...]
    handles = []     # 開いたログファイル（最後に閉じるため）

    try:                                                                      # L57
        # ───── 前半: 4 人を起動する ─────
        for shard, ids in enumerate(job['shards']):                           # L58
            # 1 周目: shard = 0, ids = ['streamingbench-realtime-1985', '...-1986', ...]（65 問）

            if not ids:                                                       # L59
                continue    # 担当 0 問なら起動しない（問題数 < GPU 数のとき用）

            log = directory / 'logs' / f'shard-{shard:03d}.log'               # L60
            # → .../win32-50-full/memory/streamingbench/logs/shard-000.log
            log.parent.mkdir(parents=True, exist_ok=True)
            handle = log.open('a')   # 'a' = 追記。続きから回すと、前のログの後ろに書き足される  # L61
            handles.append(handle)

            env = dict(os.environ,                                            # L62
                       CUDA_VISIBLE_DEVICES=gpus[shard % len(gpus)],  # ★"0"。この作業員には GPU 0 しか見えない
                       PYTHONDONTWRITEBYTECODE='1',   # .pyc（Python のキャッシュ）を作らない
                       TOKENIZERS_PARALLELISM='false',# トークナイザーの並列処理の警告を止める
                       OMP_NUM_THREADS='4')           # CPU のスレッドを 4 本まで（4 人で取り合わないように）
            # dict(os.environ, ...) = 今の環境変数を全部写して、4 つを足す（上書きする）。
            # なので ONESTREAMER_CONTEXT_FRAMES なども届くが、作業員は使わない（窓の値は manifest にもう書いてある）

            command = [sys.executable,                                        # L63
                       str(ROOT / 'run_script/worker.py'),
                       str(directory / 'manifest.json'),
                       str(shard),
                       '--phase', phase]
            # → ["/mnt/HDD18TB/hayashi/envs/onestreamer-eval/bin/python",   ← 今動いている Python と同じもの
            #    ".../Eval/run_script/worker.py",
            #    ".../win32-50-full/memory/streamingbench/manifest.json",
            #    "0", "--phase", "all"]
            # ★作業員に渡すのは「manifest の場所」と「担当番号」だけ。
            #   問題・設定・割り振りは、作業員が manifest から自分で読む（Stop 4）

            process = subprocess.Popen(command, env=env,                      # L64
                                       stdout=handle,               # 作業員の画面出力 → ログファイルへ
                                       stderr=subprocess.STDOUT,    # エラー出力も同じログファイルへ
                                       start_new_session=True)      # 子分ごと 1 グループに（後でまとめて止めるため）
            # ★Popen は起動したらすぐ戻る（終わるのを待たない）。なので 4 人がほぼ同時に動き出す。
            # 作業員の出力はログへ行くので、tmux の画面には出ない → 様子は logs/shard-00N.log で見る

            processes.append((process, shard))                                # L65

        # ───── 後半: 見張る ─────
        while any(p.poll() is None for p, _ in processes):                    # L66
            # poll() = まだ動いていれば None、終わっていれば終了コード（0 = 正常）
            failed = [(p, s) for p, s in processes if p.poll() not in (None, 0)]   # L67
            if failed:                                                        # L68
                raise RuntimeError(f'Worker {failed[0][1]} exited ...; see {directory}/logs')
                # 1 人でもエラーで終わったら、ここで止まる → finally で残りも止める
            time.sleep(.5)   # 0.5 秒ごとに見回る                              # L69

        # … L70〜71 省略: 最後に終わった人がエラーだった場合のための念押し

    finally:                                                                  # L72
        # ───── 後片付け: 正常終了・エラー・Ctrl+C のどれでも必ず通る ─────
        for process, _ in processes:                                          # L73
            if process.poll() is None:                                        # L74
                os.killpg(process.pid, signal.SIGTERM)   # まだ動いている人に「止まって」と頼む（子分ごと）
        # … L75〜77: 10 秒待っても止まらなければ SIGKILL で強制終了
        for handle in handles:                                                # L78
            handle.close()
```

ターミナルで打つなら、GPU 0 の作業員は次と同じ:

```bash
CUDA_VISIBLE_DEVICES=0 /mnt/HDD18TB/hayashi/envs/onestreamer-eval/bin/python \
  run_script/worker.py .../win32-50-full/memory/streamingbench/manifest.json 0 --phase all \
  >> .../logs/shard-000.log 2>&1
```

**実物: 作業員のログ**（`logs/shard-000.log` の先頭）

```text
Loading checkpoint shards:  25%|██▌       | 1/4 ...      ← モデルを GPU に載せている（Stop 5）
caption_opt sample=stream-0db75af9728c2832 round=13 time=13.00/390.00s kind=response   ← 記録を書くループ（Stop 7）
caption_opt sample=stream-0db75af9728c2832 round=20 time=20.00/390.00s kind=standby
finished OneStreamer-4B streamingbench streamingbench streamingbench-realtime-0831     ← 1 問書き終えた（Stop 4）
finished OneStreamer-4B streamingbench streamingbench streamingbench-realtime-0832
```

GPU 0 の担当 65 問に対して、`finished` の行も 65 行ある。

> **つまずきポイント**: ここから先は **Ctrl+クリックで飛べない**。`worker.py` は関数として呼ぶのではなく、別のプログラムとして起動しているから。`Ctrl+P` で `worker.py` を開く。

👉 **`Ctrl+P` で `worker.py` を開く**

---

## Stop 4｜作業員が manifest を読んで、担当分を回す — `worker.py` の `main()`

`Eval/run_script/worker.py`（全部で 39 行）。

```python
def main():                                                                   # L6
    """
    【役割】
    1 人の作業員。manifest と担当番号を受け取り、自分の担当のうち「まだ終わっていない問題」を
    infer() に渡す。infer() から 1 問ずつ結果が返ってくるたびに、ファイルに 1 行書く。

    【受け取るもの】（コマンドの引数。Stop 3 の command）
    args.manifest = ".../win32-50-full/memory/streamingbench/manifest.json"
    args.shard    = 0
    args.phase    = "all"

    【書き出すもの】
    shards/predictions-000.jsonl に 1 問 1 行（JSON）。ログ（標準出力）に "finished ..." を 1 問 1 行
    """
    # … L7 省略: コマンドの引数を読む
    args = parser.parse_args()                                                # L8
    job = read(args.manifest)      # ★manifest を丸ごと読む。中身は Stop 2 の job と同じ
    job['phase'] = args.phase      # "all"
    # … L9 省略: データセット用の環境変数を整える

    directory = Path(job['directory'])                                        # L10
    path = directory / 'shards' / f'predictions-{args.shard:03d}.jsonl'       # L11
    # → ".../win32-50-full/memory/streamingbench/shards/predictions-000.jsonl"（自分の書き込み先）

    # … L12〜16 省略: 前回の実行が途中で落ちて、最後の行が書きかけなら、その行を切り捨てる

    done = read_rows(path)                    # すでに書いた行（続きから回すとき用）   # L17
    seen = {r['sample_id'] for r in done}     # 済んだ問題の ID
    # … L18 省略: 同じ問題が 2 回書かれていないかのチェック

    assigned = set(job['shards'][args.shard])                                 # L19
    # ★自分の担当: shards[0] の 65 問
    # … L20 省略: 済んだ行が自分の担当で、指紋が manifest と同じかのチェック（違えば止める）

    rows = [r for r in job['samples'] if r['sample_id'] in assigned - seen]   # L21
    # ★まだ終わっていない担当分。
    #   ⚠ 並び順は shards ではなく、job['samples']（= 元の注釈）の順。
    #     shards[0] の先頭は 1985 番だが、実際に最初に解くのは 0831 番。
    #     GPU 0 が解く順: 0831〜0835（1 本目の動画の 5 問）→ 1026〜（2 本目）→ … → 1036〜1040（sample_153）
    if not rows:                                                              # L22
        return    # 全部済んでいれば何もしない

    # … L23〜24 省略: GPU を使える状態にする
    if job['bench'] in ('ovobench', 'streamingbench'):                        # L25
        from onestreamer.local_runner import infer    # ★StreamingBench は OneStreamer 用の infer()
    # … L26〜30 省略: ほかのベンチマーク用の infer()

    expected = {r['sample_id'] for r in rows}                                 # L31
    for row in infer(job, rows):                                              # L32
        # ★infer() は 1 問終わるごとに row を 1 つ返してくる（yield。Stop 5）。
        #   row の実物は下
        # … L33 省略: 担当外・2 回目の問題が返ってきたら止める
        append(path, dict(row, status='ok', fingerprint=job['fingerprint']))  # L34
        # ★predictions-000.jsonl に 1 行足す。status と実験の指紋を付けて
        expected.remove(row['sample_id'])                                     # L35
        print(f"finished {job['model']} {job['bench']} {job['task']} {row['sample_id']}")   # L36
        # → ログの "finished OneStreamer-4B streamingbench streamingbench streamingbench-realtime-1036"
    # … L37 省略: 返ってこなかった問題があればエラー
```

**実物: 1036 番で書かれた 1 行**（`predictions-000.jsonl` から主なキーだけ）

```json
{
  "sample_id": "streamingbench-realtime-1036",
  "subtask": "Attribute Recognition",
  "end": 5.0,
  "question": "What is the distinctive feature of the man's appearance?",
  "answer": "B",
  "prediction": "B",
  "parsed_output": "B",
  "hit": 1,
  "caption_cache": ".../memory/shared_timelines/OneStreamer-4B/stream-180b5c540e4f7aec.json",
  "caption_counts": {"rounds": 5, "captions": 1, "summaries": 0, "invalid": 0},
  "memory_meta": {"memory_tokens": 90, "memory_events": 1, "truncated": false},
  "runtime_seconds": 2.51,
  "input_tokens": 10578,
  "status": "ok",
  "fingerprint": "067de6370c759e6e7782979181e6c1cd08b96e34a07d5de7e6c6f4bc37fbd181"
}
```

- `answer` は正解、`prediction` はモデルの答え、`hit` は正誤（1 = 正解）
- `caption_cache` は、この問題に使った記録のファイル（Stop 6・7 で書かれる）
- `fingerprint` が manifest と同じ。違う設定の結果が混ざらないように付けている
- ほかに、モデルに渡した記録の文章（`memory_text`）や注釈のキーも全部入っている

> **つまずきポイント**: 作業員は答えを親（`eval_queue.py`）に返さない。ファイルに書くだけ。親は全員が終わった後に、ファイルを読んでまとめる（Stop 2 の L248 `merged()`）。

👉 **L32 の `infer` を Ctrl+クリック**

---

## Stop 5｜モデルを載せて、1 問ずつ回す — `local_runner.py` の `infer()`

`Eval/Proactive_Eval/OneStreamer/src/onestreamer/local_runner.py`。ここから先が OneStreamer 本体のコード。

```python
def infer(job, rows):                                                         # L11
    """
    【役割】
    モデルを GPU に載せ、担当の問題を 1 問ずつ「記録を用意する → 答える → 採点する」。
    1 問終わるごとに、結果を yield で worker.py に返す（全部終わるのを待たずに、1 問ずつ返せる）。

    【引数】
    job  : manifest の中身（Stop 4 の job）
    rows : まだ終わっていない担当分（GPU 0 なら最大 65 問。元の注釈の順）

    【返すもの】（yield）
    1 問ごとに、注釈 ＋ 答え・正誤・記録の情報を足した dict（Stop 4 の「実物」）
    """
    p = job['protocol']                     # Stop 2 の設定                         # L13
    phase = job.get('phase', 'all')         # "all"
    memory = job['profile'] == 'memory'     # True（記録を使って答える）

    config = ExperimentConfig(..., caption=p['caption'], answer=p['answer'],  # L14〜16
                              cache_root=Path(job['directory']) / 'memory', ...)
    # 設定を 1 つの箱にまとめ直す。記録の置き場所 cache_root = ".../win32-50-full/memory/streamingbench/memory"

    engine = OneStreamerEngine(model_path=job['model_path'], dtype='bfloat16', ...)   # L17
    # ★モデル（OneStreamer-4B）を GPU に載せる。作業員 1 人につき 1 回だけ。
    #   ログの "Loading checkpoint shards: ..." はここ

    groups = {}                                                               # L18
    for row in job['samples']:                                                # L19
        sample = Sample.from_dict(row)
        groups.setdefault(_stream_key(sample), []).append(sample)             # L20
    # ★全問（担当外も含む 250 問）を、動画ごとにまとめる。_stream_key = (動画, start)
    #   groups[("videos/sample_153_real.mp4", 0.0)] = [1036(5秒), 1037(64秒), 1038(70秒), 1039(140秒), 1040(135秒)]
    #   partitions() が同じ動画の質問を同じ GPU にまとめているので、この 5 問は全部 GPU 0 の担当

    timeline_memory = {}     # 書いた記録をメモリ上にも置いておく（同じ動画の 2 問目以降で読み直さないため）   # L21

    for row in rows:                                                          # L22
        # ★1 問ずつ。sample_153 の番が来たとき: row = 1036 番（質問の時刻 5 秒）
        sample = Sample.from_dict(row)                                        # L23
        video = config.video_root / sample.video
        # → ".../StreamingBench/videos/sample_153_real.mp4"
        # … L24 省略: 記録を使わない設定のときの空の記録

        if memory:                                                            # L25
            # … L26: 記録づくりに渡す引数をまとめる
            if job['bench'] == 'streamingbench':                              # L27
                caption_data, _, cache_path = load_or_create_shared_caption(  # L28
                    engine=engine, config=config, sample=sample, video_path=video,
                    stream_samples=groups[_stream_key(sample)],   # ★同じ動画の 5 問をまとめて渡す
                    timeline_memory=timeline_memory, ...)
                # ★「この問題の記録をください」と頼む（Stop 6）。
                #   返ってくる caption_data = 質問の時刻 5 秒までの記録（実物は Stop 6）
                #   cache_path = ".../shared_timelines/OneStreamer-4B/stream-180b5c540e4f7aec.json"

        # … L30〜31 省略: --phase memory（記録だけ作る設定）のときは、ここで次の問題へ

        # … L32〜43 省略: ★答える → 採点する。後半のツアーで読む
        #   L32〜34  記録を文章にする（memory.py の MemoryBank、12,000 トークンまで）
        #   L35      直前 16 秒の画像を 16 枚読む
        #   L37〜38  モデルに答えさせる（engine.answer）→ "B"
        #   L39      採点する（score_prediction）→ hit = 1
        #   L40〜43  yield で結果を worker.py に返す（Stop 4 の L32 に戻る）
```

> **つまずきポイント**: 記録づくりと答えるのに使うモデルは、同じ `engine`（OneStreamer-4B）。指示文と入力の形を変えて、2 つの仕事をさせている。

👉 **L28 の `load_or_create_shared_caption` を Ctrl+クリック**

---

## Stop 6｜記録があれば読む、なければ書く — `cache.py` の `load_or_create_shared_caption()`

`Eval/Proactive_Eval/OneStreamer/src/onestreamer/cache.py`。

```python
def load_or_create_shared_caption(engine, config, model_alias, sample, stream_samples,
                                  video_path, allow_create, timeline_memory=None):   # L148
    """
    【役割】
    動画 1 本分の記録を「1 回だけ書いて、同じ動画の全部の質問で共有する」ための係。
    記録がもうあればファイル（かメモリ）から読むだけ。なければ Stop 7 で動画の最後まで書いて保存する。
    そのうえで、頼まれた問題の質問の時刻までの記録だけを切り出して返す。

    【引数】（sample_153 の 1 問目のときの実際の値）
    sample         : 1036 番（質問の時刻 5 秒）
    stream_samples : 同じ動画の 5 問 [1036, 1037, 1038, 1039, 1040]
    video_path     : ".../StreamingBench/videos/sample_153_real.mp4"
    timeline_memory: Stop 5 の L21 の入れ物

    【戻り値】（caption_data, 使い回したか, 記録ファイルのパス）。caption_data の実物は下
    """
    # … L158〜159 省略: 違う動画の問題が混ざっていないかのチェック

    path = shared_caption_cache_path(config, model_alias, stream_samples)     # L160
    # ★記録ファイルの名前。動画・start・質問の時刻の一覧から作ったハッシュの頭 24 文字（L106〜118）
    #   → ".../memory/streamingbench/memory/shared_timelines/OneStreamer-4B/stream-180b5c540e4f7aec.json"
    fingerprint = shared_caption_fingerprint(config, model_alias, stream_samples, video_path)   # L161
    # 記録の指紋。モデル・動画・質問の時刻・記録の設定（context_frames を含む）・指示文から作る（L120〜146）。
    # 設定が違う記録を、間違って使い回さないため

    # ───── あれば読む ─────
    # … L162〜172: メモリ上（timeline_memory）か、ファイル（path）に、指紋が同じ記録があれば timeline に読み込む。
    #   1036 番のとき: まだどちらにもない → timeline = None
    #   1037〜1040 番のとき: メモリ上にある → 読むだけ（すぐ終わる）

    # ───── なければ書く ─────
    if timeline is None:                                                      # L173
        # … L174〜175 省略: 書いてはいけない設定（--phase answer）なら止める
        max_end = max(item.end for item in stream_samples)                    # L176
        # → 140.0（5 問のうち最後の質問の時刻）。★動画をここまで書く
        template = replace(max(stream_samples, key=lambda item: item.end),    # L177〜181
                           sample_id=f"stream-{...}", end=max_end)
        # 動画 1 本分の「代表」の問題を作る: sample_id = "stream-180b5c540e4f7aec", start = 0.0, end = 140.0
        timeline = run_shared_caption_pass(                                  # L182
            engine=engine, sample=template, video_path=video_path,
            boundaries=sorted({item.end for item in stream_samples}),         # [5.0, 64.0, 70.0, 135.0, 140.0]
            caption_config=config.caption)
        # ★動画を 0〜140 秒まで 1 秒ずつ書く（Stop 7）。sample_153 では 203.5 秒かかった
        timeline.update({"fingerprint": fingerprint, ...})                    # L189〜195
        atomic_write_json(path, timeline)       # ★記録ファイルに保存          # L196
    if timeline_memory is not None:                                           # L197
        timeline_memory[path] = timeline        # メモリ上にも置く（2 問目以降用）

    # ───── この問題の分だけ切り出す ─────
    key = boundary_key(sample.end)              # → "5"                       # L200
    # … L201〜202 省略: その時刻の記録がなければ止める
    boundary = timeline["boundary_results"][key]                              # L203
    # ★Stop 7 が質問の時刻ごとに切り出しておいた記録から、5 秒目の分を取り出す
    result = {"sample_id": sample.sample_id, "question_time": sample.end,     # L204〜218
              "caption_context_frames": timeline["caption_context_frames"],  # 128
              "counts": boundary["counts"], "events": boundary["events"],
              "boundary_outputs": boundary["boundary_outputs"], ...}
    return result, reused, path                                               # L219
```

**実物: 1036 番に返った `caption_data`**（主なキー）

```json
{
  "sample_id": "streamingbench-realtime-1036",
  "question_time": 5.0,
  "caption_context_frames": 128,
  "counts": {"rounds": 5, "captions": 1, "summaries": 0, "invalid": 0},
  "events": [
    {"kind": "response", "start": 1.0, "end": 2.0,
     "text": "[1s] The man in the white shirt looks down at the man in the black suit.",
     "raw": "</Observe> [1s] The man in the white shirt looks down at the man in the black suit."}
  ],
  "boundary_outputs": []
}
```

Stop 5 に戻ると、この `events` が文章にされて、答えるときにモデルに渡る（L32〜34）。実際に渡された文章:

```text
<LONG_TERM_VIDEO_MEMORY>
This memory contains only observations generated before the question time.
Times are relative to the beginning of the evaluated video clip.
<SEMANTIC_SUMMARIES>
</SEMANTIC_SUMMARIES>
<EVENT_CAPTIONS>
[1s-2s] [1s] The man in the white shirt looks down at the man in the black suit.
</EVENT_CAPTIONS>
</LONG_TERM_VIDEO_MEMORY>
```

> **つまずきポイント**: 記録を書く時間がかかるのは、動画ごとの最初の 1 問（1036 番）だけ。1037〜1040 番は読むだけですぐ終わる。ログの `finished` が、ときどき数問まとめて出るのはこのため。

👉 **L182 の `run_shared_caption_pass` を Ctrl+クリック**

---

## Stop 7｜動画を 1 秒ずつ進めて記録を書く — `caption_optimized.py` の `run_shared_caption_pass()`

`Eval/Proactive_Eval/OneStreamer/src/onestreamer/caption_optimized.py`。この関数には AI が足した計測の行が混ざっている（行番号は今の VS Code のもの）。

```python
def run_shared_caption_pass(engine, sample, video_path, boundaries, caption_config):   # L255
    """
    【役割】
    動画 1 本を先頭から最後まで 1 秒ずつ進め、毎秒モデルに 1 回書かせて記録をためる。
    途中で質問の時刻に来たら、「その時刻までの記録」を質問ごとに切り出して取っておく。
    同じ動画の 5 問は、この 1 回のループの記録を共有する。

    【引数】（sample_153、本家の設定 win32-50-full のときの実際の値）
    engine         : Stop 5 で GPU に載せたモデル
    sample         : 動画 1 本分の「代表」。5 問のうち最後の時刻に合わせて作り直したもの（Stop 6 の L177〜181）
                     sample.sample_id = "stream-180b5c540e4f7aec"、sample.start = 0.0、sample.end = 140.0
    video_path     : ".../StreamingBench/videos/sample_153_real.mp4"
    boundaries     : [5.0, 64.0, 70.0, 135.0, 140.0]   ← 5 問の質問の時刻
    caption_config : manifest の protocol["caption"]（fps=4、context_frames=128 など）

    【戻り値】記録ファイル stream-180b5c540e4f7aec.json の中身になる dict（下の「実物」）
    """
    # … L263〜275 省略: 質問の時刻が 1 秒刻みに乗っているか、最後の質問が動画の終わりと同じかのチェック

    session = _caption_session(engine, sample, caption_config)                # L277
    # ★記録係。中身は caption_video.py の VideoCaptionSession（Stop 8）。
    #   直近 32 ターンの履歴（窓）を持っていて、step() で 1 行書く
    #   ⚠ L296 の step を Ctrl+クリックすると別のクラスに飛ぶ。_caption_session → VideoCaptionSession の順にたどる

    tracker = SegmentScopeTracker(sample.start, ...)                          # L278
    # まとめ（Summary）に付ける時間の範囲の始まりを覚えておく係。細部は気にしなくてよい

    outputs = []            # 毎秒の出力を全部（Silence も含む）ためる。140 秒なら 140 件     # L281
    events = []             # 記録に入るもの（Observe と Summary）だけをためる               # L282
    boundary_results = {}   # 質問の時刻ごとに切り出した記録: {"5": {...}, "64": {...}, ...}  # L283
    pending = iter(boundaries)                                                # L284
    next_boundary = next(pending, None)    # 次の質問の時刻。最初は 5.0                   # L285

    # … L286〜291 省略: 時間と GPU メモリの計測の準備（L287〜291 は AI が足したもの。本家にはない）

    for round_number, (start, end, frame) in enumerate(_caption_updates(video_path, sample, caption_config)):   # L292
        # ★1 秒に 1 周。_caption_updates（→ caption_video.py の iter_video_updates）が動画を 1 秒ずつ切り出して渡してくる
        #   1 周目: round_number = 0, start = 0.0, end = 1.0, frame = その 1 秒の画像 4 枚（4 fps）

        raw = session.step(frame, round_idx=round_number)                     # L296
        # ★モデルに 1 回書かせる（Stop 8）。返ってくるのは文字列 1 つ
        #   0 秒目: "</Silence>"
        #   1 秒目: "</Observe> [1s] The man in the white shirt looks down at the man in the black suit."

        event = tracker.parse_online(raw, start, end)                         # L298
        # 文字列 → 記録の 1 件（MemoryEvent）に変える。タグで種類が決まる（prompts.py の tag_to_kind）
        #   </Silence> → kind="standby"（記録に入れない）
        #   </Observe> → kind="response", start=1.0, end=2.0,
        #                text="[1s] The man in the white shirt looks down at the man in the black suit."
        #   </Summary> → kind="summary"

        outputs.append(_output_record(round_number, start, end, event, raw))  # L299, L308
        # 毎秒の出力を残す（Silence も含めて全部）。実際の 1 件:
        #   {"round": 1, "start": 1.0, "end": 2.0, "kind": "response",
        #    "output": "</Observe> [1s] The man in the white shirt looks down at the man in the black suit."}
        # … L295, L297, L300〜307 省略: 1 回の時間・入力トークン・履歴の範囲を測る（AI が足したもの）

        if event.kind in {"response", "summary"} and event.text:              # L309
            events.append(event)       # ★記録に入るのは Observe と Summary だけ               # L310

        # … L311〜319 省略: 進み具合をログに出す（ログの "caption_opt sample=... round=..." の行）

        while next_boundary is not None and end >= next_boundary - 1e-6:     # L321
            # ★質問の時刻に来たら。sample_153 では 4 周目（4〜5 秒、end = 5.0）で最初にここに入る
            causal_outputs = [item for item in outputs if item["end"] <= next_boundary + 1e-6]   # L322
            causal_events = [item for item in events if item.end <= next_boundary + 1e-6]       # L323
            # その時刻「まで」の分だけを取り出す（未来の記録は入れない）
            #   5 秒目: causal_events = [1 秒目の Observe 1 件だけ]
            segment_start = infer_open_segment_start(causal_events, sample.start)  # L324（まとめの範囲の始まり。細部は気にしなくてよい）

            boundary_results[boundary_key(next_boundary)] = finalize_caption_boundary(...)   # L326
            # ★その質問用の記録を確定させる（下の「寄り道」）。
            #   最後の出力が Observe なら、ここで <STREAM_END> を送ってまとめを 1 つ書かせる。
            #   5 秒目は最後が Silence だったので、まとめは書かせていない
            #   boundary_key(5.0) = "5"

            next_boundary = next(pending, None)    # 次の質問の時刻へ: 5.0 → 64.0     # L337
            # … L325, L336 省略: まとめにかかった時間の計測（AI が足したもの）

    # … L339〜340 省略: 動画が質問の時刻より先に終わっていないかのチェック

    return {                                                                  # L341
        "sample_id": sample.sample_id,              # "stream-180b5c540e4f7aec"
        "boundaries": boundaries,                   # [5.0, 64.0, 70.0, 135.0, 140.0]
        "caption_context_frames": ...,              # 128（＝窓 32 秒）
        "runtime_seconds": ...,                     # 203.5（140 秒の動画を書くのにかかった時間）
        "causal_events": [...],                     # 動画全体で記録に入ったもの全部
        "outputs": outputs,                         # 毎秒の出力 140 件
        "boundary_results": boundary_results,       # ★質問の時刻ごとの記録。Stop 6 がここから 1 つ取り出して返す
        # … ほかに動画のパス、fps、指示文の種類など。L353〜355 は AI が足した計測の値
    }
```

**実物: 毎秒の出力 `outputs` の最初の 6 件**（記録ファイルから）

| round | 秒 | kind | output |
|---|---|---|---|
| 0 | 0〜1 | standby | `</Silence>` |
| 1 | 1〜2 | response | `</Observe> [1s] The man in the white shirt looks down at the man in the black suit.` |
| 2 | 2〜3 | standby | `</Silence>` |
| 3 | 3〜4 | standby | `</Silence>` |
| 4 | 4〜5 | standby | `</Silence>` ← ここで 5 秒目の質問の分を切り出す |
| 5 | 5〜6 | standby | `</Silence>` |

140 秒の間に、記録に入った Observe は 51 件。Summary は 0 件（モデルが自分からまとめを 1 度も書いていない）。

**実物: 返り値の `boundary_results`**（質問の時刻ごとの記録の数）

| キー（質問の時刻） | rounds（書かせた回数） | captions（Observe） | summaries（Summary） | boundary_outputs（質問の時刻に書かせたまとめ） |
|---|---|---|---|---|
| `"5"` | 5 | 1 | 0 | なし |
| `"64"` | 64 | 19 | 0 | なし |
| `"70"` | 70 | 20 | 0 | なし |
| `"135"` | 135 | 48 | 0 | なし |
| `"140"` | 140 | 51 | 0 | なし |

5 問とも、質問の時刻の最後の出力が Silence だったので、まとめは書かせていない。

`boundary_results["5"]` の中身（Stop 6 がこれを取り出して返す）:

```json
{
  "question_time": 5.0,
  "counts": {"rounds": 5, "captions": 1, "summaries": 0, "invalid": 0},
  "events": [
    {"kind": "response", "start": 1.0, "end": 2.0,
     "text": "[1s] The man in the white shirt looks down at the man in the black suit."}
  ],
  "boundary_outputs": []
}
```

### 寄り道: 質問の時刻でまとめを書かせる — `finalize_caption_boundary()`

L326 の `finalize_caption_boundary` を Ctrl+クリックすると来られる（同じファイルの L126）。

```python
def finalize_caption_boundary(engine, session, causal_events, causal_outputs,
                              segment_start, start, end, caption_config, ...):   # L126
    """
    【役割】
    ある質問の時刻での記録を確定させる。最後の出力が Observe（書きかけの場面がある）なら、
    モデルに <STREAM_END> を送って、まとめ（Summary）を 1 つ書かせて足す。

    【戻り値】その質問用の記録（boundary_results["5"] など。上の実物）
    """
    events = list(causal_events)        # ★写しを作る。ここで足したまとめは、この質問の記録にだけ入る   # L139
    last_kind = causal_outputs[-1]["kind"] if causal_outputs else None        # L141
    # 質問の時刻の直前の出力の種類。sample_153 の 5 秒目: "standby"（Silence）
    should_flush = caption_config["flush_summary"] and last_kind == "response"   # L142
    # ★まとめを書かせるのは、flush_summary が true で、かつ直前が Observe のときだけ

    if should_flush:                                                          # L144
        raw = session.finish_boundary()                                       # L147
        # = 履歴の後ろに <STREAM_END> を足して、もう 1 回書かせる（caption_video.py L132）
        # → 例: "</Summary> [0s-31s] The person places a tray on the machine, ..."（sample_348 の 31 秒目）
        # … L148〜169 省略: 書けなかったときの予備の手順、出力を記録の 1 件に変える
        events.append(event)            # その質問の記録にだけ足す                     # L171

    return {"question_time": end, "counts": {...},                           # L174〜186
            "events": [event.to_dict() for event in events],
            "boundary_outputs": boundary_outputs}
```

> **つまずきポイント**: L139 で写しを作っているので、質問の時刻に書かせたまとめは、**その質問でしか使われない**。次の質問の記録には入らない。また `<STREAM_END>` で書かせた出力は、記録係の履歴（窓）にも戻らない。だから質問があってもなくても、後の毎秒の出力は変わらない。

👉 **L277 の `_caption_session` を Ctrl+クリック → 中の `VideoCaptionSession` を Ctrl+クリック**

---

## Stop 8｜窓を切って、モデルに 1 行書かせる — `caption_video.py` の `step()`（ゴール）

`Eval/Proactive_Eval/OneStreamer/src/onestreamer/caption_video.py`。まず、記録係が作られるところ。

```python
class VideoCaptionSession:                                                    # L35
    def __init__(self, engine, sample, config):                               # L37
        """
        【役割】
        記録係を 1 人作る。動画 1 本につき 1 人（Stop 7 の L277）。
        直近 max_rounds ターン分の履歴（＝窓）を持ち、step() のたびに 1 行書く。

        【引数】
        config : manifest の protocol["caption"]（fps=4、context_frames=128 など）
        """
        self.engine = engine                                                  # L38
        self.protocol = get_caption_control_protocol(config)                  # L39
        # ★指示文と出力タグの決まり（prompts.py の silence_observe_summary_v50_training_user）
        # … L40 省略: </Silence>・</Observe>・</Summary> がモデルの特別な単語として登録されているかのチェック
        self.fps = int(config['fps'])                    # 4                           # L41
        self.max_frames = int(config['context_frames'])  # 128                         # L42
        # … L43〜44 省略: fps が 2 か 4 で、context_frames が fps で割り切れるかのチェック
        self.max_rounds = self.max_frames // self.fps    # ★128 ÷ 4 = 32（ターン＝秒）   # L45
        # … L46〜48 省略: 画像の大きさ、1 回に書く長さの上限（128 トークン）
        self.history = []                                # ★履歴（窓）。最初は空      # L49
```

そして、毎秒呼ばれる `step()`（全部で 8 行）。

```python
    def step(self, update, round_idx):                                        # L123
        """
        【役割】
        1 秒分の画像を受け取り、履歴に足し、窓からはみ出した古いターンを捨て、
        履歴全部（指示文 ＋ 直近 32 秒の画像 ＋ 自分がその間に書いた出力）をモデルに入れて 1 行書かせる。

        【引数】
        update    : その 1 秒の画像 4 枚（VideoUpdate。start, end, frames, timestamps）
        round_idx : 何周目か（0 始まり）

        【戻り値】モデルの出力の文字列 1 つ（"</Silence>" や "</Observe> [1s] ..."）
        """
        turn = self.encode(update)                                            # L124
        # 1 秒分の画像 4 枚を、モデルが読める形（画像トークンの塊 ＋ "<0.0-1.0 seconds>" のような時刻の文字）に変える。
        # 細部は後半のツアーで読む
        self.history.append(turn)                                             # L125
        self.history = self.history[-self.max_rounds:]                        # L126
        # ★★窓。直近 32 ターン（32 秒）だけ残し、それより古いターンを捨てる。
        #   manifest の context_frames = 128 が、最終的に効くのはこの 1 行
        self._data = {}                                                       # L127
        self._last_answer = self.generate()                                   # L128
        # ★履歴全部をモデルに入れて 1 行書かせる（中で build_inputs() が会話の形に組み立てる。後半で読む）
        turn['answer'] = self._last_answer                                    # L129
        # ★自分の出力も履歴のこのターンに残す。次の秒から、モデルは自分が書いたものも見ながら書く
        return self._last_answer                                              # L130
```

**実物: `sample_153` で窓が効いている様子**（記録ファイルの毎秒の行から。履歴のターン数などは AI が足した計測の値）

| 秒 | 出力 | 履歴のターン数 | 履歴の始まり | 入力トークン | 1 回書く時間 |
|---|---|---|---|---|---|
| 0 | `</Silence>` | 1 | 0 秒 | 421 | 0.21 秒 |
| 1 | `</Observe> [1s] The man in the white shirt looks down at the man in the black suit.` | 2 | 0 秒 | 640 | 1.09 秒 |
| 13 | `</Observe> [13s] The man in the white shirt puts on his black suit jacket.` | 14 | 0 秒 | 3,344 | 1.43 秒 |
| 31 | `</Silence>` | 32 | 0 秒 | 7,457 | 1.36 秒 |
| 32 | `</Observe> [32s] The man in the white shirt buttons up his suspenders.` | **32**（増えない） | **1 秒**（ずれ始める） | 7,461 | 1.81 秒 |
| 70 | `</Observe> [70s] The man in the white shirt stands up.` | 32 | 39 秒 | 7,504 | 1.72 秒 |

- 31 秒目までは、履歴が 1 秒に 1 ターンずつ増え、入力トークンも増えていく
- 32 秒目からは、履歴が 32 ターンで止まり、始まりが 1 秒・2 秒…と後ろへずれる。入力は約 7,500 トークンで止まる
- 窓を 8 秒（`context_frames = 32`）にした実験では、これが 8 ターン・約 2,000 トークンで止まる

> **つまずきポイント**: 窓が捨てるのは「画像」だけではない。そのターンに自分が書いた出力（`turn['answer']`）も一緒に捨てる。つまり窓 32 秒のモデルは、「直近 32 秒の画像」と「直近 32 秒に自分が書いた文」だけを見て次の 1 行を書く。33 秒以上前に書いた記録は、書くときには見えない（答えるときには全部使う）。

---

## 前半のまとめ

```text
execute()            ジョブ 1 つ（streamingbench / memory）を作り、鍵をかける
 → execute_jobs()    250 問を読み、protocol（context_frames=128 など）と shards（GPU ごとの担当）を作って manifest.json に書く
 → run_workers()     作業員 4 人を別プログラムとして起動（渡すのは manifest の場所と担当番号だけ）
 ══ 別プログラム ══
 → worker.py         manifest を読み、担当分を infer() に渡し、1 問ごとに predictions-00N.jsonl に 1 行書く
 → infer()           モデルを載せ、1 問ずつ「記録を頼む → 答える → 採点」
 → load_or_create_shared_caption()   動画ごとに 1 回だけ記録を書いて保存し、質問の時刻の分を切り出して返す
 → run_shared_caption_pass()         0〜140 秒を 1 秒ずつ進め、Observe と Summary をためる。質問の時刻で切り出す
 → step()            ★直近 32 ターンだけ残して、モデルに 1 行書かせる
```

設定が通る道:

```text
configs/streamingbench.json "context_frames": 128
 → protocol()（Stop 2）→ manifest.json の protocol.caption.context_frames
 → worker.py が manifest を読む（Stop 4）→ infer() の config.caption（Stop 5）
 → VideoCaptionSession の max_rounds = 128 ÷ 4 = 32（Stop 8 の L45）
 → step() の self.history[-32:]（Stop 8 の L126）
```

## 後半（次に書く）

- `step()` の中: `encode()`（画像 → トークン）、`build_inputs()`（モデルに渡す会話の組み立て。指示文・画像・自分の過去の出力の並び）、`generate()`
- 答える: `local_runner.py` L32〜38（記録の文章化と 12,000 トークンの上限、直前 16 枚、`engine.answer()`）
- 採点: `score_prediction()` → `merged()` → `score_job()` → `metrics.json`
