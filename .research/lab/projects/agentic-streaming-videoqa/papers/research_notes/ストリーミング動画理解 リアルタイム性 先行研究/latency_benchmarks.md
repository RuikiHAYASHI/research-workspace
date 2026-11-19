# ストリーミング動画理解ベンチマークは「リアルタイム性」を何で測っているか（2024–2026）

- 調べた日: 2026-11-19。書いた人: AI（Claude のサブエージェント、deep-research の researcher 役）
- 確かさの印:
  - **[原文抽出]** arXiv の abs / HTML 全文を WebFetch（要約モデル経由）で読んだもの。式・数値は原文の表現に近いが、論文に引用するなら PDF で見直すこと
  - **[検索]** 検索結果の抜粋・二次サイトだけで、原文で確かめていないもの
  - **[ローカル]** このワークスペースの既存メモ（2026-11-06 の proactive ベンチのメモなど。OneStreamer の公式評価コードで確認済みの内容）
  - **[AI]** 私の推論
- 用語: 「実時間（wall-clock）を測る」= GPU 上の実際の処理時間・TTFT・処理 fps などを報告すること。「動画の時刻で測る」= 応答の**動画内タイムスタンプ**と正解区間の比較だけで、計算がどれだけ遅くても点は変わらないこと

## Q1. 実時間（wall-clock）の遅延を測る、またはストリームの速さで動くことを要求するベンチはどれか。時刻を模擬するだけで計算を無視するのはどれか

### Takeaway
主要なストリーミング QA ベンチ（StreamingBench・OVO-Bench・SVBench・OmniMMI・RTV-Bench・RIVER・StreamEQA・ProactiveVideoQA・ODV-Bench など）は、**採点そのものには実時間を入れていない**。「質問時刻で動画を切ってオフライン QA にする」か「動画内の時刻で応答タイミングを採点する」だけで、モデルが 1 問に 10 秒かかっても点は同じ。実時間を**評価プロトコルの一部として**測るのは、2026 年の StreamingEval（MaxFPS・TTFT を固定メモリ予算の下で測る）と Streaming-Eval（"Harnessing Streaming Video in the Wild"、TTFT・E2E を 1 秒の実時間しきい値と比較）くらいで、それ以外は手法論文が付録的に TTFT・fps・GPU メモリを自己申告しているだけ。

### Cited Findings

**ベンチ別の一覧（実時間の扱い）**

| ベンチ | 書誌 | 規模 | モデルが見るもの・質問の来かた | 実時間（wall-clock）・計算 | 出典 |
|---|---|---|---|---|---|
| StreamingBench | arXiv 2411.03628（2024-11）。会議は [検索] で未確定（OneStreamer は ICASSP 2026 と引用 [ローカル]） | 900 本・4,500 問・18 タスク、4 択 | 1 本に 5 問、別々の時刻。**質問時刻までで動画を切り、オフライン QA に変換**（PO だけ例外） | **測らない**。Flash-VStream は公式スクリプトが「excessive processing time」で動かなかったと記載 | [原文抽出](https://arxiv.org/html/2411.03628) |
| OVO-Bench | CVPR 2025（DOI 10.1109/CVPR52734.2025.01761、[検索] mlanthology）/ arXiv 2501.05510 | 644 本・約 2,800（2,814）QA・12 タスク | Backward / Real-Time / Forward。Forward は時間軸に沿って**密に何度も問い合わせる** | 採点には入れない。ただし**別に実行時間の分析**あり: Backward・Real-Time から 100 問、フレーム数対平均推論遅延（FlashVStream は A100×1、他は A100×4） | [原文抽出](https://arxiv.org/html/2501.05510) |
| SVBench | ICLR 2025 spotlight（[検索] ICLR proceedings）/ arXiv 2502.10810 | 1,353 本・49,979 QA（評価 200 本・7,374 QA）、1 本平均 8.61 対話 | QA チェーンを時刻順に、前の QA を文脈に入れて答える | 本文の評価は精度だけ。付録 F.2「Correlation Between Inference Speed and Consumption with Video Length」があるが**中身は未読** | [原文抽出](https://arxiv.org/html/2502.10810) |
| OmniMMI | CVPR 2025（[CVF](https://openaccess.thecvf.com/content/CVPR2025/html/Wang_OmniMMI_A_Comprehensive_Multi-modal_Interaction_Benchmark_in_Streaming_Video_Contexts_CVPR_2025_paper.html)）/ arXiv 2503.22952 | 1,121 本・2,290 問・6 サブタスク、平均 324.3 秒 | 時刻 t の質問に t までの履歴で答える | **測らない**。提案 M4 の「low latency」は主張のみで数値なし | [原文抽出](https://arxiv.org/html/2503.22952) |
| RTV-Bench | NeurIPS 2025 Datasets & Benchmarks（[検索] OpenReview PDF）/ arXiv 2505.02064 | 552 本・167.2 時間・4,608（本文では 4,631）QA | オンラインモデルは時刻に質問を受ける。オフラインモデルは**該当区間だけを切って渡す** | **測らない**（A800×2 の記載のみ） | [原文抽出](https://arxiv.org/html/2505.02064) |
| RIVER | ICLR 2026（[iclr.cc](https://iclr.cc/virtual/2026/poster/10006620)）/ arXiv 2603.03985 | 1,067 本・4,278 問、最長 120 分 | 窓ごとの video-text-to-text。質問後、各窓で応答するか決める。1fps のスライド窓（ネイティブオンラインは 4fps） | **測らない**。序論で「latency-accuracy tradeoff」を目標に挙げるが結果なし | [原文抽出](https://arxiv.org/html/2603.03985) |
| StreamEQA | arXiv 2512.04451（2025-12）、会議未記載 | 156 本・20,731 QA・42 サブタスク、平均 67.55 秒 | **Video[t_e:t_q] を切ってオフラインで渡す**（「simulates a streaming QA scenario」） | **測らない**（A6000 の記載のみ） | [原文抽出](https://arxiv.org/html/2512.04451v1) |
| ProactiveVideoQA | arXiv 2507.09313（2025-07）、会議未記載 | 1,377 本・1,427 問（WEB/EGO/TV/VAD） | 質問は動画の最初。2 秒（WEB, 2fps）または 5 秒（他, 1fps）のチャンクごとに進める | **測らない**。時刻は動画内のタイムスタンプだけ | [原文抽出](https://arxiv.org/html/2507.09313v2) |
| ODV-Bench（StreamForest 内） | NeurIPS 2025 Spotlight / arXiv 2509.24871 | 1,190 本の車載動画・6,322 QA、5〜90 秒 | [ローカル] OneStreamer の評価コードでは質問時刻までの区間を 4fps で一括入力する普通の動画 QA | ベンチとしては測らない（[検索]＋[ローカル]） | [検索](https://arxiv.org/abs/2509.24871)、[ローカル](../../2026-11-06-ovbench-odvbench-summary.md) |
| OST-Bench | arXiv 2507.07984、会議未確認 | 1.4k シーン・10k QA（ScanNet・Matterport3D・ARKitScenes） | エージェントの探索に沿って**逐次観測**を受け取る（動画ではなく身体化された探索） | **言及なし**（abs のみ確認） | [原文抽出](https://arxiv.org/abs/2507.07984) |
| StreamBench（StreamChat） | ICLR 2025 / arXiv 2501.13468 | 306 本・24.8 時間・1.8K QA・6 タイプ | 各タイプが 1 本に 1 回ずつ → 1 本で多ラウンド対話 | **測る（手法比較として）**: RPD（Request Processing Delay）＝「ユーザーが入力を終えてから生成開始まで」、処理 FPS。A800×2 | [原文抽出](https://arxiv.org/html/2501.13468) |
| ESTP-Bench | NeurIPS 2025 / arXiv 2510.14560 | Ego4D val 890 本・2,264 問・14 タスク | 質問列 {(q_i, t_qi)}、各時刻で沈黙/応答/高解像度フレーム要求を選ぶ | **一部測る**: APS（Actions Per Second）対 ESTP スコア（A40）、KV キャッシュの大きさ。ms 単位の遅延はなし | [原文抽出](https://arxiv.org/html/2510.14560v1) |
| StreamingEval | arXiv 2603.21493（2026-03）。ACL 2026 Findings 掲載の可能性（[検索] aclanthology、題目が "Framework" に変わっている） | OVO-Bench・StreamingBench を再利用、12 モデル | フレームプレイヤーが一定間隔 ρ（**1fps**）でフレームを出し、フレームごとに符号化。オフラインモデルは**固定容量のメモリバンク（FIFO）** | **測る（プロトコルの中核）**: MaxFPS、TTFT、E2E（付録）。RTX 4090 48GB、BF16 | [原文抽出](https://arxiv.org/html/2603.21493) |
| Streaming-Eval（Harnessing Streaming Video in the Wild） | arXiv 2606.08615（2026-06） | 138 本・15 カテゴリ（QA 総数の記載なし）＋実況 100 件（LiveSports3K-CC） | 1 秒ごとにモデルを呼び、質問は任意の時刻に来る（無いときは空） | **測る**: TTFT・E2E を 2 時間のスポーツ中継（1fps、H200×1）で、**1 秒の実時間しきい値**と比較 | [原文抽出](https://arxiv.org/html/2606.08615v1) |
| Inf-Streams-Eval（StreamingVLM） | ICLR 2026 / arXiv 2510.09608 | 平均 2 時間超の動画（件数は abs に記載なし） | 毎秒のフレームと文の対応（実況） | 採点は GPT-4o-mini との win rate。手法側で「H100 1 枚で最大 8 FPS の安定した実時間性能」を報告 | [原文抽出](https://arxiv.org/abs/2510.09608) |
| FastBench | arXiv 2610.12427（2026-10） | 306 QA・8 ドメイン | 有限の文脈予算の下での高速イベント知覚 | abs では**実時間の計測なし**。焦点はサンプリング fps と文脈予算 | [原文抽出](https://arxiv.org/abs/2610.12427) |

**実時間を測るものの詳細**

- StreamingEval の MaxFPS は「持続的なバックログを生じずに維持できる最大入力レート」、TTFT は「質問の到着から最初のトークン生成までの経過時間（wall-clock）」、E2E は「質問の到着から最終出力の完了までの wall-clock 時間」 — [原文抽出](https://arxiv.org/html/2603.21493)
- StreamingEval のメモリ予算はバイト単位: 視覚トークン上限 B_i = ⌊M_bytes / (d_i·s_emb + 2·L_i·h_kv·s_kv)⌋（射影後の視覚埋め込み＋KV キャッシュ）。1.5G・1.0G・0.5G・0.3G・0.1G を掃引し、主表は 0.5G — [原文抽出](https://arxiv.org/html/2603.21493)
- StreamingEval の結果: VideoChatOnline の MaxFPS は 1 FPS の要求を大きく下回る。多くのモデルは満たし、いくつかは 4〜8 FPS。TTFT はおおむね 1.5 秒未満（Qwen3-VL-8B 0.20 秒、Flash-VStream-7B 0.12 秒、Flash-VStream-7B* 1.31 秒）。OVO-Bench Overall は Qwen3-VL-8B 58.00、Flash-VStream-7B 33.15、StreamForest-7B 55.57。精度は 1.0G〜1.5G でほぼ飽和し、0.5G 以下で明確に下がる — [原文抽出](https://arxiv.org/html/2603.21493)
  - 注意: Qwen3-VL の OVO 値が表 1（58.00）と表 2（448px で 53.34）で食い違い、本文に説明がない。Qwen3-VL が表 1 では 8B、付録では 7B — [原文抽出](https://arxiv.org/html/2603.21493)
- Streaming-Eval: プレフィックスキャッシュありの StreamingHarness は TTFT/E2E が約 4 秒から 1 秒未満に下がる。スライド窓推論は約 4 秒で安定、フル注意は数百秒で文脈が飽和。パーセンタイルや分散の記載はなし。クローズドモデルは API のレート制限のため小さいメモリ設定（Ts=10 秒、M=4、L=8）で、比較可能性に影響しうる — [原文抽出](https://arxiv.org/html/2606.08615v1)
- StreamBench（StreamChat）の表 4: FPS は StreamChat Slow 15 / Base 20 / Fast 32、Video-online 5、Flash-VStream 1。RPD は Slow 0.90 秒 / Base 0.89 / Fast 0.85、Video-online 1.07、Flash-VStream 4.15。精度は Slow 64.7% → Fast 61.7%（速くすると精度が下がる） — [原文抽出](https://arxiv.org/html/2501.13468)
- OVO-Bench の実行時間分析: 遅延はフレーム数に対して指数的に増える（著者の表現）。64 フレームで Qwen2-VL-7B と FlashVStream でも「平均約 4 秒」かかり、実時間対話は「far from reach」 — [原文抽出](https://arxiv.org/html/2501.05510)
- ESTP-Bench: KV キャッシュは LIVE 9,636.0（単問）/ 31,199.5（文脈付き）に対し、提案モデル 942.0 / 3,242.8。本文の「ベースラインの約 0.11%」は表の比（約 9.8%）と合わず、序論の「約 1/10」が正しそう。LIVE は約 2 FPS で動く — [原文抽出](https://arxiv.org/html/2510.14560v1)

**手法論文が自己申告している実時間の値（ベンチの採点外）**

- SimpleStream（arXiv 2604.02317）の表 3 は、観測フレーム 16/64/256 での TTFT（ms）: SimpleStream-4f（Qwen2.5-VL-7B）35/33/38、HERMES 27/29/29、Flash-VStream 36/63/67、Dispider 490/1,460/3,810、TimeChat-Online 156/607/3,072。ピーク GPU メモリは図 3 のみで数値なし。ハードウェアは取得範囲に記載なし — [原文抽出](https://arxiv.org/html/2604.02317v1)
- Em-Garde（arXiv 2603.19054、Microsoft ほか）: 「任意長の動画で A100 上 10〜15 fps」、本文 4.4 節では約 13 fps。提案生成は非同期で fps に含まれない。MMDuet-2 は「実時間しきい値をすぐに超える、かなり高い遅延」 — [原文抽出](https://arxiv.org/html/2603.19054v1)
- OneStreamer 表 4: 360 秒の OVOBench サンプル・H200×1 で、Full（全履歴）TTFT 4.560 秒・25.18 GB・62,094 トークン、FIFO（Recent-16）0.094 秒・9.69 GB、PHCM 0.124 秒・9.98 GB — [ローカル](../../2026-11-04-onestreamer-paper-translation-ja.md)
- STC（CVPR 2026）の GitHub は 2026-06 に、ReKV 設定・0.5fps での ViT 符号化と LLM プレフィルの秒数を測るランタイム計測を追加した — [検索](https://github.com/lern-to-write/STC)

### Inferences
- [AI] 「ストリーミング」ベンチの大多数は、**動画の時刻（どの時点までを見せるか）を模擬するが、計算時間は凍結されている**。モデルが推論中も動画は止まって待ってくれるので、「遅いが正確」なモデルが不利にならない。実時間で追いつけるかは、手法論文の自己申告（ハードウェア・解像度・フレーム数がばらばら）でしか比べられない
- [AI] 実時間をプロトコルに入れた 2 つ（StreamingEval・Streaming-Eval）も、「遅れたら入力フレームを捨てる／答えが遅れた分だけ時刻がずれて減点される」という**遅延と精度を 1 つの点に結合する仕組み**までは入れていない（取得した範囲では、遅延と精度を並べて報告するだけ）。StreamingEval の MaxFPS は「1 fps の要求を満たすか」の合否に近い
- [AI] StreamBench（StreamChat）の Fast/Slow の比較は、「速くすると精度が下がる」トレードオフを同一手法内で示した数少ない例

### Gaps
- SVBench 付録 F.2（推論速度と動画長の相関）の中身は未読（HTML の 100,000 文字以降）
- StreamingEval の E2E の数値、StreamingBench での結果、ACL 2026 Findings 掲載の確定は未確認（aclanthology は検索結果のみ）
- Streaming-Eval の QA 総数、遅延曲線の具体値は原文に記載なし（取得範囲）
- Inf-Streams-Eval の件数・遅延の定義（per-token latency と実時間しきい値）は abs からは取れなかった
- OST-Bench・ProactiveVideoQA・StreamEQA の採録先は未確認
- 「推論中も動画が進み続け、遅れた分のフレームを落とす／遅延を時刻ずれとして採点に入れる」ベンチは、今回見つからなかった（見つからなかったことも情報）

## Q2. 応答タイミング（能動的応答の窓）を評価するのはどれか。どう採点するか

### Takeaway
タイミングを採点するベンチは多いが、**すべて動画内の時刻で**測る（実時間ではない）。形式は大きく 3 つ: (a) 許容幅つきの合否（StreamingBench PO の 2 秒、OVO-Timing/Em-Garde の 2 秒窓 F1、ViSpeak の [t, t+2 秒]）、(b) 時間減衰つきの得点（OVO-Bench Forward の指数減衰、RIVER の「早すぎは 0・遅れは線形減衰」）、(c) 区間内の品質曲線の面積や重みつき F1（ProactiveVideoQA の PAUC、ESTP-F1、Streaming-Eval の SW-F1、OmniInteract の IA-QTF1）。早すぎる応答を明示的に 0 にするのは RIVER と ViSpeak、区間外の応答を無視して減点しないのは ProactiveVideoQA。

### Cited Findings
- **StreamingBench Proactive Output（PO）**: 毎秒「Is it the right time to output?」と問い、最初の "Yes" を出力時刻とする。正解時刻との差が「2 秒未満」なら正解。モデルは「タイミングの精度が足りない」、許容幅を広げると精度が急に上がる — [原文抽出](https://arxiv.org/html/2411.03628)
- **OVO-Bench Forward Active Responding**: 質問時刻 t0 以降の時刻 t_i で密に問い合わせ、t0〜t_i で手がかりが十分か判定させる。REC の得点 = Σ e^(i·p1)·F·2^(−(m′−m)·p2)（p1=0.2、p2=0.05）、SSR・CRR は Σ F·2^(−(m′−m)·p)（p=0.5、F は GPT-4o 判定）。m′ は応答時刻、m は基準時刻。早すぎる応答の扱いは明示されていない。著者自身が「常に Yes と答えるモデルも 0 より高い点が出る」公平性の限界を認めている — [原文抽出](https://arxiv.org/html/2501.05510)
- **OVO-Timing（Em-Garde の評価、OneStreamer では文献 [45]）**: Em-Garde（arXiv 2603.19054）は OVO-Bench の元の Forward 指標を「間接的なオフライン精度」で、常に yes と答えると CRR で約 60% 取れるとして、Online Recall = |Tc|/|Tgt|、Precision = |Tc|/|Tr| に置き換えた。付録 B.1 で、応答が正解時刻の **2 秒窓**内なら正解。**応答の中身の正しさは評価しない**と明記 — [原文抽出](https://arxiv.org/html/2603.19054v1)
  - OneStreamer 公式コード（`ovo_timing.py`）では、正解時刻 1 つにつき ±2 秒以内の応答を 1 つまで対応づけ、タスク内で R・P を平均して F1。REC/SSR の正解時刻は「各回・各手順の始まり + 2 秒」、CRR は手がかりの時刻 1 つ。172 問。このベンチだけ温度 0.7 のサンプリング — [ローカル](../../2026-11-06-proactive-benchmarks-answer-and-scoring.md)
  - 注意: 「OVO-Timing」という名前を Em-Garde の原文で確認したわけではない（OneStreamer の引用とコードからの対応）。名前の出どころは未確認
- **ProactiveVideoQA の PAUC**: 正解の各応答ターンに金の文と区間 (t_start, t_end)。区間内の応答時刻 τ_p ごとに、それまでの応答をつないだ文を GPT-4.1 が 0〜2 点で採点。曲線は (t_start, 0.5) から (t_end, s_P) まで、折れ線の下の面積を (t_end − t_start)×S で割り、ターン平均。ω で時刻を t_start 側へ寄せる: τ′ = t_start + (1 − ω)(τ − t_start)。ω=0 で時刻を完全に重視、ω=1 で無視。既定 ω=0.5 を推奨 — [原文抽出](https://arxiv.org/html/2507.09313v2)
  - 区間内で一度も応答しないと 0.5/2 = 25 点。区間外の応答は無視（減点なし） — [ローカル](../../2026-11-06-proactive-benchmarks-answer-and-scoring.md)
  - 能動型モデルは同じ内容を繰り返しがちで、MMDuet の EGO での重複ターン率は 99.4%（表 5）。人の注釈者も区間を過ぎてから遡って答えることがある — [原文抽出](https://arxiv.org/html/2507.09313v2)
- **OmniMMI**: PA（Proactive Alerting）は最初の能動的応答が指定の時間枠内なら成功（窓の長さは本文に記載なし）。PT（Proactive Turn-taking）は応答不要の問い合わせで応答しなかった割合 — [原文抽出](https://arxiv.org/html/2503.22952)。PA の窓は注釈の区間（例 124〜150 秒）で、LLM 判定なし — [ローカル](../../2026-11-06-proactive-benchmarks-answer-and-scoring.md)
- **RIVER の Response Accuracy Metric**: 正解時刻 t_g を中心とする長さ w の許容窓。窓内は満点、**早すぎる応答は 0 点**（「strictly penalizes early responses with a score of zero」）、遅れは窓を過ぎてから線形に 0 まで減衰。w の数値は本文に記載なし（取得範囲） — [原文抽出](https://arxiv.org/html/2603.03985)
- **ESTP-F1**: ESTP-F1 = 2ΣS(g_k) / (2ΣS(g_k) + FP + FN)。S(g_k) は LLM 判定の内容点 S_answer と時刻点 S_time を合わせた正解ごとの点で、二値の TP を置き換える。正解窓に入った予測だけが有効。1 問あたり平均 3.96 の有効回答区間。S_time の関数形は本文になく付録 — [原文抽出](https://arxiv.org/html/2510.14560v1)
- **Streaming-Eval の SW-F1**: 正解窓 W 内で答えと完全一致 → TP、窓外の非沈黙出力 → FP、窓内に有効な予測がない → FN。SW-F1 = w_TP·TP / (w_TP·TP + w_FP·FP + w_FN·FN)、w_TP = w_FN = 2.0、w_FP = 0.2（窓外の発話への罰は軽い） — [原文抽出](https://arxiv.org/html/2606.08615v1)
- **ViSpeak**: 最初の応答が、正解時刻 t なら [t, t+2 秒]、区間 [a, b] なら [a, b+2 秒] に入れば時刻正解。早すぎは不可。時刻が外れたら内容点 0 — [ローカル](../../2026-11-06-proactive-benchmarks-answer-and-scoring.md)（ViSpeak 原論文は未読）
- **RealStreamEval（EvoStreaming、arXiv 2605.10343）**: フレーム単位の多ターン評価で、逐次観測を与え「不要な応答を罰する」。既存ベンチはタイミングの判断を「評価者側に外部化している」と批判。罰の式は abs に記載なし — [原文抽出](https://arxiv.org/abs/2605.10343)
- **OmniInteract（arXiv 2605.26485）**: 250 本・1,430 の応答スロット（1Q1A 1,062、1QnA 368）。各スロットにトリガー・応答窓・目標の答え。指標 IA-QTF1（Interaction-Aware Quality-Timeliness F1）ほか。最良でも IA-QTF1 0.368、1QnA は 0.052 — [原文抽出](https://arxiv.org/abs/2605.26485)
- **Omni-DuplexEval（arXiv 2605.17360）**: 660 本・9 タスク（Real-Time Description・Proactive Reminder）。LLM 判定がタイムスタンプを見て時刻と内容を一緒に評価。最良でも全体 39.6%、Proactive Reminder 20.0%。実時間の遅延計測の記述は abs にない — [原文抽出](https://arxiv.org/abs/2605.17360)

### Inferences
- [AI] タイミング指標は「早すぎ」と「遅すぎ」の扱いがベンチごとにばらばらで、同じモデルでも指標によって順位が変わりうる。例: PAUC は区間外の喋りすぎを罰しないが、SW-F1・ESTP-F1・RealStreamEval は FP を罰する
- [AI] OVO-Timing は時刻だけを見るので、内容が間違っていても点が入る。逆に OVO-Bench Forward の元の指標は「常に Yes」で点が取れる。両者とも「正しい内容を正しい時刻に」を同時には要求していない
- [AI] どの指標も、モデルの**計算遅延による応答の遅れ**は反映しない（応答時刻は「その時点までのフレームで出力したか」で決まり、実際に何秒かかったかは無関係）

### Gaps
- RIVER の窓幅 w、OmniMMI PA の窓の決め方（論文での定義）、ESTP-F1 の S_time の式は本文の取得範囲になかった
- 「OVO-Timing」という名称がどの文献で定義されたか（Em-Garde 原文での名称）は未確認
- ViSpeak・LiveSports-3K・MMDuet（MAGQA）の原論文は今回は読んでいない

## Q3. 1 本の動画に、ストリームが続く中で別々の時刻に複数の質問をするベンチはどれか（各候補の検証）

### Takeaway
「1 本に複数の質問がある」ものは多いが、**前の質問と答えを文脈に持ったまま、同じストリームの続きで次の質問に答える**（本当の多ターン）ものは少ない。SVBench（QA チェーン、前の QA を文脈に入れる）、OmniMMI MD（前の答えを使う最大 3 ターン、全部正解で 1 ヒット）、StreamBench（1 本で 6 タイプの多ラウンド）、ESTP-Bench（約 46% が文脈連結）、StreamingBench SQA（**正解の**過去 QA をテキストで付けるだけ）がこれに当たる。StreamingBench・RTV-Bench・StreamEQA・RIVER は 1 本に複数質問があるが、**各質問を独立に（多くは切り出したクリップで）解く**。ProactiveVideoQA・OVO-Timing は質問 1 つに対して複数回の応答。

### Cited Findings
- **StreamingBench**: 「各動画は異なる時点に提示される 5 つの質問を持ち、連続したストリーミングを模擬する」。ただし各質問は「先頭から質問時刻まで」の切り出しクリップで独立に解く。**SQA だけ**、過去の QA 対を現在の質問の前に付けるが、**モデル自身の答えではなく正解**を付ける — [原文抽出](https://arxiv.org/html/2411.03628)
- **OVO-Bench Forward**: 1 つの質問を質問時刻以降に密に何度も問い合わせる（多質問ではなく、同じ質問の多時点）。問い合わせ間隔・回数は本文に固定値なし — [原文抽出](https://arxiv.org/html/2501.05510)
- **SVBench**: 動画をクリップに分け、各クリップに 5〜6 ラウンドの QA チェーン。Dialogue 評価では「QA チェーン内で現在のタイムスタンプまでのすべての先行 QA 対」を文脈に入れ、チェーンが終わると次のクリップへ。Streaming 評価では、後のチェーンに時間的リンクがある質問で「80% の確率で次のチェーンの関連質問へ飛ぶ」。1 対話平均 4.29 QA、1 本平均 8.61 対話。指標は METEOR・GPT4-Score と LLM による SA/CC/LC/TU/IC と OS — [原文抽出](https://arxiv.org/html/2502.10810)
- **OmniMMI MD（Multi-turn Dependency）**: 「後の質問が前の質問の答えに依存する一連の質問」、最大 3 ターン。関連する全質問に正解して初めてヒット。SG（Dynamic State Grounding）は「同じ質問を異なる時間的状態で繰り返し問う」 — [原文抽出](https://arxiv.org/html/2503.22952)。OneStreamer のコードでは MD の次の質問に**モデル自身の前の答え**を差し込むので、誤りが連鎖する — [ローカル](../../2026-11-06-proactive-benchmarks-answer-and-scoring.md)
- **RTV-Bench MTQA（Multi-Timestamp QA）**: 「同じ根底の問い」を動画の複数時点で評価し、場面の変化で正解が変わる。採点は質問グループ単位で、発展問題（q2）は基本問題に正解した場合だけ点になる。オフラインモデルには質問ごとに該当区間だけを切って渡す — [原文抽出](https://arxiv.org/html/2505.02064)
- **RIVER**: 1 本に複数質問あり（Ego4D の例では 312.5 秒の動画に約 270.8 秒と 305.96 秒の 2 問。LVBench の例は 1 問）。Retro-Memory は同じ 372 問を 4 つの間隔で聞く — [原文抽出](https://arxiv.org/html/2603.03985)、[ローカル](../../2026-11-12-distant-evidence-streaming-benchmarks.md)
- **StreamEQA**: 約 21K QA がそれぞれタイムスタンプを持つ（156 本なので 1 本平均約 133 問は私の計算）。各質問は Video[t_e:t_q] を切り出し、ゼロショット・単一ラウンドで解く（前の QA は文脈に入らない） — [原文抽出](https://arxiv.org/html/2512.04451v1)
- **StreamBench（StreamChat）**: 6 タイプの質問が 1 本に 1 回ずつ出て多ラウンド対話になる。時刻の規則は事象に対して定義（SF は開始 30 秒以内、SM は事象終了から 20 秒以内、LM は事象終了から 1 分超）。ターン間の点の差の平均を Coherence として報告（低いほど良い）。動画が推論中も流れ続ける模擬かどうかは明記なし — [原文抽出](https://arxiv.org/html/2501.13468)
- **ESTP-Bench**: 形式的には質問列 {(q_i, t_qi)}。約 46% の質問が文脈的に連結。文脈付きタスクは難しく、アブレーションで文脈付き性能は 18.9（LIVE）→ 43.6（提案）— [原文抽出](https://arxiv.org/html/2510.14560v1)
- **ProactiveVideoQA**: 質問は動画の最初に 1 つ。応答は多ターン可（正解も時刻ごとに複数ターン） — [原文抽出](https://arxiv.org/html/2507.09313v2)
- **OVO-Timing**: 質問は最初に 1 回、応答は何回でも — [ローカル](../../2026-11-06-proactive-benchmarks-answer-and-scoring.md)
- **ODV-Bench**: 1,190 本に 6,322 QA で 1 本に複数質問はあるが、[ローカル] の確認では 6,348 問すべてが動画の先頭（0 秒）から質問時刻までを一括入力する独立 QA — [ローカル](../../2026-11-06-ovbench-odvbench-summary.md)、[検索](https://arxiv.org/abs/2509.24871)
- **OST-Bench**: 逐次観測を受け、現在の入力と過去の記憶を統合する。質問が多ターンかは abs から確認できず。探索の範囲が長くなるほど精度が下がる — [原文抽出](https://arxiv.org/abs/2507.07984)
- **Streaming-Eval**: 質問は任意の時刻にまばらに来て、証拠がたまってから後で答えてよい。対話モードは proactive / punctual / contextual × 時間方向 backward / present / forward — [原文抽出](https://arxiv.org/html/2606.08615v1)
- **OmniInteract**: 1QnA（継続的なタスク監視・手順案内）と入れ子の対話（nested interaction）、割り込みの診断を含む — [原文抽出](https://arxiv.org/abs/2605.26485)

| ベンチ | 1 本に複数質問 | 前の QA を文脈に持つ | 同一ストリームを継続して処理 | 判定 |
|---|---|---|---|---|
| StreamingBench | ○（5 問） | SQA だけ（正解の QA をテキストで） | ×（質問ごとに切り出し） | 部分的 |
| OVO-Bench Forward | △（同じ質問を多時点） | × | 模擬（密な問い合わせ） | 多時点だが多質問ではない |
| SVBench | ○（平均 36.94 QA/本） | ○ | 模擬（クリップ順に進む） | 多ターン |
| OmniMMI MD / SG | ○ | MD は ○（自分の答えが入る） | 時刻 t までの履歴 | 多ターン |
| RTV-Bench MTQA | ○（同じ問いを多時点） | 記載なし | オンラインモデルは ○、オフラインは切り出し | 多時点 |
| RIVER | ○ | 記載なし | 窓ごとに進む | 多質問 |
| StreamEQA | ○（平均約 133） | ×（単一ラウンド） | ×（切り出し） | 独立 QA |
| StreamBench | ○（6 タイプ） | ○（多ラウンド対話） | 記載なし | 多ターン |
| ESTP-Bench | ○ | ○（約 46% 連結） | ○（各時刻で行動選択） | 多ターン |
| ProactiveVideoQA / OVO-Timing | ×（質問 1 つ） | — | ○（チャンク・フレームごと） | 多応答 |
| ODV-Bench | ○ | × | ×（一括入力） | 独立 QA |
| OST-Bench | 記載なし（abs） | 記載なし | ○（逐次観測） | 未確認 |

### Inferences
- [AI] 「同じストリームを 1 回だけ流し、その間に質問が来て、前の答えも覚えたまま次に答える」設定で、かつ**その間の処理時間も問われる**ベンチは見つからなかった。多ターン系（SVBench・OmniMMI MD・StreamBench・ESTP）も、質問ごとに推論が終わるまで動画は待ってくれる
- [AI] StreamingBench SQA は正解の過去 QA を与えるので、実際の多ターン運用で起こる「自分の誤答の連鎖」は測れない。これを測るのは OmniMMI MD（自分の答えを差し込む）

### Gaps
- SVBench の Streaming 評価で、モデルがどの範囲の動画を見るか（直前のクリップだけか先頭からか）の細部は取得範囲で未確認
- RTV-Bench・RIVER で、前の質問の答えを文脈に入れるかは本文で確認できなかった
- OST-Bench の質問形式は abs のみで、HTML 全文は未読

## Q4. 既存ストリーミングベンチの「実時間制約を測っていない」点を批判する論文、実時間評価プロトコルを提案する論文はあるか

### Takeaway
ある。2026 年に入って明確に増えた。**StreamingEval**（実時間制約・メモリ予算を固定して遅延と精度を同時評価）、**Streaming-Eval / Harnessing Streaming Video in the Wild**（単発・オフライン風の質問への批判、TTFT と 1 秒しきい値）、**EvoStreaming の RealStreamEval**（タイミングの判断を評価者に外部化していると批判）、**Em-Garde**（OVO-Bench Forward の指標はゲームできると批判し、時刻 F1 に置換）、**SimpleStream**（ベンチの集計が直近知覚に偏り、記憶を測れていないと批判。TTFT・メモリも報告）。ベンチ側でも OVO-Bench・StreamingBench・RIVER が「現行モデルは実時間処理が弱い」と書くが、自らは実時間を採点に入れていない。

### Cited Findings
- StreamingEval: 一部のベンチは「動画を質問時刻で切るが、まだオフラインで処理する擬似ストリーミング設定」を使う、「精度だけを報告すると、厳しいオンライン制約下での実用性が見えなくなる」と批判。結論は「'online' を名乗る現在の手法は、厳しいストリーミング制約の下で確実には動かない」 — [原文抽出](https://arxiv.org/html/2603.21493)。abs では、先行研究は「限られた視覚文脈での QA 精度」か「符号化効率」の個別の側面に偏り、「現実的な資源制約下での実用的な配備可能性」を見落としている — [原文抽出](https://arxiv.org/abs/2603.21493)
- Harnessing Streaming Video in the Wild: 既存ベンチは「評価を、短いクリップへの単発・オフライン風の質問に還元している」。遠い証拠の想起、未来の証拠が来るまで応答を保留すること、ストリーム全体での一貫性を見落としている。2.2 節では主に応答の正しさだけを見て、質問も過去か現在に限られると指摘 — [原文抽出](https://arxiv.org/html/2606.08615v1)
- EvoStreaming（RealStreamEval）: 既存のストリーミングベンチは「このタイミングの判断を評価者に外部化している」 — [原文抽出](https://arxiv.org/abs/2605.10343)。結果は、5 つのオープン VideoLLM 基盤で RealStreamEval 総合が最大 10.8 点改善（1,000 件の自己生成データ）。人と最良のオープンモデルの差が約 38 点という数値は二次サイトのみ — [検索](https://benchmarklist.com/benchmarks/realstreameval/)
- Em-Garde: OVO-Bench の元の Forward 指標は「間接的なオフライン精度」で、常に yes と答えるモデルが CRR で約 60% を取れる。「元の評価目的に戻る時だ」として Online Recall/Precision を採用 — [原文抽出](https://arxiv.org/html/2603.19054v1)
- SimpleStream（arXiv 2604.02317）: 「歴史的文脈を足すと想起は改善しうるが、実時間の知覚を弱めることが多い」。現行ベンチは「純粋に長期記憶を測っていない」、集計スコアは「直近の知覚に重い重み」。OVO-Bench の HLD は長期記憶評価と「概念的にずれている」。12 トラックのマクロ平均は能力タイプ間で釣り合っていない。直近 N フレームのベースラインが「公開済みストリーミングモデルに並ぶか上回る」（OVO-Bench 67.7% vs HERMES 59.2%、StreamingBench 80.59% vs 79.44%）。推奨: 直近の知覚と長期記憶を分けて報告し、強い単純ベースラインを示すこと — [原文抽出](https://arxiv.org/html/2604.02317v1)
- OVO-Bench 自身: 64 フレームで約 4 秒の応答遅延から、実時間対話は「far from reach」、より効率的な推論フレームワークが要ると結論 — [原文抽出](https://arxiv.org/html/2501.05510)
- StreamingBench 自身: 「現行モデルは実時間処理の点で性能が低い」と書くが、根拠は精度で、遅延は測っていない — [原文抽出](https://arxiv.org/html/2411.03628)
- RIVER 自身: オフラインモデルは単発 QA では良いが「実時間処理に苦戦する」 — [原文抽出](https://arxiv.org/html/2603.03985)
- FastBench: 既存ベンチは「低ダイナミックな場面」に偏り、「1〜2 FPS の疎なサンプリングは速い事象を見逃す」。Qwen3-VL-8B は 2 FPS 32.9% → 24 FPS 44.6%、最良の Gemini-3.5-Flash でも 50.7% — [原文抽出](https://arxiv.org/abs/2610.12427)
- 低遅延の対話システム論文（arXiv 2609.13986）は、モデル側のストリーミングだけでは低遅延は保証できず、エンドポイント検出・バッファリング・配信・デコード・再生もユーザーが感じる遅延に効くとして、伝送遅延を推論・QA 遅延と分けて測る — [検索](https://arxiv.org/pdf/2609.13986)
- Video Streaming Thinking（arXiv 2603.12262）は質問→回答の遅延を報告し、再生中に推論を進めて推論コストを再生時間に分散する設計 — [検索](https://arxiv.org/html/2603.12262)（数値は未確認）

### Inferences
- [AI] 批判の軸は 3 つに分かれる: (1) **計算・遅延の軸**（StreamingEval、Streaming-Eval、OVO-Bench の付随分析）、(2) **タイミング判断の軸**（RealStreamEval、Em-Garde、PAUC・SW-F1 系）、(3) **何を測っているかの軸**（SimpleStream: 記憶 vs 直近知覚、FastBench: サンプリング fps）。(1) と (2) を 1 つの採点で結合したもの（遅れて出した正しい答えを、計算遅延の分だけ時刻ずれとして減点する）は見つからなかった
- [AI] 本プロジェクト（agentic-streaming-videoqa）の観点では、StreamingEval のプロトコル（1fps のフレームプレイヤー、固定バイト予算のメモリ、MaxFPS・TTFT）が、OVO-Bench・StreamingBench をそのまま使って「実時間で追いつけるか」を足す最も直接的な先行例。SimpleStream の TTFT 表と OneStreamer の表 4 は、手法側の自己申告の書き方の参考になる

### Gaps
- StreamingEval・Streaming-Eval とも、評価コードの公開状況・ライセンスは未確認
- RealStreamEval の規模・罰の式・実時間計測の有無は abs のみで未確認（二次サイトの数値は原文で未検証）
- 2609.13986 と 2603.12262 は検索抜粋のみで、原文を読んでいない
- 2024 年のもの（VStream-QA / Flash-VStream、VideoLLM-online の LiveChat 系の fps 報告など）は今回の範囲で原文を確認していない
