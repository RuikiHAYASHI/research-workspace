# テキストを記憶として持つストリーミング動画理解手法（2024–2026）：書く頻度・計算コスト・リアルタイム性

調査日: 2026-11-19。表記ルール:
- **[原文]** は原論文（arXiv HTML・abstract・ACL Anthology など）で確認した内容。WebFetch の要約経由で読んだため、数値は原文の表・本文からの引用だが、最終版（会議版）とは違う可能性がある
- **[計算]** は原文の数値から筆者（AI）が割り算などで出した値。原文には書かれていない
- **[推測]** は AI の解釈
- **[ローカル]** は本プロジェクトの既存メモ（`papers/2026-11-02-streaming-model-benchmark-comparison.md`、`papers/2026-11-05-onestreamer-reading-log.md`）由来で、今回は原文で再確認していないもの

比較の基準（依頼文より）: 本プロジェクトの再現では、OneStreamer-4B の 1 秒ごとの記録づくりが RTX A6000 1 枚で映像 1 秒あたり 1.57 秒（リアルタイムでない）。直近 15 秒の記録を毎秒書き直すと 2.87 秒、15 秒の塊ごとに 1 つ書くと 0.20 秒だが直近の数秒を取りこぼす。以下、映像 1 秒あたりの書き込み計算時間を「RTF（real-time factor）」と呼ぶ（1 未満ならリアルタイムに間に合う）。

## Q1. テキスト記憶の手法のうち、書き込みコストや RTF を報告しているのはどれか。無視しているのはどれか

### Takeaway
書き込み（記録づくり）の計算時間を「映像の時間と比べて」報告している手法は少数で、確認できたのは OneStreamer（H200 で 1 秒ごとの更新 0.636 秒）、Lando et al.（L40S で 15 秒クリップに 9.31 秒）、FOLIO（8 秒セグメントに 5.88〜7.68 秒）、StreamScout（16 秒窓に 4.2 秒、3.4 倍の余裕）、GROVE（映像 1 分に 19.5 秒）、MemEvo（1 フレーム 911 ms で 1 FPS に何とか追従）、AVA（索引構築 2.5〜6.7 FPS vs 入力 2 FPS）、StreamChat（15〜32 FPS）の 8 本。多くの手法（DeltaStreamer、TaskMem、Calì et al.、EgoLife/EgoRAG、D-HSM、Watch-Think-Interact、VAM、IPI-Agent、Streaming Dense Video Captioning など）は書き込みコストを報告していないか、回答時の遅延（TTFT）だけを報告している。報告がある手法の RTF はほぼ 0.3〜1.0 に集中しており、「間に合うが余裕は小さい」ものが多い。

### Cited Findings

#### 書き込みコスト・RTF を報告している手法
- **OneStreamer**（arXiv 2610.01762、会議名なし）[原文]: 記録づくり（PHCM）の速度を付録 E.3・表19 で測定。「a single NVIDIA H200」で 360 秒の StreamingBench クリップを「one update per second」で再生、窓 32 秒・4 FPS（1 回 128 フレーム）。「PHCM averages 0.636 s per update」、合計 228.96 秒、ピーク GPU メモリ 10.327 GiB、ピーク入力 8,362 トークン。著者は「remain[s] below the 1 s input interval even with a 128-frame visual context」と書き、リアルタイムに間に合うと主張 — [arXiv HTML](https://arxiv.org/html/2610.01762)
  - [計算] 228.96 / 360 ≈ RTF 0.64（H200）。本プロジェクトの A6000 再現値 1.57 の約 2.5 分の 1
  - 回答段の効率（表4、H200、360 秒の OVO-Bench サンプル）[原文]: Full（全フレーム保持）62,094 トークン・TTFT 4.560 s・25.18 GB、FIFO（直近 16 枚のみ）3,036 トークン・0.094 s・9.69 GB、PHCM（直近 16 枚＋記録テキスト）4,308 トークン・0.124 s・9.98 GB — [arXiv HTML](https://arxiv.org/html/2610.01762)
- **Lando et al., "Exploring Multimodal LMMs for Online Episodic Memory Question Answering on the Edge"**（arXiv 2602.22455、会議名なし）[原文]: 記述スレッド（Descriptor）と QA スレッドを分けた設計。15 秒クリップごとに 1 つの記述を書き、生フレームは捨てる。L40S 48GB・8B・バッチ 2 で「time/clip 9.31±1.39 s」、31.42 tok/s、ピーク 23.03 GB。各クリップの記述をクリップ長より短い時間で終えることを要件にしており、エッジ構成（RTX 3070 8GB、2B+2B）も「the imposed streaming budgets」を満たすと書く（エッジの具体的時間は本文で見つからず）— [arXiv HTML](https://arxiv.org/html/2602.22455)
  - [計算] 9.31 / 15 ≈ RTF 0.62（L40S、8B）
- **FOLIO: Focused Semantic Memory for Streaming Video Understanding**（arXiv 2607.13298、会議名なし）[原文]: 「FOLIO invokes one writer call per 8-second segment」。「the writer averages 5.88 seconds per segment on OVO-Bench and 7.68 seconds on StreamingBench」で、著者はこれを平均スループットでありリアルタイム保証ではないと注記。ハードウェアは RTX 6000 Ada（48 GB）。書き込み 1 回あたり入力 4,523・出力 781 トークン（表8）— [arXiv HTML](https://arxiv.org/html/2607.13298)
  - [計算] 5.88 / 8 ≈ RTF 0.74、7.68 / 8 ≈ RTF 0.96（ほぼ限界）
- **StreamScout**（arXiv 2609.00291、会議名なし。本プロジェクトの表では StreamScout-R）[原文]: 16 秒の重なりなし窓ごとに 1 つキャプション。「one caption per Δ=16 s window (4.2 s) and one CLIP embedding per retained frame (33 ms) amount to roughly 17.6 s of GPU time per streamed minute, i.e., real-time with a 3.4× margin」。A100 1 枚 — [arXiv HTML](https://arxiv.org/html/2609.00291)
  - [計算] 17.6 / 60 ≈ RTF 0.29
- **GROVE**（arXiv 2608.02392、会議名なし）[原文]: H200 でローカル処理。構築時間は映像 1 分あたり「from 78.2 to 19.5 seconds」に下がり（サンプリング間隔を粗くするほど速い）、「exceeding real time from one frame every five seconds onward」、最も粗い設定で 3.08 倍速 — [arXiv HTML](https://arxiv.org/html/2608.02392)
  - [計算] 78.2 / 60 ≈ RTF 1.30（密な設定ではリアルタイムでない）、19.5 / 60 ≈ RTF 0.33
- **MemEvo: Automatic Discovery of Streaming Video Memory Mechanisms**（arXiv 2609.36581、会議名なし）[原文]: 書き手（A100 80G、512 フレームの接頭辞）で平均「Online (ms/frame)」911.35 ms、持続可能 FPS 平均 1.124（中央値 1.067、p95 1.483）。「It demonstrates that MemEvo could work at 1FPS」。書き手は CPU プロデューサ・前景 GPU・背景 GPU のパイプライン — [arXiv HTML](https://arxiv.org/html/2609.36581)
- **AVA（agentic video analytics）**（arXiv 2505.00254 v5、会議名は本文で確認できず）[原文]: 入力 2 FPS に対し、イベント知識グラフの構築が 2×A100 で 6.7 FPS、RTX 4090 1 枚で 4.4 FPS、RTX 3090 1 枚で 2.5 FPS。導入では「more than 5 FPS on typical edge servers equipped with 2 ×4090 GPUs」。これを「near-real-time」の根拠にしている。一方、質問への回答はエージェント探索で 101.5 s（Qwen2.5-14B）〜174.2 s（32B）かかる — [arXiv HTML](https://arxiv.org/html/2505.00254)
- **StreamChat（Streaming Video Understanding and Multi-round Interaction with Memory-enhanced Knowledge）**（arXiv 2501.13468、ICLR 2025）[原文]: 「a processing speed of 32 FPS」（Fast）、Slow は 15 FPS で精度 64.7%（Fast は 61.7%）。「maintains text generation latency under 0.9 seconds」。A800 80GB × 2 枚（1 枚はフレーム積み上げと要約スレッド、もう 1 枚は記憶形成）— [arXiv HTML](https://arxiv.org/html/2501.13468)

#### 回答遅延のみ報告（書き込みコストは不明）
- **EventMemAgent**（arXiv 2602.15329。本プロジェクトの表では ECCV 2026）[原文]: 「the median response latency remains remarkably stable at approximately 1.78 seconds」（30 分まで）。内訳は MLLM 生成 89.4%、プロンプト準備 5.9%、ツール 1.6%。vLLM・A100 40GB 1 枚。キャプション生成のスループットは報告なし — [arXiv HTML](https://arxiv.org/html/2602.15329)
- **OASIS**（arXiv 2604.17052、CVPR 2026）[原文]: A800 80GB 1 枚、Qwen3-VL-8B。記憶更新はノード生成 7.73 s、ルート統合 6.52 s で、「The memory-maintenance operations are query-independent and run asynchronously during streaming」。1 窓の長さ t_m の数値が本文で見つからず、RTF は出せない。1 問の端から端まで 4.14 s（ベースライン）→ 6.52 s、ピーク GPU メモリ 76.59 GB → 28.48 GB — [arXiv HTML](https://arxiv.org/html/2604.17052); FOLIO も同条件で OASIS の端から端 12.19 s・TTFT 10.41 s を測っている — [FOLIO](https://arxiv.org/html/2607.13298)
- **EGSD**（arXiv 2609.36803、会議名なし）[原文]: TTFT（p50）0.90 s（7B）/ 0.73 s（8B）のみ。GPU の型は書かれていない。記録は「every 5000 visual tokens」に 1 回の書き込み — [arXiv HTML](https://arxiv.org/html/2609.36803)
- **JoyAI-VL-Interaction**（arXiv 2606.14777）[原文]: 「the system sustains over two hours of continuous video at sub-second end-to-end latency on standard vLLM」。ハードウェア記載なし。テキスト要約の統合は境界の前に非同期で実行 — [arXiv HTML](https://arxiv.org/html/2606.14777)
- **StreamAgent**（arXiv 2508.01875 v4、会議名なし）[原文]: 絶対値はなく「achieves over 30% faster inference than ReKV when evaluated with Qwen2.5vl-7B on an A800 (80GB)」だけ — [arXiv HTML](https://arxiv.org/html/2508.01875)
- **Imprint**（arXiv 2607.00696、会議名なし）[原文]: 検索時間 20.1 s/問（EgoRAG）→ 1.7 s/問、7 日分の記録の圧縮に 3 h 4 min（EgoRAG の要約は 2 h 54 min）、L40 1 枚。キャプション（EgoGPT）自体の時間は報告なし — [arXiv HTML](https://arxiv.org/html/2607.00696)

#### 書き込みコストを報告していない（または「遅い」と書くだけ）
- **DeltaStreamer**（arXiv 2610.19849）[原文]: 1 FPS で各フレームに構造化記述＋差分を Qwen3.6-27B で書く設計なのに、遅延・スループットは報告なし。8×A100・vLLM・BF16 とだけ書き、限界の節で「may increase inference latency」— [arXiv HTML](https://arxiv.org/html/2610.19849)
- **TaskMem**（arXiv 2605.31075）[原文]: 遅延・スループット・ハードウェアの報告なし — [arXiv HTML](https://arxiv.org/html/2605.31075)
- **Calì et al., Retrieval-Augmented Online Textual Memory**（arXiv 2610.31284）[原文]: 遅延・RTF の報告なし（記憶のサイズ KB/分 は報告）— [arXiv HTML](https://arxiv.org/html/2610.31284)
- **EgoLife / EgoRAG**（arXiv 2503.03803）[原文]: EgoRAG の遅延・計算量・ハードウェアの報告なし — [arXiv HTML](https://arxiv.org/html/2503.03803)
- **VAM: Visual Agentic Memory**（arXiv 2605.16481）[原文]: 遅延の数値なし。「introduces substantial inference latency and serving cost」と認め、OpenRouter / Google Cloud の API 経由 — [arXiv HTML](https://arxiv.org/html/2605.16481)
- **Watch-Think-Interact**（arXiv 2609.37035）[原文]: 推論の遅延・FPS の報告なし（学習に H20 × 8）— [arXiv HTML](https://arxiv.org/html/2609.37035)
- **D-HSM（Dynamic Hub-and-Spoke Memory）**（Findings of EMNLP 2026）[原文、abstract のみ]: abstract に遅延・スループットの記載なし。本文は未確認 — [ACL Anthology](https://aclanthology.org/2026.findings-emnlp.2216/)
- **IPI-Agent（IPIBench 論文内）**（arXiv 2605.27074）[原文]: 遅延の報告なし — [arXiv HTML](https://arxiv.org/html/2605.27074)
- **M3-Agent**（arXiv 2508.09736、本プロジェクトの表では ICLR 2026）[原文、abstract のみ]: abstract に遅延・頻度の記載なし — [arXiv abs](https://arxiv.org/abs/2508.09736)
- **Streaming Dense Video Captioning**（arXiv 2404.01297、CVPR 2024）[原文]: 計測なし。「can in theory be applied to process live video streams」— [arXiv HTML](https://arxiv.org/html/2404.01297)
- **LiveCC**（arXiv 2504.16030、CVPR 2025）[原文、abstract のみ]: 「real-time mode」で動くと書くが数値なし — [arXiv abs](https://arxiv.org/abs/2504.16030)

#### テキスト記憶ではない（候補から外したもの）
- **SVMemAgent**（arXiv 2609.18540）: 記憶はフレームを固定数スロットに入れ替える方式で、テキストではない（検索結果の abstract・本文抜粋で確認）— [arXiv PDF](https://arxiv.org/pdf/2609.18540)
- **VideoStreaming**（arXiv 2405.16009）: 記憶は圧縮した視覚トークン（「a constant number of video tokens streamingly encoded and adaptively selected」）。速度の数値なし — [arXiv abs](https://arxiv.org/abs/2405.16009)
- **Em-Garde**（arXiv 2603.19054）: 永続的な記憶はなく、類似度の履歴だけ。ストリーミングループは「a maximum of 10-15 fps … on A100 GPUs」— [arXiv HTML](https://arxiv.org/html/2603.19054)
- **Event-VStream**（arXiv 2601.15655）: イベント境界でだけ生成するが、記憶はイベント埋め込み（テキストではない）。RTX 6000 Ada で約 17 FPS、トークン遅延 0.1 s 未満 — [arXiv HTML](https://arxiv.org/html/2601.15655)
- **Venus**（arXiv 2512.07344、INFOCOM 2026）: フレーム埋め込みの索引で、キャプション記憶ではない（検索結果で確認、本文は未精読）— [arXiv](https://arxiv.org/abs/2512.07344v1)

### Inferences
- [推測] OneStreamer の 0.636 s/更新（H200）と本プロジェクトの 1.57 s/秒（A6000）の差 約 2.5 倍は、方式の違いではなく GPU 世代差で説明できる範囲に見える。つまり「論文はリアルタイムと主張、再現ではリアルタイムでない」の食い違いは、主に評価ハードウェアの違い。論文の主張は H200 限定の条件付きと読むのが妥当
- [推測] 報告がある手法の RTF は 0.29（StreamScout）〜0.96（FOLIO の StreamingBench）に集まり、多くは 1 GPU を書き込みでほぼ埋めている。回答や他の処理と同じ GPU を共有すると間に合わない可能性が高いが、どの論文も「書き込みと回答の同時実行」での RTF は測っていない（StreamChat と MemEvo は GPU を分けて対処）
- [推測] 書き込み頻度を下げた手法ほど RTF が小さい（16 秒に 1 回の StreamScout 0.29、15 秒の Lando 0.62、8 秒の FOLIO 0.74〜0.96、1 秒の OneStreamer 0.64 on H200）。ただし 1 回の書き込みに入れるフレーム数・モデルサイズ・GPU がばらばらなので、頻度だけの効果とは言えない
- [推測] OneStreamer は「書くかどうか」の判断自体を毎秒、128 フレームを入れて行う（Silence でも prefill は発生）。360 秒で Observe 26・Summary 2 しか書かないのに 0.636 s/秒かかるのは、デコードではなく毎秒の prefill が支配的だからと考えられる（本プロジェクトの 15 秒窓 2.87 s/秒も同じ構造）

### Gaps
- D-HSM、M3-Agent、LiveCC は本文の効率節を確認できていない（abstract のみ）
- OASIS の窓長 t_m が見つからず、7.73 s のノード生成が RTF いくつに当たるか不明
- Lando et al. のエッジ構成（RTX 3070・2B）の 1 クリップあたり時間は本文中の表参照が壊れていて読めなかった
- A6000 / A100 / L40S など同一 GPU で複数手法を比べた結果は見つからなかった
- ProVideLLM（ICCV 2025、本プロジェクトの表では `テキスト` `視覚トークン`）は CVF ページが 403 で確認できなかった

## Q2. 高頻度のキャプションに小さいモデル、回答やまれな要約に大きいモデルを使う手法はあるか

### Takeaway
ある。書き手と答え手を分ける手法は多い（EventMemAgent 4B→8B、AVA 7B→32B/Gemini、EgoLife EgoGPT-7B→GPT-4o、Calì et al. 8B→Gemini 2.5 Flash、TaskMem 30B-A3B→GPT-4o、GROVE 35B-A3B→GPT-4.1-mini（統合）→GPT-5 系（回答））。ただし「小さいモデルが頻繁に書き、大きいモデルがまれに要約する」の 3 段構成を明示しているのは GROVE だけ。OneStreamer・DeltaStreamer・FOLIO・StreamScout・OASIS・MemEvo・Watch-Think-Interact・EGSD は同じモデルで書いて答える。書き手を小さくしたことによるコスト削減を書き手サイズ別に測った論文は Lando et al.（2B/4B/8B）くらいしか見つからなかった。

### Cited Findings
- **EventMemAgent** [原文]: 回答エージェントは Qwen3-VL-8B-Instruct、キャプションは Qwen3-VL-4B-Instruct（付録 B）、埋め込みは Qwen3-Embedding-0.6B — [arXiv HTML](https://arxiv.org/html/2602.15329)
- **GROVE** [原文]: 知覚・キャプションは Qwen3.5-35B-A3B（ローカル H200）、記憶の統合（区切り・MOMENT・PATTERN）は GPT-4.1-mini、推論・回答は GPT-5.2（MM-Lifelong）／GPT-5-mini（その他）。上位の記憶はエピソードが閉じたときだけ書く — [arXiv HTML](https://arxiv.org/html/2608.02392)
- **AVA** [原文]: 索引構築は Qwen2.5-VL-7B（記述・エンティティ抽出）＋ JinaCLIP、回答は Qwen2.5-32B（要約して回答）と Gemini-1.5-Pro（フレームを確認して回答）— [arXiv HTML](https://arxiv.org/html/2505.00254)
- **EgoLife / EgoRAG**（arXiv 2503.03803、CVPR 2025 とされるが今回は本文で会議名未確認）[原文]: EgoGPT（7B）が 30 秒クリップごとにキャプション、時間・日単位の要約は「a language model」（名前なし）、比較実験の最終回答は GPT-4o — [arXiv HTML](https://arxiv.org/html/2503.03803)
- **Calì et al.** [原文]: 記述は Qwen3-VL-8B、回答は Gemini 2.5 Flash — [arXiv HTML](https://arxiv.org/html/2610.31284)
- **Lando et al.** [原文]: 書き手・答え手とも Qwen3-VL（エッジ 2B+2B、エンタープライズ 8B+8B）。TTFT は L40S で 2B 0.20 s、4B 0.49 s、8B 0.88 s、RTX 3070 では 4B・8B が OOM。精度は 2B+2B 51.76%、8B+8B 54.40%（QAEgo4D-Closed）— [arXiv HTML](https://arxiv.org/html/2602.22455)
- **TaskMem** [原文]: 記憶づくりの方策は Qwen3-VL-30B-A3B、回答（評価用）は GPT-4o で記憶だけから答える — [arXiv HTML](https://arxiv.org/html/2605.31075)
- **Imprint** [原文]: キャプションは EgoGPT、記録の抽出・圧縮・回答は Qwen2.5-7B-Instruct — [arXiv HTML](https://arxiv.org/html/2607.00696)
- **StreamAgent** [原文]: 計画・ツール調整は Qwen2.5-VL-3B、精密なやりとりは Qwen2.5-VL-7B。テキスト記憶（各クリップのキャプションを再帰的に更新）をどちらが書くかは確認できず — [arXiv HTML](https://arxiv.org/html/2508.01875)
- **M3-Agent** [ローカル]: 本プロジェクトの表では Qwen2.5-Omni-7B（記憶）＋ Qwen3-32B（制御）。今回の abstract 確認ではモデル分担は読めなかった — [arXiv abs](https://arxiv.org/abs/2508.09736)
- **同じモデルで書いて答える手法** [原文]: OneStreamer（4B、Qwen3-VL-4B 初期化）[arXiv](https://arxiv.org/html/2610.01762)、DeltaStreamer（Qwen3.6-27B のみ）[arXiv](https://arxiv.org/html/2610.19849)、StreamScout（「no auxiliary captioner is used」）[arXiv](https://arxiv.org/html/2609.00291)、OASIS（「the same MLLM instance is used for all management tasks … and final reasoning」）[arXiv](https://arxiv.org/html/2604.17052)、MemEvo（Qwen3-VL-8B が構築と読み手を兼ねる）[arXiv](https://arxiv.org/html/2609.36581)、FOLIO（全呼び出し同じ backbone）[arXiv](https://arxiv.org/html/2607.13298)、Watch-Think-Interact（単一方策）[arXiv](https://arxiv.org/html/2609.37035)、EGSD [arXiv](https://arxiv.org/html/2609.36803)

### Inferences
- [推測] 書き手を小さくした例（EventMemAgent の 4B）でも、書き手単体のスループットは報告されていない。「小さい書き手で RTF がいくつになり、精度がどれだけ落ちるか」を同一条件で測った研究は見当たらず、本プロジェクトで OneStreamer の書き手を小さく（例: 2B）する／答え手を別にする実験は新規性がある可能性
- [推測] 「頻繁な小さい書き込み＋まれな大きい要約」は OneStreamer の Observe / Summary と構造が似ているが、OneStreamer は同じ 4B が両方を書く。GROVE のように要約だけを別モデル（しかも非同期・まれ）に回す設計は、毎秒の計算を減らす候補になる

### Gaps
- EgoLife の時間・日単位要約のモデル名は本文で確認できず
- StreamAgent のテキスト記憶を 3B と 7B のどちらが書くかは確認できず
- M3-Agent のモデル分担・クリップ長は本文未確認

## Q3. 場面が変わったとき・イベントが起きたときだけ書く手法はあるか

### Takeaway
ある。ただし「書くかどうかの判定」が安いか高いかで二分される。安い判定（ヒストグラム相関、埋め込みの変化、変化点検出）で境界を決めてから VLM にキャプションさせるのは EventMemAgent・VAM・MemEvo（エピソード記憶側）・DeltaStreamer（エピソード区切り）・Event-VStream（記憶は埋め込み）。OneStreamer は判定そのものを VLM が毎秒制御トークンで行うため、書く回数は少ない（360 秒で 28 件）のに判定コストを毎秒払う。固定間隔で書く手法（Lando 15 秒、StreamScout 16 秒、FOLIO 8 秒、AVA 3 秒、EgoLife 30 秒、MemEvo の要旨 8 フレーム、DeltaStreamer の毎フレーム観測）も多い。

### Cited Findings
- **OneStreamer** [原文]: 「a predicted </Observe> or </Summary> initiates the corresponding record, whereas </Silence> continues observation without writing one」。固定の書き込み頻度はない。Observe は短い区間の細かいキャプション、Summary は完了したイベントの疎な要約。360 秒で「26 local-detail observations and two event summaries」— [arXiv HTML](https://arxiv.org/html/2610.01762)
- **EventMemAgent** [原文]: 各フレームのグレースケールヒストグラムと現在イベントの平均ヒストグラムのピアソン相関 ρ が「ρ<δ」（δ = 0.2）で境界。最短イベント長 8 フレーム。短期バッファ（K = 32 フレーム）があふれて最古のイベントが追い出されるときも記録化。長期記憶の各イベントは（先頭フレーム、キャプション、キャプション埋め込み、変化ログ）— [arXiv HTML](https://arxiv.org/html/2602.15329)
- **DeltaStreamer** [原文]: 1 FPS の各フレームに構造化記述と前フレームからの差分（delta）を書く。エピソードの区切りは Bayesian online changepoint detection（最低 3 観測）。固定グルーピング 63.77 vs 変化点ベース 66.07（OVO-Bench Overall）— [arXiv HTML](https://arxiv.org/html/2610.19849)
- **VAM** [原文]: 埋め込みの変化が適応しきい値を超えたフレームを moment として確定、Otsu で境界を決めてイベントにまとめ、イベントごとに要約を書く — [arXiv HTML](https://arxiv.org/html/2605.16481)
- **MemEvo** [原文]: エピソード記憶はヒストグラム変化（中央値しきい値）か 16 秒の間隔で追加。要旨（テキスト、1 件 128 トークン上限）は 8 フレーム固定（1 FPS で約 8 秒ごと）— [arXiv HTML](https://arxiv.org/html/2609.36581)
- **Event-VStream** [原文]: 意味のずれ・動きの大きさ・小さな MLP の次フレーム予測誤差を組み合わせた境界スコアが適応しきい値を超えたときだけ生成。ただし記憶バンクは埋め込み — [arXiv HTML](https://arxiv.org/html/2601.15655)
- **GROVE** [原文]: 知覚トレースは 2 秒または 5 秒ごとのフレーム、上位の記憶（エピソード・パターン）はエピソードが閉じたとき（上限 2 分・10 分）だけ書く — [arXiv HTML](https://arxiv.org/html/2608.02392)
- **AVA** [原文]: 3 秒の一様チャンクごとに短い記述、その後 BERTScore（しきい値 0.65）で意味的なチャンクにまとめて要約 — [arXiv HTML](https://arxiv.org/html/2505.00254)
- **Watch-Think-Interact** [原文]: 各サブターン（1 秒チャンク）で短い思考メモ、記憶はコントローラが決める境界で予算内に書き直す（Compact）— [arXiv HTML](https://arxiv.org/html/2609.37035)
- **固定間隔の例** [原文]: Lando et al. 15 秒 [arXiv](https://arxiv.org/html/2602.22455)、Calì et al. 15 秒（HTML 表示が崩れて「1515 seconds」、15 秒と読むのが自然）[arXiv](https://arxiv.org/html/2610.31284)、StreamScout 16 秒 [arXiv](https://arxiv.org/html/2609.00291)、FOLIO 8 秒 [arXiv](https://arxiv.org/html/2607.13298)、EgoLife 30 秒 [arXiv](https://arxiv.org/html/2503.03803)、TaskMem 10 秒クリップの例 [arXiv](https://arxiv.org/html/2605.31075)、EGSD 5000 視覚トークンごと [arXiv](https://arxiv.org/html/2609.36803)、Streaming Dense Video Captioning は S フレームの stride ごとの decoding point [arXiv](https://arxiv.org/html/2404.01297)、StreamChat は L（25〜35）特徴のチャンクごと [arXiv](https://arxiv.org/html/2501.13468)

### Inferences
- [推測] 本プロジェクトの「15 秒に 1 回（0.20 s/秒）は速いが直近を取りこぼす」問題に対し、先行研究の多くは「直近は生フレームの窓で見る、テキストは窓の外に出た過去用」という分担で回避している（OneStreamer の直近 16 枚、FOLIO の 4 フレームバッファ、StreamScout の直近 4 枚、OASIS の 8 秒窓、Watch-Think-Interact の 8 チャンク窓、D-HSM の直近窓）。つまり固定間隔の書き込みでも、書き込み間隔 ≦ 直近窓の長さなら取りこぼしは原理的に生じない。FOLIO の「直近窓を外すと 71.0→32.4」はこの分担の重さを示す
- [推測] OneStreamer 型（VLM が毎秒判定）を安くするには、EventMemAgent 型の安い境界検出（ヒストグラム・埋め込み変化）で VLM を呼ぶ回数を減らすのが直接の候補。ただし境界検出ベースと VLM 判定ベースを同じ条件で比べた研究は見つからなかった

### Gaps
- 境界検出型の手法で、実際に 1 分あたり何回書いたかを報告しているのは OneStreamer（360 秒で 28 件）だけ。EventMemAgent・VAM・Event-VStream のイベント数は見つからず
- 「イベント駆動 vs 固定間隔」の書き込みで精度とコストを同時に比べた実験は、DeltaStreamer のエピソード区切り（精度のみ）以外に見つからなかった

## Q4. 質問時に関係するテキストをどう選ぶか（全部 / 直近 / 検索 / 後ろ向き探索）

### Takeaway
3 系統ある。(a) 全テキストを入れる（OneStreamer、StreamScout、EGSD、TaskMem の窓、JoyAI の階層）、(b) 埋め込み・BM25 などで検索（Calì et al.、GROVE、EventMemAgent、AVA、EgoRAG、StreamChat、MemEvo、FOLIO、Imprint、OASIS）、(c) テキストを索引にして必要な時刻の生フレームを取り直す（Watch-Think-Interact の recall、FOLIO の keyframe 回収、StreamScout の視覚キャッシュ、VAM の inspect、AVA の check-frames）。検索系では「取り出す量を増やすと逆に下がる」という結果（Calì et al.）があり、OASIS は不確かなときだけ検索する。

### Cited Findings
- **全部入れる** [原文]: OneStreamer は回答時に「記録 + 直近 16 枚（1 fps）+ 質問」を 1 回で入れる（付録 D、記録 4,308 トークン程度）— [arXiv HTML](https://arxiv.org/html/2610.01762); [ローカル] 記録は Summary の一覧 → Observe の一覧の順に `[4s-5s] 文` の行で並べる（コード確認、`2026-11-05-onestreamer-reading-log.md`）
- StreamScout [原文]: テキストのタイムラインは上限なしで全部文脈に残す（長さに比例して伸び、統合・削除は今後の課題と明記）。検索は視覚キャッシュ側（CLIP＋watershed）で、直近 4 枚 → 8 枚の振り返り → 12 枚の検索結果と段階的に広げる — [arXiv HTML](https://arxiv.org/html/2609.00291)
- EGSD [原文]: m_k = Update(m_{k−1}, z_k) の単一テキストを更新、検索なし。記憶は約 2,303 文字で頭打ち — [arXiv HTML](https://arxiv.org/html/2609.36803)
- **検索** [原文]: Calì et al. は質問＋全選択肢を問い合わせにして cosine 類似度、K = 12、親キャプション検索、密＋BM25 の RRF。**K を増やして Hit@K を 98.2% まで上げても精度は単調に上がらず、K = 12（56.4%）が最良**（余分なキャプションがもっともらしい妨害になる）— [arXiv HTML](https://arxiv.org/html/2610.31284)
- GROVE [原文]: BM25＋密の RRF（k = 60）、top-k 20、多ラウンド検索（OVO-Bench / StreamingBench は 3 / 2 ラウンド）。MM-Lifelong day で検索あり 18.75 vs なし 7.25 — [arXiv HTML](https://arxiv.org/html/2608.02392)
- EventMemAgent [原文]: `search_memory` ツールで時間範囲の重なりか意味の類似（類似度 0.3 以上の top-3）— [arXiv HTML](https://arxiv.org/html/2602.15329)
- EgoRAG [原文]: 日 → 時間の要約で時間窓を仮定し、その中でクリップを類似度で採点（実験では λ = 0 でテキスト類似度のみ）— [arXiv HTML](https://arxiv.org/html/2503.03803)
- StreamChat [原文]: キャプションの木を根から、各階層で最も類似したノードを選んで降りる。取り出した視覚トークンを短期記憶・質問と合わせる — [arXiv HTML](https://arxiv.org/html/2501.13468)
- MemEvo [原文]: エピソード k = 8、要旨 k = 4 の top-k、直近 → エピソード → 要旨の順に詰める。OVO-Bench で読み手の文脈を約 35K → 約 5K トークン（86% 減）、端から端の遅延 71% 減 — [arXiv HTML](https://arxiv.org/html/2609.36581)
- DeltaStreamer [原文]: 古い逐語記録をテキスト予算に向けて刈り、要約と最近の観測を残す。質問に関係する古い観測をキーワード・顕著さ・新しさで呼び戻す。描画方式の比較（OVO-Bench Overall）: 全履歴 59.18、直近の末尾のみ 60.04、ピン＋エピソード＋末尾 63.69、階層＋中間の呼び戻し 66.07 — [arXiv HTML](https://arxiv.org/html/2610.19849)
- OASIS [原文]: まず短い窓・中間バッファ・ルート要約で粗く答え、情報不足を示したときだけ検索（k_f = 2 ノード、k_q = 1 QA ペア）— [arXiv HTML](https://arxiv.org/html/2604.17052)
- **テキストを索引にして生フレームへ戻る** [原文]: Watch-Think-Interact は各行に「a concise semantic note and source time range」を持ち、recall(τs, τe) で最大 4 チャンクを取り直す — [arXiv HTML](https://arxiv.org/html/2609.37035); FOLIO は最大 3 エンティティ・4 枚のキャッシュ済みキーフレームを回収 — [arXiv HTML](https://arxiv.org/html/2607.13298); VAM は search / inspect / summarize / answer の有限ループ — [arXiv HTML](https://arxiv.org/html/2605.16481)

### Inferences
- [推測] OneStreamer の「全記録を入れる」は 360 秒程度のベンチでは 4K トークン前後で済むが、StreamScout が認めるように線形に伸びる。1 時間を超える評価では検索か統合が必要になる
- [推測] DeltaStreamer の「全履歴 59.18 < 直近のみ 60.04 < 階層＋呼び戻し 66.07」と Calì の「K を増やすと下がる」は、テキストでも入れすぎは精度を下げることを示す。テキスト記憶は安いからといって全部入れればよいわけではない

### Gaps
- 同じテキスト記憶に対して「全部 / 直近 / 検索」を同一モデル・同一ベンチで比べたのは DeltaStreamer の描画方式比較くらいしか見つからなかった

## Q5. テキスト記憶と視覚トークン / KV 記憶を、精度とコストで比べた証拠はあるか

### Takeaway
正面から「テキストだけ vs 視覚だけ vs KV」を同条件で比べた研究は見つからなかったが、部分的な証拠はある。OneStreamer は過去を視覚のまま全部持つ Full より、直近 16 枚＋テキスト記録の方が知覚精度が高く（OVO RT 70.9 vs 81.4）、文脈は 62K → 4.3K トークン、TTFT は 4.56 s → 0.124 s。Calì et al. はテキスト記憶（66 KB/分）が KV 記憶の ReKV（329.64 MB/分）と同等の精度（56.4% vs 56.0%）と報告。一方、DeltaStreamer・Watch-Think-Interact・FOLIO・MemEvo は「テキストだけでは細部が抜けるので、生フレームや視覚トークンを併用すると上がる」ことを示している。

### Cited Findings
- **OneStreamer（表2・表4）** [原文]: 同じチェックポイント・Recent-16 窓で FIFO（記録なし）→ PHCM（記録あり）: OVO Backward ASI 63.5 → 71.6、EPM 62.0 → 62.6、OVO Real-Time 80.9 → 81.4、OVO Overall 70.1 → 72.1、StreamingBench Real-Time 86.3 → 86.9。文脈は Full 62,094 / FIFO 3,036 / PHCM 4,308 トークン、TTFT 4.560 / 0.094 / 0.124 s、GPU メモリ 25.18 / 9.69 / 9.98 GB（H200）— [arXiv HTML](https://arxiv.org/html/2610.01762); [ローカル] Full の OVO Real-Time は 70.9（表2、`2026-11-05-onestreamer-reading-log.md`）
- **Calì et al.（表 II）** [原文]: テキスト記憶（Parent）56.4%・66.07 KB/分、Ground VQA 48.7%・1.29 MB/分、ReKV（LLaVA-OneVision 7B）56.0%・329.64 MB/分。著者は表現が違うので記憶量は厳密には比較できないと注意。全記憶を入れる Gemini 構成（Lando et al.）は 56.0% で 10,880 トークン、検索版は約 3,600 トークンで 56.4% — [arXiv HTML](https://arxiv.org/html/2610.31284)
- **Lando et al.** [原文]: テキスト記憶の 8B+8B が 54.40%、LLaVA-OneVision ベースが 51.88%、クラウド構成 56.00%（QAEgo4D-Closed）。テキスト記憶は「only a few kilobytes of storage per minute of video」で済むと議論 — [arXiv HTML](https://arxiv.org/html/2602.22455)
- **DeltaStreamer** [原文]: 1 フレームとテキスト記憶を比べる 1F-TextDelta 63.19 vs 隣接 2 フレームを比べる 2F-VisualDelta 66.07。差分なしは 1 フレーム 58.87、2 フレーム 61.12。著者は差は「visual details omitted from earlier descriptions」によると説明 — [arXiv HTML](https://arxiv.org/html/2610.19849)
- **Watch-Think-Interact（表5）** [原文]: Full / 記憶なし / recall なし / 記憶のみ の OVO-BT は 73.4 / 62.8 / 55.5 / 48.2、MLVU は 69.9 / 44.7 / 54.2 / 46.5。テキスト記憶は履歴の索引、recall が視覚の細部を戻すと著者は解釈 — [arXiv HTML](https://arxiv.org/html/2609.37035)
- **FOLIO** [原文]: StreamingBench で構造化記憶を外すと 71.0 → 68.3、直近の視覚窓を外すと 32.4。OVO-Bench Backward では直近フレームのみ 54.5、直接記憶を足すと 52.5（全体は下がるが幻覚検出は 51.8 → 75.0）、全クエリ方策で 56.7 — [arXiv HTML](https://arxiv.org/html/2607.13298)
- **MemEvo** [原文]: テキスト要旨に 1/4 プーリングした視覚トークンを足すと探索の目的値 0.786595 → 0.790721（わずか）。粗い要旨を精密な質問の決定的証拠と誤認することがあると著者が注意 — [arXiv HTML](https://arxiv.org/html/2609.36581)
- **EventMemAgent** [原文]: 素のモデル → 記憶とツールを持つ未学習エージェントで OVO Backward 46.18 → 56.33、Real-Time 65.52 → 62.85（知覚は下がる）。階層記憶 vs 固定 30 秒区切り: OVO 60.75 vs 58.27、StreamingBench 77.00 vs 75.09 — [arXiv HTML](https://arxiv.org/html/2602.15329)
- **OASIS** [原文]: Qwen3-VL-8B で OVO Perception 66.79 → 78.14、Backward 51.19 → 57.21、StreamingBench Real-Time 72.83 → 78.22、ピーク GPU メモリ 76.59 → 28.48 GB — [arXiv HTML](https://arxiv.org/html/2604.17052)
- **StreamChat（表7）** [原文]: StreamBench で記憶なし 60.3% → 階層記憶 63.8%。テキストと視覚の部分を分けたアブレーションはない — [arXiv HTML](https://arxiv.org/html/2501.13468)
- **EgoLife** [原文]: EgoGPT 単体 vs EgoGPT+EgoRAG: 2 時間未満 28.2 → 27.2（わずかに低下）、2〜6 時間 29.1 → 35.7、6〜24 時間 26.8 → 38.9、24 時間超 25.0 → 35.4 — [arXiv HTML](https://arxiv.org/html/2503.03803)
- **Streaming Dense Video Captioning** [原文]: 記憶は視覚トークンのクラスタだが、過去の出力キャプションをテキストの接頭辞として入れる。接頭辞なし 23.1 → キャプションあり 40.6 CIDEr（ActivityNet、GIT）。接頭辞なしは同じ予測を繰り返して非ストリーミング 30.6 を下回る — [arXiv HTML](https://arxiv.org/html/2404.01297)
- **EGSD** [原文]: 実験比較はないが、トークン / KV / 隠れ状態の記憶は人が読めず採点できないのに対し、自然言語の記憶は「readable and reusable at a token cost」と主張 — [arXiv HTML](https://arxiv.org/html/2609.36803)

### Inferences
- [推測] 一貫した傾向は「過去はテキスト、現在は生フレーム」が最も良い組み合わせという点。テキストだけ（Watch-Think-Interact の記憶のみ 48.2、FOLIO の窓なし 32.4）も、過去を視覚のまま全部（OneStreamer の Full、RT 70.9）も悪い
- [推測] コスト面では、テキスト記憶は「回答時」に圧倒的に安い（TTFT 0.124 s vs 4.56 s、KB/分 vs MB/分）が、「書き込み時」の VLM 呼び出しコストを KV 系（ReKV など、書き込みは prefill のみ）と同じ GPU・同じ条件で比べた研究は見つからなかった。テキスト記憶は回答時の安さを書き込み時のコストで買っている構図で、本プロジェクトの 1.57 s/秒 という測定は、この書き込み側コストを正面から数えた数少ない数字になりうる

### Gaps
- テキスト記憶と KV 記憶の「書き込み時」コストを同一ハードウェアで比べた研究は見つからなかった
- テキスト / 視覚トークン / KV を同じモデル・同じベンチで精度比較した研究も見つからなかった（Calì の表 II は手法も記憶表現も違う比較）
- StreamAgent（テキスト記憶＋KV のハイブリッド）の記憶あり / なしの数値は図5・図6 のみで、本文に数値がない — [arXiv HTML](https://arxiv.org/html/2508.01875)
