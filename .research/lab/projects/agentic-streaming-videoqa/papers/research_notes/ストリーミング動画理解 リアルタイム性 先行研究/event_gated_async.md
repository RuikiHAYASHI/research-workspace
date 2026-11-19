# いつ重い計算を走らせるかで実時間性を得るストリーミング動画理解手法（イベント駆動・変化トリガ・小モデル監視・早期終了・非同期設計, 2024–2026）

調査日: 2026-11-19。主に arXiv の HTML 全文（WebFetch で要約抽出）と arXiv 抄録ページで確認した。
表記ルール:
- **【原論文確認】** = arXiv HTML 全文で節・表番号まで確認した内容（ただし WebFetch の要約モデル経由なので、数値は原文 PDF で最終確認が望ましい）
- **【抄録のみ】** = arXiv 抄録ページだけで確認。本文の数値は未確認
- **【二次情報】** = 検索結果の要約・解説記事・chatpaper など。原論文で未確認
- 発表学会は、arXiv ページに書かれていない場合は手元の比較表（`2026-11-02-streaming-model-benchmark-comparison.md`）の CVF・proceedings リンクに従った（その旨を明記）

## Q1. 所定のフレームレートで実時間に動くと報告している手法はどれか。どう測ったか

### Takeaway
fps を数値で掲げているのは StreamMind（単一 A100 で 100 fps）、VideoLLM-online（A100 で 10 fps 超、表では 13.5 fps）、StreamingVLM（単一 H100 で最大 8 fps）、Em-Garde（A100 で 10–15 fps、約 13 fps）、V-Rex（エッジで 3.9–8.3 fps）、LiveCC（1 フレームあたり 0.5 秒未満で 2 fps）くらい。測り方は手法ごとにばらばらで、「入力 fps を上げて 1 秒分の映像の処理時間が 1 秒以内か」（StreamMind）、「5 分クリップの平均スループット」（VideoLLM-online）、「1 トークン 0.1 秒以内を実時間の閾値とする」（StreamingVLM）などがある。重いモデルを何回呼んだかと合わせて fps を出している論文は見つからなかった。

### Cited Findings

#### 手法別カタログ（fps・遅延の実測があるもの）

**StreamMind** — ICCV 2025（手元表の CVF リンク: [CVF](https://openaccess.thecvf.com/content/ICCV2025/html/Ding_StreamMind_Unlocking_Full_Frame_Rate_Streaming_Video_Dialogue_through_Event-Gated_ICCV_2025_paper.html)）、arXiv [2503.06220](https://arxiv.org/html/2503.06220)
- 【原論文確認】仕組み（Sec. 2.2–2.4）: 毎フレーム、状態空間モデル型の知覚器 EPFE（Selective State Space、56M パラメータ）が隠れ状態を更新し、1 フレームを 1 個の知覚トークンにする。LLM の手前に置いた Cognition Gate が、ユーザーの質問と今の知覚トークンから `</response>` か `</silence>` を出す。応答のときだけ、メモリから知覚トークンをサンプルしてプーリングし、LLM に渡す。ゲートは LLM の浅い 4 層で初期化する（Shallow Layer Transfer）。抄録は「関連するイベントが起きたときだけ LLM を呼ぶ」と書く — [arXiv 2503.06220](https://arxiv.org/html/2503.06220)
- 【原論文確認】速度（抄録, Sec. 3.4, Fig. 6）: 抄録は「単一 A100 で 100 fps」。Sec. 3.4 は A100 と H100 で、入力 5〜100 fps のときに 1 秒分の映像を処理する時間を測った。VideoLLM-online と VideoLLM-MoD は「10 fps を超えるストリームの処理に苦労する」と書き、Sec. 3.3 は「10 倍高い fps」を処理できるとする。1 フレームあたりの遅延の数値は本文になく、Fig. 6 の図だけ。LLM を実際に何回呼んだかは報告していない — [arXiv 2503.06220](https://arxiv.org/html/2503.06220)
- 【原論文確認】精度（Table 1, 2）: Ego4D で TriggerAcc 43.34%（VideoLLM-online 32.34%、MoD 32.36%）、SoccerNet で 52.18%（online 31.25%）。Ego4D narration で TimeDiff 1.89 / Fluency 60.2% / PPL 2.02 / Correctness 77.3%（online は 2.04 / 45.0% / 2.43 / 48.1%）。SoccerNet で TimeDiff 14.02 / Fluency 70.35%（online は 15.62 / 46.35%） — [arXiv 2503.06220](https://arxiv.org/html/2503.06220)

**VideoLLM-online（LIVE）** — CVPR 2024、arXiv [2406.11816](https://arxiv.org/html/2406.11816)
- 【原論文確認】仕組み: 応答すべき時刻より前のフレームでは EOS を予測するよう学習する（Streaming EOS）。推論時は、EOS の確率が閾値 θ 以上ならそのフレームは黙って次へ進む。θ は 0.5〜0.8 が、閾値なしよりかなり良い。KV キャッシュはフレームをまたいで使い続ける。CLIP ViT-L（307M）のエンコードと 7B/8B LLM のデコードを並列にし、フレームトークンを FIFO キューで渡す。こうしてエンコードが遅いデコードを待たない — [arXiv 2406.11816](https://arxiv.org/html/2406.11816)
- 【原論文確認】速度: 「5 分クリップのストリーミング対話を、平均で A100 上 10 fps 超で支えられる。メモリは 20GB 未満」。Table 1d（Ego4D narration、単一 A100）: Interleaved 34.4G / 1.5 fps、Per-frame streaming 24.9G / 7.5 fps、LIVE 18.2G / 13.5 fps — [arXiv 2406.11816](https://arxiv.org/html/2406.11816)
- 【原論文確認】精度（Table 1a）: LM-PPL / TimeDiff / Fluency は、Interleaved 2.45 / 6.47 / 11.1%、Per-frame 3.34 / 2.52 / 37.7%、LIVE 2.43 / 2.32 / 42.6%。8B-v1+ は TimeDiff 2.05 / Fluency 45.3%（Table 3） — [arXiv 2406.11816](https://arxiv.org/html/2406.11816)

**StreamingVLM** — ICLR 2026、arXiv [2510.09608](https://arxiv.org/abs/2510.09608)
- 【原論文確認】仕組み（Sec. 2.1–2.2）: ゲートではなく KV キャッシュの再利用で実時間にする。attention sink のテキスト 512 トークン、直近テキスト 512 トークン、直近 16 秒分の視覚トークンだけを残す。追い出しのあと RoPE の位置を詰める（contiguous RoPE）。学習では 1 秒ごとに映像と実況を交互に並べ、実況がない秒には "..." を入れる。こうして黙る秒を学ぶ — [arXiv 2510.09608](https://arxiv.org/html/2510.09608)
- 【原論文確認】速度（Sec. 3.3, Fig. 7）: 実時間の閾値を 10 トークン/秒（1 トークン 0.1 秒以内）とおく。full attention は最後に OOM になり、重なりなしのスライディング窓は周期的に遅延が跳ね上がる。重なりありの窓は再計算が無駄。StreamingVLM は「単一 H100 で最大 8 fps」で安定する。ミリ秒単位の遅延の数値はない — [arXiv 2510.09608](https://arxiv.org/html/2510.09608)
- 【原論文確認】精度: Inf-Streams-Eval で GPT-4o mini に対する win rate 66.18%。LiveCC に対しては 87.81%（chunked）/ 99.12%（infinite）。OVO-Bench Realtime は 56.00 から 61.96、LongVideoBench は 54.70 から 59.00 — [arXiv 2510.09608](https://arxiv.org/html/2510.09608)

**LiveCC** — CVPR 2025、arXiv [2504.16030](https://arxiv.org/html/2504.16030)
- 【原論文確認】仕組み（Sec. 3.2）: 2 fps で、1 秒ごとにフレームと ASR の単語を交互に並べる。字幕のない無音のフレームでは省略記号トークン " …" を予測する（＝黙る判断がトークンになっている）。240 秒ごとに視覚トークンを捨て、テキストは残して再 prefill する — [arXiv 2504.16030](https://arxiv.org/html/2504.16030)
- 【原論文確認】速度: Fig. 1 のキャプションに「7B モデルで 1 フレームあたり 0.5 秒未満の遅延で、2 fps の実時間アプリを支える」。Table 5 の応答遅延は、LLaVA-Video-72B 20.51 秒（クリップ入力）、LLaVA-Video-7B 5.62 秒、LiveCC-7B-Instruct 0.17 秒（フレーム入力）。HTML 全文の要約では推論ハードウェアの記載を確認できなかった — [arXiv 2504.16030](https://arxiv.org/html/2504.16030)
- 【二次情報・食い違い】検索結果の要約には「H100 で 1 フレームあたり平均 0.16 秒」とある。Table 5 の 0.17 秒と食い違うが、別の箇所（PDF 版）の記述かもしれない。未解決 — [CVF PDF（検索結果）](https://openaccess.thecvf.com/content/CVPR2025/papers/Chen_LiveCC_Learning_Video_LLM_with_Streaming_Speech_Transcription_at_Scale_CVPR_2025_paper.pdf)
- 【原論文確認】精度: LiveSports-3K-CC の対 GPT-4o win rate は 41.5（Instruct）/ 43.2（Base）。Video-MME は 64.1 / 70.3（字幕なし / あり）、OVO-Bench 59.8 — [arXiv 2504.16030](https://arxiv.org/html/2504.16030)

**Em-Garde** — arXiv [2603.19054](https://arxiv.org/html/2603.19054)（v2 は 2026-06-28。学会は未記載。Microsoft Research のページあり）
- 【原論文確認】速度（Sec. 3.5, 4.4）: ストリーミングのループは A100 で「最大 10–15 fps」、Sec. 4.4 では「約 13 fps」。視覚エンコードのキャッシュで 2–3 倍速くなる。ストリームがどれだけ長くても 1 ステップのコストは一定と主張する。MMDuet2 との遅延比較は Fig. 6 の定性的な図だけ（「すぐに実時間の閾値を超える」）。FLOPs の記載はない — [arXiv 2603.19054](https://arxiv.org/html/2603.19054)
- 仕組みと精度は Q2・Q4 に書く

**V-Rex** — HPCA 2026、arXiv [2512.12284](https://arxiv.org/abs/2512.12284)
- 【抄録のみ】ハードウェアとソフトウェアの協調設計。学習なしの ReSV が、時間・空間の類似度でトークンをクラスタにまとめ、KV キャッシュを動的に取り出す。取り出しエンジン（DRE）は、ビット単位の計算ユニットと早期終了（early-exit）型の計算ユニットを持つ。エッジで 3.9–8.3 fps。AGX Orin GPU と比べて 1.9–19.7 倍速く、エネルギー効率は 3.1–18.5 倍。DRE の電力は全体の 2.2%、面積は 2.0%。精度低下は「無視できる」とだけ書く（手元表では COIN のみで、ベースより平均 0.8 ポイント低い） — [arXiv 2512.12284](https://arxiv.org/abs/2512.12284)

**ROMA**（Real-time Omni-Multimodal Assistant） — arXiv [2601.10323](https://arxiv.org/html/2601.10323)（ACL Findings 2026 という情報は【二次情報】の検索結果だけ）
- 【原論文確認】速度（Sec. 3.2.3）: 音声と映像（2 fps）を 1 秒単位にまとめて入れる。「1 単位のエンコードに平均 0.3697 秒」。推論ハードウェア、実時間係数、エンドツーエンドの応答遅延は報告していない — [arXiv 2601.10323](https://arxiv.org/html/2601.10323)

**TimeChat-Online** — ACM MM 2025、arXiv [2504.17343](https://arxiv.org/html/2504.17343)
- 【原論文確認】速度（Sec. 5, Fig. 1）: トークンを 81.1% 落とすと、推論遅延が 3220 ms から 1820 ms に下がる（1.76 倍速）。推論ハードウェアは書いていない（学習は 8×A800）。推論は 1 fps — [arXiv 2504.17343](https://arxiv.org/html/2504.17343)

**ShallowStream** — arXiv [2609.02780](https://arxiv.org/abs/2609.02780)
- 【抄録のみ】MLLM の浅い層だけでフレームをエンコードし、浅い層の KV キャッシュから検索用の索引を常に作っておく（index shallow）。質問が来たら、浅い層の attention スコアで根拠フレームを選び、深い層まで使って答える（answer deep）。1 フレームあたりの prefill 遅延が最大 52.1 倍、10 秒のエンドツーエンド遅延が最大 11.9 倍下がる。精度は「最強の既存手法と同等」とだけ書く — [arXiv 2609.02780](https://arxiv.org/abs/2609.02780)

**VideoScan** — arXiv [2503.09387](https://arxiv.org/abs/2503.09387)
- 【抄録のみ】1 フレームを 1 個の「semantic carrier」トークンで表し、視覚トークンは prefill で 1 回処理したあと捨てる。LLaVA-Video より最大約 5 倍、従来の効率化手法より 1.29 倍速い。GPU メモリは動画の長さによらず約 18GB で一定。fps・ハードウェア・精度の数値は抄録にない — [arXiv 2503.09387](https://arxiv.org/abs/2503.09387)

**LiveStar** — NeurIPS 2025（[proceedings](https://proceedings.neurips.cc/paper_files/paper/2025/hash/2ce4f0b8e24c45318352068603153590-Abstract-Conference.html)）
- 【抄録のみ】応答するか黙るかを、1 回の forward pass で検証して決める（response-silence decoding）。ピークエンド型のメモリ圧縮と streaming KV キャッシュで、推論が 1.53 倍速く、OmniStar の 5 タスクで FPS が 12.0% 上がる。意味的な正しさは平均 19.5% 向上、タイミングのずれは 18.1% 減る — [NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/2ce4f0b8e24c45318352068603153590-Abstract-Conference.html)

**Flash-VStream** — ICCV 2025（手元表の CVF リンク）、arXiv [2406.08085](https://arxiv.org/abs/2406.08085)
- 【抄録のみ（v2, 2024）】長いストリームを実時間で処理しながら質問に同時に答えられ、推論遅延と VRAM が大きく減ると主張する。抄録には数値も、メモリ更新と応答の分け方も書かれていない。ICCV 版の CVF ページは 403 で読めなかった — [arXiv 2406.08085](https://arxiv.org/abs/2406.08085)

#### fps の実測がない、または未確認のもの
- **Dispider**（CVPR 2025、arXiv [2501.03218](https://arxiv.org/html/2501.03218)）【原論文確認】: 遅延・スループット・ハードウェアの実測はなく、VideoLLM-online との時間比較もない。Dispider は 1 fps、VideoLLM-online は 2 fps で評価（Tables 1–3）。結論の「計算効率」の主張を裏付ける測定はない — [arXiv 2501.03218](https://arxiv.org/html/2501.03218)
- **ViSpeak**（ICCV 2025、arXiv [2503.12769](https://arxiv.org/html/2503.12769)）【原論文確認】: 推論の速度・遅延の測定はない。1 fps 入力。学習は 32×L20 — [arXiv 2503.12769](https://arxiv.org/html/2503.12769)
- **StreamBridge**（NeurIPS 2025、arXiv [2505.05467](https://arxiv.org/html/2505.05467)）【原論文確認】: 単一 A100-80G で遅延を測り、圧縮ありでは入力が MaxLen（8k/16k/32k）を超えても遅延がほぼ一定、圧縮なしでは 2048 フレームで OOM（Fig. 4）。遅延の具体的な数値は本文にない — [arXiv 2505.05467](https://arxiv.org/html/2505.05467)
- **LION-FS**（CVPR 2025、arXiv [2503.03663](https://arxiv.org/html/2503.03663)）【原論文確認】: 実時間の遅延や推論 fps の実測はなく、FLOPs だけ（Q3 参照）。Fast Path は VideoLLM-online の 4 倍の入力フレームレート（8 fps 対 2 fps）を扱う — [arXiv 2503.03663](https://arxiv.org/html/2503.03663)
- **VideoLLM-MoD**（NeurIPS 2024、arXiv [2408.16730](https://arxiv.org/html/2408.16730)）【原論文確認】: 推論 fps は報告なし。KV キャッシュが減り、同じくらいの推論速度でベースラインの約 1.7 倍長い動画を扱える（Fig. 4b） — [arXiv 2408.16730](https://arxiv.org/html/2408.16730)
- **StreamAgent**（arXiv [2508.01875](https://arxiv.org/html/2508.01875)）【原論文確認】: A800 で ReKV より 30% 以上速い（Fig. 6）。絶対値の遅延の数値はない — [arXiv 2508.01875](https://arxiv.org/html/2508.01875)
- **ColorTrigger**（CVPR 2026、arXiv [2603.22466](https://arxiv.org/html/2603.22466)）【原論文確認】: エンドツーエンドの fps の報告はない。トリガ判定（CLIP + QP）は Intel Xeon で 1 フレーム 275 ms（QP 単体は 5.5 ms）。MobileCLIP2-S0 版では iPhone 12 Pro Max でエンコード 1.5 ms/フレーム（参考値）。サンプリングは 1 fps、1 動画最大 128 フレーム（Sec. 6.2） — [arXiv 2603.22466](https://arxiv.org/html/2603.22466)

### Inferences
- 「X fps で動く」という主張は、(a) 入力 fps に対する処理時間（StreamMind）、(b) 平均スループット（VideoLLM-online）、(c) テキスト生成速度を基準にした実時間判定（StreamingVLM）、(d) 監視ループだけの速度（Em-Garde。応答生成は非同期で、ループに含めていないと読める）と、意味が違う。横に並べて比べる前に、どの処理が fps に含まれているかをそろえる必要がある。
- StreamMind の 100 fps は、毎フレームの処理が 56M の SSM ＋ 浅い 4 層のゲートだけで済むので成り立つ。LLM の呼び出し頻度を報告していないので、「イベントが多い動画で 100 fps を保てるか」は論文からは判断できない（推論）。
- 監視ループの fps と応答遅延を分けて報告している論文は少ない。両方を出せば差別化の材料になる（推論）。

### Gaps
- StreamMind の Fig. 6 の具体的な秒数、および 1 本の動画で LLM を何回呼んだかは、本文テキストからは取れなかった（図の中にしかない可能性）。
- LiveCC の遅延測定のハードウェア（0.16 秒 / H100 という記述の出典）は、HTML 版では確認できなかった。
- Flash-VStream（ICCV 2025 版）の遅延・VRAM の数値は未確認（CVF ページが 403）。
- V-Rex、ShallowStream、VideoScan、LiveStar は抄録しか読めておらず、測定条件（GPU、入力 fps、ベンチマーク）は未確認。

## Q2. トリガー（いつ重いモデルを動かすか）はどう決めているか。重いモデルはどのくらいの頻度で動くか

### Takeaway
決め方は 4 種類に分かれる。(1) 学習した二値ヘッド／ゲート（StreamMind、StreamBridge、ViSpeak、MMDuet、Dispider、ROMA）、(2) 特殊トークン／EOS の確率に閾値をかける方法（VideoLLM-online、LiveCC、StreamingVLM、LION-FS）、(3) 類似度や変化量に閾値をかける学習なしの方法（TimeChat-Online、ColorTrigger、Em-Garde、Dispider のシーン分割）、(4) 小さい計画モデルの判断（StreamAgent、Takusen）。重いモデルの呼び出し頻度を数値で出しているのは、MMDuet（応答ターン数）と ColorTrigger（RGB フレーム比率 8.1% / 34.3%）くらいで、ほとんどの論文は報告していない。

### Cited Findings

#### (1) 学習した二値ヘッド／ゲート
- **StreamMind**【原論文確認】: Cognition Gate が質問と知覚トークンから `</response>` / `</silence>` を出す。ゲートは LLM の浅い 4 層から初期化する（Sec. 2.4）。呼び出し頻度は報告なし — [arXiv 2503.06220](https://arxiv.org/html/2503.06220)
- **StreamBridge**【原論文確認】: 本体と切り離した活性化モデル（LLaVA-OV-0.5B ＋ LoRA、約 18 万サンプルで学習）が、毎フレームに足した活性化トークンの隠れ状態を二値スコアヘッドに入れる。閾値 α = 0.35（Sec. 5.3）。Algorithm 1 では、活性化モデルは毎フレーム呼ばれ、本体の Video-LLM は活性化が正のときだけ応答を生成する。活性化モデル側のフレームは 16 トークンにプーリングする。α が低いと応答が多すぎ、高いと少なすぎて、どちらも ET-Bench の F1 が下がる（Fig. 5、数値なし）。活性化モデルあり／なしの比較や、そのコストの測定はない — [arXiv 2505.05467](https://arxiv.org/html/2505.05467)
- **ViSpeak**【原論文確認】: 「話すかどうか」を予測する二値分類ヘッド（informative head）を LLM と一緒に学習し、閾値 0.35 を超えたら視覚指示に応答する（Sec. 4.1, 5.1）。各 1 秒の区切りに `<seg>` トークンを置き、そこで話し始められる。知覚と応答は別プロセスではなく、1 本のストリームの中で交互に進む — [arXiv 2503.12769](https://arxiv.org/html/2503.12769)
- **MMDuet**【原論文確認】: 各フレームの最後の視覚トークンの隠れ状態に、informative head と relevance head（線形の二値分類）をかける（Sec. 4.1）。Dense captioning では informative スコアを足し続け、合計が s = 2 に達したら応答してリセットする（Sec. 6.2）。MAGQA では informative と relevance の和が閾値 t を超えたら応答する。応答ターン数（重複除去前 / 後）は、t = 0.6 で 13.7 / 4.0、t = 0.3 で 27.0 / 7.6。5 倍に延ばした動画では 22.3 / 7.0 と 52.8 / 16.5（Table 2） — [arXiv 2411.17991](https://arxiv.org/html/2411.17991)
- **Dispider**【原論文確認】: 小さい LLM が、メモリ・質問・クリップ特徴・特殊トークン（⟨TODO⟩、⟨ANS⟩）を交互に並べた系列を処理し、⟨TODO⟩ の埋め込みにかけた二値ヘッドで「応答するか待つか」を決める（BCE で学習、Sec. 3.2）。判断には Reaction モジュールの生成トークンを使わない。応答が必要なら大きい LLM（Qwen2-7B）が非同期に答え、その間も映像処理は続く（Sec. 3.3）。特殊トークンを 3 つとも外すと TVG F1 が 36.1 から 20.1 に下がる（Table 5） — [arXiv 2501.03218](https://arxiv.org/html/2501.03218)
- **ROMA**【原論文確認】: LM ヘッドと並べて 2 層 MLP の speak head を置き、最後の K = 4 層の隠れ状態の重み付き和から、1 秒ごとに応答の要否の確率を出す。閾値はタスクごとに 0.2〜0.975 と大きく違う（App. A.3: PO 0.2、PA 0.5、REC/CRR 0.7、YouCook2 0.975 など）。K = 1 にすると Charades-STA R@0.5 が 44.3 から 32.4 に下がる（Table 2） — [arXiv 2601.10323](https://arxiv.org/html/2601.10323)
- **STRIDE**（arXiv [2603.27593](https://arxiv.org/abs/2603.27593)）【抄録のみ】: 活性化信号をスライディング窓の系列として扱い、軽量な masked diffusion モジュールで少しずつ直す。サイズ・速度・精度の数値は抄録にない — [arXiv 2603.27593](https://arxiv.org/abs/2603.27593)
- **StreamReady**（CVPR 2026、arXiv [2603.08620](https://arxiv.org/abs/2603.08620)）【抄録のみ】: 根拠を十分見たかを判断する軽量な readiness 機構と、早すぎ・遅すぎを非対称に罰する Answer Readiness Score。ゲートの構造や速度の記述は抄録にない — [arXiv 2603.08620](https://arxiv.org/abs/2603.08620)
- **EgoSpeak**（NAACL 2025 Findings、arXiv [2502.14892](https://arxiv.org/abs/2502.14892)）【抄録のみ】: 一人称ストリーミング動画で、発話を始めるタイミングを実時間で予測する。構造・fps の記載は抄録にない — [arXiv 2502.14892](https://arxiv.org/abs/2502.14892)

#### (2) 特殊トークン／EOS の確率
- **VideoLLM-online**【原論文確認】: EOS の確率が θ 以上ならスキップする。θ = 0.5〜0.8 が有効 — [arXiv 2406.11816](https://arxiv.org/html/2406.11816)
- **LiveCC**【原論文確認】: 無音のフレームでは省略記号トークン " …" を出す — [arXiv 2504.16030](https://arxiv.org/html/2504.16030)
- **StreamingVLM**【原論文確認】: 実況のない秒に "..." を入れて学習し、話すか黙るかを学ぶ — [arXiv 2510.09608](https://arxiv.org/html/2510.09608)
- **LION-FS**【原論文確認】: Fast Path（EgoVLPv2 8 fps ＋ SigLIP 2 fps、トークン集約ルータとトークン破棄ルータ）が応答（"Assistant:"）を予測したフレームだけをキーフレームとして、Slow Path（4 分割のグリッドトークン、Faster R-CNN で手と物体を囲んだボックストークン）で強化する（Sec. 3.3, App. B.1） — [arXiv 2503.03663](https://arxiv.org/html/2503.03663)

#### (3) 類似度・変化量の閾値（学習なしのものを含む）
- **TimeChat-Online**【原論文確認】: Differential Token Drop は、連続するフレームの同じ位置のトークンを比べ、特徴のコサイン類似度が τ_feat を超えたら冗長として落とす（Eq. 2）。τ_feat = 0.25 で約 85%、0.5 で約 45% 落ちる（Sec. 3.2.2。Sec. 4.1 には τ_feat = 0.7 という食い違う記述もある）。落とした割合の曲線の「谷」をシーン転換とみなし、そこを応答のトリガ時刻にする（hard drop ratio 60%、Sec. 3.4, 4.1）。トークンを落とした割合は、表と本文で 82.6% / 82.8% / 84.8% と揺れている — [arXiv 2504.17343](https://arxiv.org/html/2504.17343)
- **ColorTrigger**【原論文確認】: 毎フレーム、グレースケール（CIELAB の L）を 224×224 にして、凍結した CLIP ViT-B/16 で CLS 特徴を取る。因果的な窓 W = 30 フレームで親和度行列を作り、二次計画で今のフレームの重み s_t を出す（Eq. 1–3）。s_t ≥ θ（0.3）かつクレジット b_t ≥ 1 のときだけ RGB を取り込み、トークン化する（Eq. 6）。クレジットは C = 2、r ∈ {0.1, 0.4} で補充する（Eq. 4–5）。グレースケールのフレームは 64 トークン、RGB は 256 トークン。MLLM 自体は毎ステップ動く（トリガで変わるのは入力が RGB かグレースケールか）。RGB 比率は 8.1%（StreamingBench）、7.1%（OVO）、9.1%（Video-MME）、高い予算では 34.3% / 33.1% / 37.6%。目標比率を振ると 3.8%〜80.3% — [arXiv 2603.22466](https://arxiv.org/html/2603.22466)
- **Em-Garde**【原論文確認】: 質問が来たときに、Qwen2.5-VL-7B を元にした Proposal Parser（SFT ＋ GRPO）が、質問と直近 5 秒（1 fps）から視覚的な「提案」を作る。ストリーム中は、学習なしの埋め込みモデル Ops-MM-embedding-v1-2B が 2 秒（2 fps）の区間を埋め込み、提案と照合する。閾値は 0.04（Sec. 4.1.1）。スコアが跳ねたら MLLM の応答器が応答を生成し、妥当性を確認する。提案と応答の生成は「まれにしか実行されず、非同期にスケジュールできる」（Sec. 3.5）。呼び出し回数は報告していない — [arXiv 2603.19054](https://arxiv.org/html/2603.19054)
- **Dispider の知覚部**【原論文確認】: SigLIP 特徴のコサイン類似度の変化でシーン境界を見つけ、不均一なクリップに切る。均一な 16 フレームのクリップより MLVU 61.7 対 59.8、VideoMME 57.2 対 55.4、TVG F1 36.1 対 34.5（Table 4） — [arXiv 2501.03218](https://arxiv.org/html/2501.03218)
- **DeltaStreamer**（arXiv [2610.19849](https://arxiv.org/abs/2610.19849)）【抄録のみ】: 観察中は視覚的な変化を構造化メモリに記録し、質問が来たら planner がメモリ検索と対象フレームの再生を導く。重い計算を変化でゲートするかは抄録からは分からない。OVO-Bench 66.07%、StreamingBench 59.53% — [arXiv 2610.19849](https://arxiv.org/abs/2610.19849)

#### (4) 層・トークンの中での「重い計算をどこで省くか」（参考）
- **VideoLLM-MoD**【原論文確認】: 各ブロックの LayerExpert が視覚トークンの重要度を出し、フレームごとに上位 k 個だけ self-attention と FFN を通す。残りは残差接続で素通りさせる。保持率 r = 0.2、LayerExpert は 1 層おきに入れる。言語トークンは常に処理する（Sec. 3.2, 4.1） — [arXiv 2408.16730](https://arxiv.org/html/2408.16730)

### Inferences
- 学習した二値ヘッドの閾値は、データセットやタスクごとにかなり違う（ROMA で 0.2〜0.975、MMDuet の t で応答数が 2 倍）。つまり「応答頻度＝重いモデルの呼び出し頻度」は、閾値チューニングに強く依存する。Takusen は、この閾値依存（Threshold-Gated Discrepancy）を問題として挙げている【二次情報】（Q4 参照）。
- 二値ヘッドが LLM 本体の中にある設計（ViSpeak、MMDuet、ROMA、VideoLLM-online）では、毎フレーム（毎秒）本体の forward が走る。だから「応答しないフレームでも重いモデルは動いている」。ゲートを本体の外に出しているのは StreamMind（浅い 4 層）、StreamBridge（0.5B 別モデル）、Dispider（小 LLM）、Em-Garde（2B 埋め込み）、ColorTrigger（CLIP B/16）。計算を本当に省けるのは後者のグループ（推論）。
- 呼び出し頻度を報告しないので、「イベントが少ない動画では速いが多い動画では遅い」といった、データに依存するコストが見えない。自分たちの評価では、呼び出し回数／分を必ず出すべき（推論）。

### Gaps
- StreamMind・StreamBridge・Dispider・Em-Garde の「重いモデルが 1 本の動画で何回呼ばれたか」は報告されていない（本文で確認できず）。
- STRIDE・StreamReady・EgoSpeak のゲートの構造とコストは抄録しか読めていない。
- QueryStream（ICLR 2026）は手元の比較表で "Visual Change" 型に分類されているが、今回は原論文を確認していない。

## Q3. 「毎フレーム／毎秒処理する」ベースラインと、精度とコストの両方で比べているか

### Takeaway
精度とコストを同じ表で比べているのは、VideoLLM-online（Interleaved / Per-frame / LIVE を、精度・fps・メモリで比較）、VideoLLM-MoD（Full-computation・EarlyExit・LayerSkip と、精度・学習 FLOPs で比較）、ColorTrigger（全 RGB・グレースケールのみ・同じ比率の一様サンプリングと比較）、TimeChat-Online（全トークンと比較）、LION-FS（全フレーム強化とキーフレームだけの強化を FLOPs で比較）。イベントゲート型で最も派手な StreamMind は、他手法（VideoLLM-online / MoD）とは比べているが、「自分のゲートを外して毎フレーム LLM を呼ぶ」アブレーションのコスト比較は本文テキストからは確認できなかった。

### Cited Findings
- **VideoLLM-online**【原論文確認】: Per-frame streaming（毎フレーム応答を判断する素朴な方式）は 24.9G / 7.5 fps で、LM-PPL 3.34 / TimeDiff 2.52 / Fluency 37.7%。LIVE は 18.2G / 13.5 fps で 2.43 / 2.32 / 42.6%。Interleaved は 34.4G / 1.5 fps で 2.45 / 6.47 / 11.1%（Table 1a, 1d）。速さと精度の両方で LIVE が上回る — [arXiv 2406.11816](https://arxiv.org/html/2406.11816)
- **VideoLLM-MoD**【原論文確認】: Ego4D narration（Table 1）で、Full-computation は LM-PPL 2.40 / TimeDiff 2.05 / Fluency 45.3% / Correctness 49.0%、学習 48.29T FLOPs / 24 時間。MoD は 2.41 / 2.04 / 45.2% / 48.9%、30.74T / 14 時間（学習全体で約 42% の時間と約 30% のメモリ削減、学習 FLOPs は約 0.6 倍）。**EarlyExit（2.50 / 2.29 / 41.3% / 46.2%）と LayerSkip（2.52 / 2.24 / 42.0% / 46.5%）はどちらも精度が明らかに落ちる**。COIN でも MoD 63.4 / 92.8 / 49.7 / 49.8 / 53.3 に対し Full 63.1 / 92.7 / 49.1 / 49.8 / 54.1（Table 4）。コストの比較は主に学習時で、推論 fps は出していない — [arXiv 2408.16730](https://arxiv.org/html/2408.16730)
- **LION-FS**【原論文確認】: Ego-Exo4D の FLOPs（Table 6）。全フレームを強化する VideoLLM-online は 2 fps で 55.65T、強化なしで 8 fps にすると 59.49T。全フレーム強化の MoD* は 2 fps で 47.00T。LION-FS（8 fps、キーフレームだけ強化）は 21.53T。強化なしでは online 2 fps 15.45T、MoD* 2 fps 12.28T、LION-FS 8 fps 12.40T。精度（Table 1、Ego-Exo4D、ベースラインは再学習）: LION-FS は LL-PPL 2.04 / TimeDiff 0.74 / Fluency 36.5% / Correctness 48.2%、online† は 2.24 / 0.78 / 33.7% / 44.8%。Ego4D では TimeDiff が 2.15 と、online（2.04）より悪い — [arXiv 2503.03663](https://arxiv.org/html/2503.03663)
- **ColorTrigger**【原論文確認】: StreamingBench Real-Time（InternVL3.5-8B, Table 1）。全 RGB 77.20、グレースケールのみ 62.08（80.4%）、ColorTrigger は RGB 8.1% で 70.72（91.6%）、34.3% で 75.24（97.5%）。同じ RGB 比率の一様サンプリングと比べると、8.1% で 69.00 対 70.72、34.3% で 72.64 対 75.24（Table 4）。OVO-Bench は全 RGB 57.7、7.1% で 50.4、33.1% で 52.5。Video-MME は全 RGB 65.6、9.1% で 62.8、37.6% で 66.1。視覚トークンは全 RGB の 31.1%（8.1%）/ 50.7%（34.3%）（Table 5）。電力はセンサーの仕様からの見積もりだけ（グレースケールセンサー <2 mW、RGB ＋ ISP 182 mW、「最大約 90 倍」、ただし解像度が違う比較）で、実測ではない — [arXiv 2603.22466](https://arxiv.org/html/2603.22466)
- **TimeChat-Online**【原論文確認】: StreamingBench Real-Time は、全トークン 75.36、44.2% 削減で 75.28、82.6% 削減で 73.64（Table 1）。StreamingBench 全体は 58.11 から 56.56（82.6% 削減、App. Table 11）。OVO-Bench は全トークン 46.7、44.6% 削減で 47.6、84.8% 削減で 45.6（Table 2）。遅延は 3220 → 1820 ms（81.1% 削減）。Qwen2.5-VL-7B に学習なしで挿すと、Video-MME long が 50.4 から 56.1（84.6% 削減）に上がる（Table 3） — [arXiv 2504.17343](https://arxiv.org/html/2504.17343)
- **MMDuet**【原論文確認】: 1 例あたりの相対時間（Table 2）。LLaVA-OV-TC を 1.00 とすると、MMDuet は t = 0.6 で 1.90、t = 0.3 で 2.90（5 倍に延ばした動画では 1.04〜2.62）。応答を増やす（t を下げる）と、精度（MAGQA in-span score）も時間も増える。t = 0.3 で 3.13 / 2.93（LLaVA-OV-TC は 2.77 / 2.64）、t = 0.6 では 2.46 / 2.33 でベースラインより低い。論文自身が Limitations で「推論が遅い」と認めている。推論は V100 1 枚 — [arXiv 2411.17991](https://arxiv.org/html/2411.17991)
- **StreamMind**【原論文確認】: 比較相手は VideoLLM-online と MoD（10 fps を超えられない）で、自分のゲートを外した毎フレーム LLM 版との fps 比較は本文テキストにない — [arXiv 2503.06220](https://arxiv.org/html/2503.06220)
- **StreamBridge**【原論文確認】: 活性化モデルあり／なしのアブレーションは報告していない（Sec. 5 の範囲）。圧縮方式の比較（Truncation 68.88 / Round-Uniform 69.91 / Round-Decayed 71.30、OVO、Table 4）はある — [arXiv 2505.05467](https://arxiv.org/html/2505.05467)
- **Em-Garde**【原論文確認】: 毎フレームでトリガを判断する既存手法（MMDuet2）とは、遅延を定性的な図で比べるだけ（App. B.3, Fig. 6）。精度は StreamingBench PO 38.0（2 fps）/ 37.6（1 fps）で、MMDuet-2 34.6、StreamAgent 28.9、Dispider 25.3。OVO-Bench FAR 平均 F1 30.99（MMDuet-2 20.51）。ただし OVO-Bench の数値は著者独自のオンライン recall / precision の評価方法で、元のベンチマークの指標ではない — [arXiv 2603.19054](https://arxiv.org/html/2603.19054)

### Inferences
- 「早期終了・層スキップを単純に入れると精度が落ちる」ことは VideoLLM-MoD が直接示している（EarlyExit・LayerSkip が TimeDiff・Fluency ともに悪化）。そのため、層方向の省略より「どのトークン／どの時刻に計算を使うか」を選ぶ方向が主流になったと読める（推論）。
- 「同じ計算予算で一様にサンプリングした場合」と比べているのは ColorTrigger だけ。トリガの効果をきちんと示すには、この「予算をそろえた一様ベースライン」が必要で、他の論文では欠けている（推論）。
- TimeChat-Online や ColorTrigger の Video-MME のように、間引いた方が精度が上がる例もある。冗長なフレームがノイズになっている可能性がある（推論。論文の主張ではない）。

### Gaps
- StreamMind、Dispider、StreamBridge、Em-Garde には、「ゲートなしで毎フレーム（毎秒）重いモデルを呼ぶ」自分自身の版との、精度とコストを同条件でそろえた比較が見当たらない。
- 推論時の FLOPs・エネルギーを実測した論文は、V-Rex（抄録のみ）以外に見つからなかった。

## Q4. 小さいモデルが安い記述を書き、大きいモデルはたまにしか呼ばない手法はあるか

### Takeaway
「小さい判定器が毎フレーム監視し、大きいモデルは必要なときだけ」という二段構成は多い（StreamBridge 0.5B → 7B、Dispider 小 LLM → Qwen2-7B、Em-Garde 2B 埋め込み → 7B、ColorTrigger CLIP B/16 → 8B、StreamAgent 3B planner → 7B、Takusen SMM → LMM）。ただし、小さいモデルが毎フレーム「テキストの説明」を書き、大きいモデルがそのテキストを使ってたまに推論する、という構成を原論文で確認できたものはなかった。StreamAgent の「クリップをキャプションに圧縮するテキストメモリ」が最も近いが、キャプションを誰が書くかと、コスト削減の数値は確認できていない。

### Cited Findings
- **StreamAgent**【原論文確認】: 軽量な Qwen2.5-VL-3B が計画とツールの調整を担当し、7B が「精密なやりとり」を担当する（Sec. 4.1）。計画は Reactive（h = 0）、Proactive（h = δ）、Speculative（h = Δ）の 3 視点で候補を作り、同じエージェントが LLM-as-a-judge で選ぶ。テキストメモリは m_t = U(m_{t−1}, C_t) で、クリップをキャプションに圧縮してメモリコストを一定に保つ（Eq. 1）。KV キャッシュは閾値を超えたら CPU に退避し、層ごとに注意スコア上位を呼び戻す（α = 3）。速度は ReKV より 30% 以上速い（A800、Fig. 6）。精度は OVO-Bench 49.4（Dispider 41.8）、StreamingBench 57.02（Dispider 53.12）、Video-MME 62.9 — [arXiv 2508.01875](https://arxiv.org/html/2508.01875)
- **Takusen**（"Asynchronous Temporal Modeling with Two-Agent Framework for Streaming Dense Video Captioning"、CVPR 2026、arXiv ID 未確認）【二次情報】: 小さい多モーダルモデル（SMM）が「Oracle」として疎な入力を高速に処理してイベント境界を見つけ、大きいモデル（LMM）が「Listener」として密な入力からキャプションを生成する。2 つは非同期に動く。Oracle が予測した境界に加えて、一定間隔の固定デコード点も入れる。こうして閾値依存（Threshold-Gated Discrepancy）をなくすと主張する。ActivityNet Captions と YouCook2 で SOTA を主張。呼び出し頻度・速度・数値は確認できていない — [chatpaper](https://chatpaper.com/paper/292846)
- **StreamBridge**【原論文確認】: 0.5B の活性化モデルは判定だけで、説明文は書かない。本体（Qwen2-VL-7B など）は活性化したときだけ生成する。3 つ（活性化モデル、フレームエンコーダ、本体 LLM）は並列スレッドで動かせる（Sec. 3.2.3） — [arXiv 2505.05467](https://arxiv.org/html/2505.05467)
- **Dispider**【原論文確認】: 判断用の小さい LLM と、応答用の Qwen2-7B を分け、応答生成を映像処理から非同期に切り離す（Sec. 3.3）。判断モデルのサイズは手元の比較表では 1.5B（本文で未確認）。速度の測定はない — [arXiv 2501.03218](https://arxiv.org/html/2501.03218)
- **Em-Garde**【原論文確認】: 重い意味理解（7B の Parser）は質問が来たときに 1 回だけ。毎フレームの処理は 2B の埋め込みの照合だけ。応答器は、スコアが跳ねたときだけ動く。監視ループは約 13 fps（A100） — [arXiv 2603.19054](https://arxiv.org/html/2603.19054)
- **ColorTrigger**【原論文確認】: 毎フレームの判定は CLIP ViT-B/16 ＋ 二次計画。手元の端末（スマートグラス）とサーバに分けた構成を想定し、トリガと VLM はサーバかクラウドで動かす — [arXiv 2603.22466](https://arxiv.org/html/2603.22466)
- **DeltaStreamer**【抄録のみ】: 変化を構造化メモリに記録し、質問時に planner が検索・再生を指示する。小／大モデルの分担は抄録には書かれていない — [arXiv 2610.19849](https://arxiv.org/abs/2610.19849)
- 参考【二次情報】: ストリーミングではないが、TikTok の動画品質分類で、軽量モデルで先にふるい、通ったものだけ MLLM に送る COEF-VQ（arXiv 2412.10435）がある — [arXiv 2412.10435](https://arxiv.org/html/2412.10435v2)

### Inferences
- 「小モデルが記述を書き、大モデルはたまに」という構成は、ストリーミング動画 LLM の主流ではまだ少なく、検証された速度・精度の数値もない。この組み合わせ（安い記述の常時生成 ＋ 重いモデルの低頻度呼び出し ＋ 呼び出し頻度とコストの明示的な報告）は、研究の余地として主張しやすい（推論）。
- 二段構成の多くは、小さいモデルの出力が「二値判定」か「埋め込みスコア」で、テキストではない。テキストにすると大きいモデルの入力が安くなる一方、細部が落ちる。ColorTrigger の結果（グレースケールのみでは全 RGB の 80.4%、8.1% だけ RGB にすると 91.6%）は、「安い表現を常時 ＋ 高価な表現をたまに」の効果の目安として使える（推論）。

### Gaps
- Takusen の arXiv ID、呼び出し頻度、速度、数値は未確認（chatpaper 経由の情報だけ）。
- StreamAgent のテキストメモリのキャプションを 3B と 7B のどちらが書くのか、キャプション生成のコストは、要約からは確認できなかった。
- 「小モデルのキャプション ＋ 大モデル LLM の推論」を、実時間ストリーミングで fps や呼び出し頻度とともに評価した論文は、今回の検索範囲（検索 4 回、全文取得 約 20 本）では見つからなかった。見落としの可能性はある。
