# ストリーミング動画LLMの効率化（KVキャッシュ管理・視覚トークン圧縮・フレーム削減・メモリ検索）とリアルタイム性の測定

- 作成: 2026-11-19（AI が調査）
- 方法: arXiv の HTML 全文（一部 PDF）を直接取得し、効率と精度の記述を本文・表から抜き出した。数値の横に「（原論文 §/Table）」とあるものは原論文の本文で確認したもの。
- 注意: arXiv HTML では数式の中の数値（例: 「15.7×」）が欠けることがある。その場合はアブストラクトで補った。読めなかった数値は Gaps に書いた。
- 「二次情報」と書いたものは、ローカルの比較表 [2026-11-02-streaming-model-benchmark-comparison.md](../../2026-11-02-streaming-model-benchmark-comparison.md) や他論文による再評価から取ったもの。

## 1. リアルタイムで処理が追いつくことを数値で示した手法はどれか（数値とハードウェア）

### Takeaway
「入力 fps 以上で処理できる」を直接示したのは VideoLLM-online（A100 で 10 FPS 超、20 GB 未満）、StreamMind（A100 で 100 fps）、StreamingVLM（H100 で 8 FPS、3 時間以上安定）、VideoScan（RTX 4090 で 6 FPS）、StreamForest（A100 で 9.9 FPS）。KV 系の学習なし手法（ReKV、InfiniPot-V、StreamingTOM、LiveVLM、HERMES、ShallowStream など）は、主に「フレーム数が増えてもピークメモリと TTFT が一定」で実時間性を主張している。入力は 0.5〜1 fps が多く、実時間と言っても入力 fps 自体が低い点に注意。

### Cited Findings

**フレームごとの対話（毎フレーム LLM を回す系）**
- **VideoLLM-online**（CVPR 2024, arXiv 2406.11816）: Ego4D narration の 5 分ストリーム（2 FPS で約 600 フレーム）で、単一 A100 上でメモリ 20 GB 未満、平均 10 FPS 超（Table 1(d)）。推論は 10 FPS にしても目立った劣化は見られなかったと記述 — [arXiv](https://arxiv.org/abs/2406.11816)
- **VideoLLM-MoD**（NeurIPS 2024, arXiv 2408.16730）: 各層で視覚トークンの多く（例 80%）の計算を飛ばす。学習全体で約 42% の時間、約 30% のメモリを節約（アブストラクト）。推論の fps は本文から数値で確認できなかった — [arXiv](https://arxiv.org/abs/2408.16730)
- **StreamMind**（ICCV 2025, arXiv 2503.06220）: 単一 A100 で 100 fps の処理（アブストラクト）。A100・H100 で、1 秒ぶんの動画の実処理時間を入力 5〜100 FPS で測り、VideoLLM-online と VideoLLM-MoD は 10 FPS を超えると追いつかない、と報告（§3.4）— [arXiv](https://arxiv.org/abs/2503.06220)
- **StreamForest**（NeurIPS 2025 Spotlight, arXiv 2509.24871）: 600 秒の動画を 1 FPS で入れ、各フレームに 1 トークンだけ出させた設定で平均 9.9 FPS。同じ条件の VideoLLM-online は 12.3 FPS（Appendix H）。500 フレームの処理時間は合計 6.784 秒で、内訳は視覚エンコード 5.218 秒（約 95 FPS）、メモリ更新 0.172 秒、LLM 推論 1.394 秒。視覚トークン上限は 8K で、メモリは約 17 GB で一定（Table 6）— [arXiv](https://arxiv.org/abs/2509.24871)

**長時間の連続処理（スライディング窓・KV 再利用）**
- **StreamingVLM**（ICLR 2026, arXiv 2510.09608）: 単一 NVIDIA H100 で最大 8 FPS の実況を 3 時間以上安定して続けられる。トークンあたり遅延と動画長の関係（Figure 7）では、全注意は OOM、重なりなしスライディング窓は実時間の閾値（10 トークン/秒 = 0.1 秒/トークン）を超えて跳ね上がり、StreamingVLM は低く安定 — [arXiv](https://arxiv.org/abs/2510.09608)

**KV キャッシュの検索・圧縮（学習なしが多い）**
- **ReKV**（ICLR 2025, arXiv 2503.00540）: 1 時間・1080P の RVS-Ego 動画（0.5 FPS で 1,800 フレーム）に 100 問を散らした条件（質問 64 トークン、回答 128 トークンに固定）で測定。LLaVA-OV-7B: エンコード 11 FPS、遅延 3.3 秒（内部検索、質問入力から回答完了まで）、ピーク GPU 38 GB、CPU に退避する KV は 18.8 GB/時間。外部検索は 5.8 秒・55 GB。一様サンプリングは 2.9 秒・21 GB。Flash-VStream-7B は 14 FPS・2.4 秒・20 GB。LLaVA-OV-0.5B はエンコード 17 FPS、KV 4.0 GB/時間（Table 5、§4）。図 1(b) は H800 で、フレームが増えても遅延・メモリが安定し OOM しないと示す — [arXiv](https://arxiv.org/abs/2503.00540)
- **InfiniPot-V**（NeurIPS 2025, arXiv 2506.15745）:
  - Jetson AGX Orin、Qwen-2.5-VL-3B、10 分の StreamingBench 動画（0.2〜1 FPS）: ピークメモリは 9.2〜10.7 GB でほぼ一定。Full KV は 13.8 GB から 39.0 GB へ線形に増え、500 秒時点で 3.6 倍の削減。prefill 速度は 6.3〜6.4 FPS で安定（Full KV は 4.1 FPS まで低下）。生成スループットは 1.2 から 9.1 トークン/秒（§4.4, Table 6）
  - A100-80GB: 文脈 5K→100K で、メモリ制約のない方式はピーク 21.29→79.38 GB、TTFT 0.98→3.27 秒。InfiniPot-V は 20.93→22.85 GB、TTFT 1.08→1.20 秒（Table A4）
  - 1 時間動画・0.5 fps・LLaVA-OV-7B: エンコード 76.3 ms/フレーム、GPU 27.8 GB、CPU 退避なし。ReKV は 285.7 ms/フレーム、37.5 GB＋18.8 GB/時間（Table 3）
  - [arXiv](https://arxiv.org/abs/2506.15745)
- **StreamMem**（arXiv 2508.15717。ローカル比較表には CVPR 2026 Workshop とのメモがあるが未確認）: 全実験が A100 1 枚で実行可能。LLaVA-OV では GPU メモリを 24 GB 未満（LiveVLM の設定に合わせる）、Qwen2-VL 系では 28 GB 未満（InfiniPot-V に合わせる）に制約して評価（Appendix A）。遅延の数値表は本文から抜けなかった — [arXiv](https://arxiv.org/abs/2508.15717)
- **LiveVLM**（DAC 2026, arXiv 2505.15269）: RTX 4090D（24 GB）上で測定。256 フレームでピーク GPU メモリが Dispider より 3.02 倍、ReKV より 1.19 倍小さく、応答遅延は ReKV より 1.73 倍速い。フレームが増えると Dispider のメモリと遅延は急増するが、ReKV と LiveVLM は安定（§5.3, Fig. 8）— [arXiv](https://arxiv.org/abs/2505.15269)
- **StreamingTOM**（CVPR 2026, arXiv 2510.18269）:
  - KV 圧縮率 15.7 倍。LiveVLM と比べてピークメモリ 1.2 倍小さく、TTFT 2 倍速い（アブストラクト）
  - A6000（48 GB）、FP16、バッチ 8: 16→512 フレームで GPU メモリ 16.0→16.7 GB、TTFT 0.17→0.30 秒。ストリーミング 0.2 fps / 0.5 fps で 16.9 / 18.4 GB、TTFT 0.31 / 0.36 秒。スループットは約 20 トークン/秒で安定
  - CTR で prefill が 337.8 ms から 92.8 ms に（3.6 倍）、クエリの TTFT は 0.20 秒。OQM の追加コストは KV 保存 7.3 ms、検索 6.9 ms、4bit の再構成 28.7 ms（64 フレーム、バッチ 8、1 フレーム 50 トークン）
  - 1 時間ぶんの KV を 18.8 GB から 1.2 GB に削減（§4.3）
  - [arXiv](https://arxiv.org/abs/2510.18269)
- **HERMES**（ACL 2026, arXiv 2601.14724）: LLaVA-OV-7B、単一 A800（80 GB）で、入力フレームが増えても TTFT 30 ms 未満、GPU メモリは一定で OOM の心配がない（Figure 1 右）。従来の学習なし SOTA より TTFT が 10 倍速い（アブストラクト・§1）。質問が来たときに追加計算をしない設計 — [arXiv](https://arxiv.org/abs/2601.14724)
- **ShallowStream**（arXiv 2609.02780）: RTX 5090、Qwen3-VL-8B、OVO-Bench Backward の長い動画 5 本を 1 FPS で測定。64→1,024 フレームでピーク割当は約 18 GiB でほぼ一定（LC をオフにすると 21.76 GiB まで増える）。per-frame prefill を最大 52.1 倍、20 秒間隔の end-to-end 遅延を最大 15.3 倍削減（HTML 版本文）— [arXiv](https://arxiv.org/abs/2609.02780)。ただしアブストラクトは「10 秒の end-to-end 遅延を最大 11.9 倍」と書いており、版によって値が違う（[arXiv abs](https://arxiv.org/abs/2609.02780)）
- **ProtoKV**（ICML 2026, arXiv 2606.26762）: RVS-Ego で、精度は同程度のまま、クエリ時の TTFT と end-to-end 遅延を 26% 削減。Qwen2.5-VL-7B・RTX 5090 で、ストリーム取り込み中の 1 フレームあたり更新コストも測っている（§C.3。具体値は HTML の数式部分が欠けて読めなかった）— [arXiv](https://arxiv.org/abs/2606.26762)
- **StreamAgent**（arXiv 2508.01875）: Qwen2.5-VL-7B・A800（80 GB）で、streaming KV-cache は ReKV より最大 30% 低遅延。GPU メモリはフレームサンプリングと同程度（Figure 6）— [arXiv](https://arxiv.org/abs/2508.01875)

**視覚トークン削減・メモリ型**
- **VideoScan**（arXiv 2503.09387）: 1 フレーム 1 トークン。RTX 4090 などの民生 GPU で 6 FPS の serving。LLaVA-Video 比で最大約 5 倍、従来の効率的ストリーミング手法比で 1.29 倍速い。GPU メモリは動画長によらず約 18 GB で一定（アブストラクト）。遅延と VRAM は A100 1 枚で測定 — [arXiv](https://arxiv.org/abs/2503.09387)
- **Flash-VStream（ICCV 2025 版）**（arXiv 2506.23825）: 「1 秒以内に質問へ応答できる」ことを実時間の定義にしている。応答遅延は質問入力から回答の最初のトークンまでの wall time で、単一 A100（BF16, FlashAttention-2）で測定。Kangaroo、Qwen2-VL、LongVA、LongVILA は 12k トークンを大きく超える入力が必要なため遅延が 1 秒を超える、と報告（§4, Fig. 2/6）— [arXiv](https://arxiv.org/abs/2506.23825)
- **Flash-VStream（2024 版）**（arXiv 2406.08085）: VRAM を A100 で比較（1000 フレーム入力など）— [arXiv](https://arxiv.org/abs/2406.08085)。他論文による測定では、Flash-VStream-7B は 0.5 FPS で 14 FPS・遅延 2.4 秒・20 GB。メモリは 681 トークンと小さい — [ReKV Table 5](https://arxiv.org/abs/2503.00540)（二次情報）
- **TimeChat-Online**（ACM MM 2025, arXiv 2504.17343）: DTD で動画トークンを 82.8% 削減し、応答遅延を 1.76 倍短縮。推論は 1 FPS で約 85% のトークンを捨て、直近 6K トークンを FIFO メモリに保持する。応答の遅れは最大 2 秒（§4.1）— [arXiv](https://arxiv.org/abs/2504.17343)
- **StreamBridge**（NeurIPS 2025, arXiv 2505.05467）: 単一 A100-80G で、最大入力長 8k / 16k / 32k ごとに推論遅延を測定。入力トークンが最大長を超えても、圧縮ありは遅延がほぼ一定。圧縮なしは急増（§4, Figure 4/5。数値は図のみ）— [arXiv](https://arxiv.org/abs/2505.05467)
- **STC**（CVPR 2026, arXiv 2512.00891）: ReKV 上で精度の 99% を保ったまま、ViT エンコード遅延を 24.5%、LLM prefill 遅延を 45.3% 削減（アブストラクト）。主表では LiveCC＋STC-Cacher の遅延列が 181.2→126.84（−30.0%）、StreamForest 等でも同様に削減（単位は表見出しが取れず未確認）— [arXiv](https://arxiv.org/abs/2512.00891)
- **SimpleStream**（arXiv 2604.02317）: 直近 4 フレームだけを Qwen2.5-VL-7B に入れる SimpleStream-4f は、観測 16 / 64 / 256 フレームでの TTFT が多くの既存ストリーミング手法より短い。一貫してより速いのは HERMES だけ（§4.4, Table 3）— [arXiv](https://arxiv.org/abs/2604.02317)
- **Foresight**（arXiv 2610.03123）: joint F1 を real-time factor（動画 1 秒あたりの計算時間）に対してプロット（Figure 1 右）。GH200 4 基で実験 — [arXiv](https://arxiv.org/abs/2610.03123)
- **OneStreamer**（arXiv 2610.01762）: 360 秒の StreamingBench 動画・H200 1 基で、メモリ更新は平均 0.636 秒/回（1 秒ごとの入力より短い）— [ローカル比較表の記載](../../2026-11-02-streaming-model-benchmark-comparison.md)（二次情報。この調査では原論文を再確認していない）

### Inferences
- 「リアルタイム」の定義は論文ごとにばらばらで、少なくとも 4 種類ある。(a) 処理 FPS ≥ 入力 FPS（VideoLLM-online、StreamMind、StreamingVLM、VideoScan、StreamForest）、(b) 応答が 1 秒以内（Flash-VStream）、(c) トークン生成が 10 トークン/秒以上（StreamingVLM）、(d) フレーム数が増えても TTFT とメモリが一定（ReKV、InfiniPot-V、StreamingTOM、LiveVLM、HERMES、ShallowStream）。real-time factor を直接報告したのは、今回確認した範囲では Foresight くらい。
- KV 系の学習なし手法は、0.5 fps（ReKV の流儀）または 1 fps の入力で測ることがほとんど。「入力の速さに処理が追いつくか」より「遅延とメモリが伸びないか」を示している。
- ハードウェアもそろっていない（A100、H100、H800、A800、A6000、4090D、RTX 5090、Jetson Orin、GH200）。横に並べて比べるには、ReKV の 1 時間・0.5 FPS・100 問プロトコル（ReKV、InfiniPot-V、StreamingTOM が採用）が事実上の共通基準になっている。

### Gaps
- LiveVLM のアブストラクトにある倍率（同じデバイスで処理できるフレーム数の倍率、256 フレーム時の速度向上の倍率）は、アブストラクトの取得に失敗して確認できなかった。本文で確認できたのは 3.02 倍 / 1.19 倍 / 1.73 倍だけ。
- ProtoKV の 1 フレームあたり更新コスト、SimpleStream の TTFT 表、StreamBridge の遅延値、Foresight の real-time factor の値、StreamKV（AAAI 2026, arXiv 2511.07278）の Figure 1 のメモリ・遅延値、DSCache（arXiv 2605.01858）の Appendix E の遅延値は、HTML で数式・図になっていて数値を取り出せなかった。
- Dispider（CVPR 2025）、VideoChat-Online（CVPR 2025）、VideoStreaming（NeurIPS 2024, arXiv 2405.16009）、LongVU（arXiv 2410.17434）は、本文から具体的な遅延・fps の数値を見つけられなかった（VideoStreaming と LongVU はそもそもオフラインの長尺動画評価が中心）。

## 2. 動画が長くなってもメモリが増えないように、どう抑えているか（KV の削除・圧縮・検索、スライディング窓、トークン統合、冗長部分の削除）

### Takeaway
手法は 5 系統に分かれる。(1) 固定予算で KV を削除・圧縮（InfiniPot-V、StreamMem、LiveVLM、HERMES、StreamingVLM）、(2) KV を CPU などに退避して質問時に検索（ReKV、StreamKV、StreamingTOM の 4bit メモリ）、(3) LLM に入れる前に視覚トークンを削る（TimeChat-Online、StreamingTOM の CTR、STC、VideoScan、LongVU）、(4) 固定サイズのメモリ構造に要約する（Flash-VStream、StreamForest、VideoStreaming、VideoChat-Online、StreamBridge）、(5) 浅い層だけで索引を作り、質問時に深い層で処理する（ShallowStream）。

### Cited Findings
- **ReKV**: 動画は sliding-window attention で逐次エンコードする。KV はすべて CPU に退避し、質問時に関連フレームの KV だけを GPU に戻す。内部検索はフレーム内の key 平均と質問の query の類似度で行う。動画エンコードと QA は別プロセス — [arXiv](https://arxiv.org/abs/2503.00540)。KV の量は LLaVA-OV-7B・0.5 FPS で 1 時間 18.8 GB（Appendix A.3）なので、GPU 側は一定でも CPU 側は線形に増える
- **InfiniPot-V**: メモリ制約付きで KV を連続的に圧縮する、学習なし・質問に依存しない方式。TaR（時間軸の冗長性）と VaN（value のノルム）でトークンを選び、予算内に収める。CPU 退避なし（Table 3 で CPU=0）— [arXiv](https://arxiv.org/abs/2506.15745)
- **StreamMem**: 質問に依存しない KV メモリ。汎用のプロキシ質問への注意スコアで KV を選んで統合し、入力フレームを類似度でフィルタする（§4.1–4.3）。KV サイズ 6K / 12K / 24K で評価 — [arXiv](https://arxiv.org/abs/2508.15717)
- **LiveVLM**: Vision Sink Bucketing（視覚同士の注意スコアで、文脈の網羅性を最大化するように冗長な KV を削る）と、Position-agnostic KV Retrieval（位置埋め込みを切り離して key の類似度を高め、ページ単位で検索）を組み合わせる。学習なし・質問に依存しない — [arXiv](https://arxiv.org/abs/2505.15269)
- **StreamingTOM**: LLM の前段で Causal Temporal Reduction（隣のフレームとの変化と顕著性で 1 フレームあたり固定数のトークンを選ぶ）、後段で Online Quantized Memory（4bit で保存し、必要なグループだけ検索・逆量子化）。アクティブな KV がストリーム長によらず一定 — [arXiv](https://arxiv.org/abs/2510.18269)
- **HERMES**: 層ごとの注意の好みを調べ、KV キャッシュを階層的なメモリとみなす。浅い層・中間層・深い層で保持の仕方を変える。トークン数は一様サンプリングより最大 68% 少ない — [arXiv](https://arxiv.org/abs/2601.14724)
- **StreamingVLM**: 注意シンク、直近の視覚トークンの短い窓、直近のテキストトークンの長い窓の KV を再利用し、RoPE の位置 ID を連続にして無限長でも安定させる。学習は重なりのある短いチャンクに全注意をかける SFT で、推論時の形にそろえる — [arXiv](https://arxiv.org/abs/2510.09608)
- **StreamKV**（AAAI 2026, arXiv 2511.07278）: 動画を意味のまとまりで動的に区切り（従来は均等分割）、区切りごとに KV を検索・圧縮する。層ごとに検索を変える。ReKV と同じく 0.5 FPS・局所窓 15K で評価 — [arXiv](https://arxiv.org/abs/2511.07278)
- **ShallowStream**: ストリーム処理は浅い層の prefill だけにして索引を作り、質問が来たら選んだ履歴と直近文脈だけを全層で prefill する（多様性を考慮した検索つき）— [arXiv](https://arxiv.org/abs/2609.02780)
- **TimeChat-Online**: Differential Token Dropping（DTD）。隣のフレームとの差が小さいパッチトークンを、質問を使わずに捨てる。新しく届いたフレームの冗長性だけを計算する — [arXiv](https://arxiv.org/abs/2504.17343)
- **STC**: ストリーミング向けの階層的トークン圧縮。ViT エンコード側のキャッシュ（STC-Cacher）と LLM 側の削減で、ReKV、LiveCC、StreamForest などに後付けできる — [arXiv](https://arxiv.org/abs/2512.00891)
- **VideoScan**: 1 フレームを 1 つの「意味キャリア」トークンに圧縮して KV に保持する — [arXiv](https://arxiv.org/abs/2503.09387)
- **LongVU**（arXiv 2410.17434）: DINOv2 特徴の類似度で冗長なフレームを削り、1 フレームあたり平均 2 トークン程度まで適応的に減らす。1 時間の動画（1fps）を 8k 文脈に収める。オフライン手法 — [arXiv](https://arxiv.org/abs/2410.17434)
- **Flash-VStream（2025）**: 固定サイズの Flash Memory。低容量の文脈メモリ（CSM、圧縮した低解像度の特徴マップ）と高容量の補強メモリ（DAM、情報密度の分布に基づいて詳細を検索）からなる — [arXiv](https://arxiv.org/abs/2506.23825)
- **StreamForest**: Persistent Event Memory Forest。イベント境界で区切った区間を木構造にまとめ、視覚トークン数に厳密な上限（既定 8K）を設ける — [arXiv](https://arxiv.org/abs/2509.24871)
- **VideoStreaming**（NeurIPS 2024, arXiv 2405.16009）: 小さな LM（Phi-2）でクリップを要約トークンに逐次エンコードし、記憶を次へ引き継ぐ。全クリップの記憶を保存しておき、質問に関連する一定数だけを選ぶ（Adaptive Memory Selection）— [arXiv](https://arxiv.org/abs/2405.16009)
- **VideoChat-Online**（CVPR 2025, arXiv 2501.00584）: 1 / 2 / 8 FPS の多段メモリバンク（256 トークン×2 フレーム、64 トークン×2 フレーム、16 トークン×12 フレーム。オンライン評価では計 832 トークン）— [arXiv](https://arxiv.org/abs/2501.00584)
- **StreamBridge**: メモリバッファに round-decayed 圧縮を組み合わせる。最大入力長を超えたら、古い会話ラウンドから順に強く圧縮する — [arXiv](https://arxiv.org/abs/2505.05467)
- **VideoLLM-MoD**: 層ごとに視覚トークンの多くの計算を飛ばす（Mixture-of-Depths）— [arXiv](https://arxiv.org/abs/2408.16730)
- **Foresight**: サンプリング fps を 1 から 8 に動的に上げ下げし、計画に応じて KV を圧縮する（例: シュートの場面で 8 fps に上げ、ゴール後に 1 fps へ戻して KV を減らす）— [arXiv](https://arxiv.org/abs/2610.03123)

### Inferences
- 「GPU メモリが一定」と「総メモリが一定」は違う。ReKV と StreamKV は CPU 側の KV が線形に増える（18.8 GB/時間）。InfiniPot-V、LiveVLM、HERMES、StreamingVLM は総量が上限付き。StreamingTOM は 4bit 化でその中間（1 時間 1.2 GB）。
- 質問に依存しない（query-agnostic）圧縮を明示した手法が多い（InfiniPot-V、StreamMem、LiveVLM、TimeChat-Online）。ストリーミングでは質問が後から来るためで、この点はストリーミング固有の設計上の制約になっている。

### Gaps
- DSCache（arXiv 2605.01858）、WeaveTime（CVPR 2026）、TaYS などの KV 系手法の詳しい仕組みは、今回の調査範囲では確認しきれなかった。

## 3. 効率化と引き換えに、精度はどれだけ下がるか・上がるか（OVO-Bench / StreamingBench / RVS など）

### Takeaway
多くの手法は、Full KV や一様サンプリングと比べて精度を「ほぼ保つか、むしろ上げる」と報告している。これは比較の基準が「同じ予算の一様サンプリング」であることが多いため。精度が明確に下がる例は、ReKV（CPU 退避あり）と比べたときの InfiniPot-V（RVS-Ego 60.1→57.9）や、STC（LiveCC の OVO 59.7→57.3）など、強い基準と比べたとき。

### Cited Findings
- **ReKV**: RVS-Ego は一様サンプリング 56.2 → 内部検索 63.7、RVS-Movie は 43.0 → 54.4。その代わり遅延は 2.9 秒→3.3 秒、GPU は 21 GB→38 GB に増える（Table 5）— [arXiv](https://arxiv.org/abs/2503.00540)
- **InfiniPot-V**: Qwen2.5-VL-7B で、一様選択と比べて OVO 平均 51.7→53.6、StreamingBench 75.2→76.4（Table 4）。RVS は ReKV（CPU 退避あり）の 60.1 / 53.4 より低い 57.9 / 51.4。ただし退避なしの ReKV（55.8 / 50.8）よりは高い（Table 3）— [arXiv](https://arxiv.org/abs/2506.15745)
- **StreamMem**: MLVU（Qwen2-VL-7B）で、Full KV 50K の 65.9 に対し、KV 6K で 65.9、24K で 66.3（Table 3）。RVS は 57.6 / 52.7（LLaVA-OV-7B）— [arXiv](https://arxiv.org/abs/2508.15717)
- **StreamingTOM**: LLaVA-OV-7B の LongVideoBench で 32 フレームの 56.4 に対し 56.3（0.5 FPS）。Qwen2.5-VL-7B の VideoMME では 32 フレームで 61.3→58.9（保持率 96.1%）、0.5 FPS では 63.0（102.8%）。オフライン平均 63.8%、RVS 55.8% / 3.7 — [arXiv](https://arxiv.org/abs/2510.18269)
- **TimeChat-Online**: StreamingBench で 82.8% のトークンを削っても性能の 98% を維持（アブストラクト）。SFT なしの Qwen2.5VL-7B では StreamingBench 73.7（約 22K トークン/動画）から、44.1% 削減時に VisionZip 72.3、特徴レベルの削除 73.0（保持率 99.1%）— [arXiv](https://arxiv.org/abs/2504.17343)
- **StreamForest**: 視覚トークンを 1024 に絞っても、8 つのベンチマークで既定設定の平均精度の 96.8% を保つ。StreamingBench 77.3%、OVBench 60.5%、OVO-Bench 55.6% — [arXiv](https://arxiv.org/abs/2509.24871)
- **STC**: ReKV 上で精度の 99% を保持（アブストラクト）。LiveCC＋STC-Cacher では OVO の Overall が 59.7→57.3（主表）— [arXiv](https://arxiv.org/abs/2512.00891)
- **HERMES**: トークン数を最大 68% 減らしても、全ベンチマークで同等以上の精度。ストリーミングデータセットでは最大 11.4% 向上 — [arXiv](https://arxiv.org/abs/2601.14724)。ShallowStream の表では、LLaVA-OV-7B 上で ReKV（0.5 fps）の平均 50.8 に対し HERMES は 58.1 — [ShallowStream](https://arxiv.org/abs/2609.02780)（二次情報）
- **ShallowStream**: 学習なしで、強い既存手法より平均スコアが約 1.7 ポイント高い — [arXiv](https://arxiv.org/abs/2609.02780)
- **StreamingVLM**: VQA の SFT なしで、Qwen2.5-VL-7B と比べて LongVideoBench 54.70→59.00、OVO-Bench Real-Time 56.00→61.96、Video-MME（字幕なし）65.10→65.10。Inf-Streams-Eval では GPT-4o mini に対する勝率 66.18% — [arXiv](https://arxiv.org/abs/2510.09608)
- **ProtoKV**: 質問が遅れて来る設定（long-delay）で、同じ予算のトークン保持型手法より最大 12.5 ポイント高く、遅れが大きいほど差が広がる — [arXiv](https://arxiv.org/abs/2606.26762)
- **DSCache**: Streaming Video QA で既存手法より平均 2.5% 高い — [arXiv](https://arxiv.org/abs/2605.01858)
- **Foresight**: 凍結した Qwen3-VL-8B に対し、StreamingBench で +6.7、OVO-Bench で +15.4 — [arXiv](https://arxiv.org/abs/2610.03123)
- **VideoScan**: 精度は「competitive」（アブストラクト）。ローカル比較表では RVS-Ego 60.9 / RVS-Movie 54.1 — [arXiv](https://arxiv.org/abs/2503.09387)、[ローカル表](../../2026-11-02-streaming-model-benchmark-comparison.md)（二次情報）
- **SimpleStream**（基準として重要）: 直近 4 フレームだけで OVO-Bench 平均 67.7%、StreamingBench 80.59% — [arXiv](https://arxiv.org/abs/2604.02317)
- **KV 系の位置づけ（二次情報）**: ローカル比較表では、KV キャッシュ系（HERMES、InfiniPot-V など）の StreamingBench Real-Time は 76〜81 程度で、テキスト系や「窓のみ」系の上位より低い — [ローカル表](../../2026-11-02-streaming-model-benchmark-comparison.md)

### Inferences
- 効率化手法の精度は、比べる基準によって評価が逆になる。「同じ予算の一様サンプリング」と比べればほぼ常に上がり、「CPU 退避ありの ReKV」や「Full KV」と比べると同じか少し下がる。SimpleStream（直近 4 フレーム）を基準に入れていない論文が多く、その基準と比べると KV 系の精度の上積みは小さいか、逆転している可能性がある（基盤モデルが違うので断定はできない）。
- OVO-Bench / StreamingBench の Real-Time 区分は、記憶の質より基盤モデルの強さを測っている（ローカル表の注意書きと同じ）。効率化による精度の差を見るなら、Backward 区分、RVS、質問の遅れを変えた評価（ProtoKV）のほうが感度が高いと考えられる。

### Gaps
- 同じハードウェア・同じ基盤モデル・同じ入力 fps で、効率と精度を横に並べて比較した第三者評価は、今回は見つからなかった（ReKV のプロトコルを流用する論文同士は、ある程度比べられる）。
- StreamKV の精度表（ローカル表では SB-RT 71.0 @ KV 圧縮率 60%）は、原論文の HTML では確認しきれなかった。

## 4. 新しいフレームの処理と質問への回答を切り離している手法はどれか

### Takeaway
切り離しを明示しているのは、Flash-VStream（フレーム処理と質問処理の 2 プロセス）、ReKV（動画エンコードと QA を別プロセス）、Dispider（知覚・判断・応答の非同期モジュール）、StreamBridge（軽量の起動判定モデルを分離）、HERMES と ShallowStream（質問時の計算を最小にする設計）。

### Cited Findings
- **Flash-VStream（2025）**: フレームハンドラが連続してフレームをエンコードし Flash Memory を更新する一方、質問ハンドラはサーバープロセスとして質問が来たときだけ動き、1 秒以内に最初のトークンを返す（§3, Fig. 3）— [arXiv](https://arxiv.org/abs/2506.23825)
- **ReKV**: 動画エンコードと質問応答を別プロセスに分け、効率を上げている（§1）— [arXiv](https://arxiv.org/abs/2503.00540)
- **Dispider**（CVPR 2025, arXiv 2501.03218）: 知覚・判断・応答を、並列に動く非同期モジュールに分ける。応答を生成している間も知覚モジュールは動画を監視し続ける。VideoLLM-online は 1 つの LLM に頼るため、知覚と応答生成を同時にはできない、と対比している — [arXiv](https://arxiv.org/abs/2501.03218)
- **StreamBridge**: 既存の Video-LLM に、独立した軽量の起動判定（activation）モデルを付けて、能動的な応答を実現する — [arXiv](https://arxiv.org/abs/2505.05467)
- **HERMES**: 質問が来ても追加計算をしないので、連続ストリームとの対話でもすぐに応答できる — [arXiv](https://arxiv.org/abs/2601.14724)
- **ShallowStream**: ストリーム処理（浅い層の prefill）と疎な質問応答（全層の prefill）を、別の段として設計する。「ストリーム処理は連続的で質問は疎なので、per-frame prefill が第一のシステムコストになる」と問題を定めている — [arXiv](https://arxiv.org/abs/2609.02780)
- **ProtoKV**: ストリーム取り込み中の更新コストと、質問時の TTFT を分けて測っている — [arXiv](https://arxiv.org/abs/2606.26762)
- **Foresight**: 取り込み（Ingest）は止めずに続け、計画に応じてサンプリングと KV を調整する（Alg. 1）— [arXiv](https://arxiv.org/abs/2610.03123)
- **StreamMind**: イベントで発火する認知（event-gated cognition）で、毎フレーム LLM を回すのをやめ、知覚とLLM 呼び出しを分ける。これで 100 fps を実現 — [arXiv](https://arxiv.org/abs/2503.06220)

### Inferences
- 「取り込み側のコスト（1 フレームあたりの処理時間・fps）」と「質問側のコスト（TTFT・応答遅延）」を分けて報告する論文が増えている（ReKV、InfiniPot-V、StreamingTOM、ProtoKV、ShallowStream）。エージェント型のストリーミング VideoQA を評価するなら、この 2 つを分けて測る形式が現状の標準に近い。
- 毎フレーム LLM を回す系（VideoLLM-online / MoD）は、フレーム処理と応答判定が一体なので、入力 fps が上がると追いつかなくなる（StreamMind の測定）。

### Gaps
- Dispider が非同期化でどれだけ遅延が減ったかの数値は、本文から抜けなかった。LiveVLM の測定では、フレームが増えると Dispider のメモリと遅延が急増すると報告されている — [LiveVLM](https://arxiv.org/abs/2505.15269)（二次情報）
- VideoChat-Online、StreamForest、TimeChat-Online が、フレーム処理と回答を別プロセスで並列に動かしているかどうかは、本文では確認できなかった。
