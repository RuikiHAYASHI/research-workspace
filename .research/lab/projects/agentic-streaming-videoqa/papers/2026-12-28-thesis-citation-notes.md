# 卒論の引用メモ ｜ Streaming VideoQA

初版・最終確認 2026-12-28 ｜ [既存のモデル比較表](2026-11-02-streaming-model-benchmark-comparison.md)

文献を引くときは，直前の文のどの部分を支えるかを確認する．「主」は本文の直接の根拠，「補」は条件付きの根拠や具体例，「候補」は原文との照合を残したもの．英語は検索用の短い原文抜粋，和訳は抜粋に対応する．掲載先は確認できた版を示す．arXiv表記は採否の判断を含まない．

**更新のしかた**　卒論の文献を調査したらこのページの該当箇所に追記する．同一文献は再利用し，確認日，掲載版のリンク，根拠箇所，和訳，採否の理由を更新する．本文の主張を変更した際も，以前の引用が適合しなくなった理由を残す．

## 第1章の対応表

|段落|述べたいこと|まず参照する文献|注意|
|---|---|---|---|
|1|VideoQAから継続的に取得される映像への展開|Bridge to Answer，IntentQA，ReKV，Vista|動画理解は分野，VideoQAはタスク，VLMは実現手段|
|1|利用場面と社会的背景|S-EMBER，TimeChat-Online，Ego4D，CatchLive，QueryStream|利用例と普及率・需要の実測を区別する|
|2|フレームから回答まで|Video-ChatGPT，LLaVA-OneVision，Video-LLaVA，StreamChat|個別モデルの処理順を一律に一般化しない|
|3|映像の到着，参照可能範囲，時間制約|2PESNet，OnlineTAS，StreamingEval，Flash-VStream|本稿での用語の使い分けを明示する|
|4a|フレーム数とともに増加する記憶量・計算量|StreamingEval，VideoLLM-MoD，Elephant|全フレームを同程度の表現量で蓄積する場合|
|4b|入力長の制約と圧縮・選択|OASIS，StreamMem，SVMemAgent|保存容量と1回の推論の入力上限は別|
|4c|終了時刻と将来の質問が未知|SVMemAgent，OneStreamer，MORSE|長さ未知と質問未知を別々に確認する|
|4d|破棄した細部の不可逆性|DeltaStreamer，ReSQue|元映像や別の記録から再取得できない場合に限定|
|4e|回答時の全件利用の負担と選択的参照|ReKV，OASIS，Vista|KV，フレーム，シーンで対象が異なる|
|4f|保持と参照という二つの課題|StreamScout，OneStreamer|Counting固有の検証は後段へ|
|5以降|記録形式と回答時の使い方|OneStreamer，OASIS，ReKV，Vista|同じ手法が複数形式を併用する|

## 第4段落の再検討（2026-12-28）

ストリーミング環境では，一定の間隔でフレームを抽出しても，抽出したフレームをすべて保持すると，映像の長さに伴って必要な記憶量が増加する~\cite{Lu_AAAI2026_Vista, ko_arXiv2026_SVMemAgent}．また，これらのフレームから得られる視覚トークンをすべてLLMに入力すると，計算量が増加し，入力可能なトークン数の上限を超える場合がある~\cite{Yang_arXiv2025_StreamMem, Liang_CVPR2026_OASIS}．そのため，限られた計算資源の下で長時間の映像を扱うには，映像から得られる情報を選択または圧縮する必要がある~\cite{ko_arXiv2026_SVMemAgent, Yang_arXiv2025_StreamMem}．しかし，映像がいつまで続くかが分からず，後にどのような質問が与えられるかも分からない段階で，限られた記憶容量に何を残すべきかを判断することは難しい~\cite{ko_arXiv2026_SVMemAgent, Lu_AAAI2026_Vista}．元の映像を再び参照できない場合，記録から抜け落ちた細部が後の質問に必要になっても，その内容を映像から確認することはできない~\cite{sun_arXiv2026_DeltaStreamer}．一方，過去の情報を外部メモリに保存しておいても，回答時にそのすべてを一度に利用すると，GPUメモリの使用量や計算量が増大する~\cite{Di_ICLR2025_ReKV, Lu_AAAI2026_Vista}．そこで，映像の取得中にどの情報を保持するかに加え，回答時に質問に応じてどの情報をどこまで参照するかが課題となる~\cite{Zhang_arXiv2026_StreamScout, Liang_CVPR2026_OASIS}．

引用キーは作業用．第1〜3文は資源制約，第4〜5文は記録時の判断，第6〜7文は参照時の判断．第6文では長い履歴を外部に蓄積する場合を想定する．

### 根拠の前後関係と手法

1. [Vista §3.1・§4.4](https://arxiv.org/html/2602.08448v1) は一定レートで取得し，質問時刻までのフレームだけを使う問題を定義する．§4.4 式2では圧縮した各シーンと質問の関連度を算出する．上位のシーンの元解像度のフレームをCPU側またはディスクから戻し，直近の未圧縮フレーム，質問と合わせる．推論時のGPU容量がこの選択の明示的な理由．外部の保存容量まで一定とはいえない．
2. [StreamMem Introduction・§3・§4](https://arxiv.org/html/2508.15717v1) は視覚トークン列がコンテキスト長を超える問題と，生成中に全KVに注意を向ける計算負荷を並べる．オフラインで総枚数を決める方法の後に長さ未知の問題を置く．隣接フレームの冗長性を削減し，過去と新規のKVを統合して代理質問に基づく枝刈りとフレーム内の集約で容量を抑える．
3. [SVMemAgent Introduction・図1・表1](https://arxiv.org/html/2609.18540v1) は，固定間隔では容量を超える恐れと質問を使えない制約を連続して挙げる．到着フレームを捨てるか既存の1枚と交換する．導入では映像終了後の例を挙げるが，§3.1の定義では任意の質問時刻にその時点のフレーム集合を渡す．保存段階で小さくした集合には回答時の再選択が必須とはいえない．
4. [DeltaStreamer Introduction](https://arxiv.org/html/2610.19849v1) は似た記述から変化が失われる問題と元フレームを再確認できない問題を分ける．隣接フレームの差分も記述し，階層的な記録から根拠フレームをたどれるようにする．質問時には計画を立て，記述で不十分なときに該当箇所を再生する．
5. [ReKV §2・§3・§4.3，図3(a)](https://arxiv.org/html/2503.00540v1) は映像の符号化と質問応答を分離する．局所窓の外側のKVをRAM等に移し，質問に関連するフレームまたはブロックのKVを取り出して式3の注意計算に使う．図3(a)は1フレーム単位で参照数を8〜80枚に変えた実験．概して正答率は上がるがMLVUでは頭打ちになる．追加情報が妨げになったという著者の解釈，計算負荷に関する本文，図の実測値を区別する．全件入力との直接比較ではない．
6. [OASIS 図1・手法](https://arxiv.org/html/2604.17052v1) は過去の全フレームを入力するコストと，一律に検索する際の無関係な情報の混入を分ける．直近の映像と要約で判断できなければ，不足している根拠を推定し，イベントの階層を検索する．
7. [StreamScout Introduction](https://arxiv.org/html/2609.00291v1) は手元の物と以前の値札の例を対比する．時系列テキストを基に，直近，一様抽出，質問に合わせた検索へと段階的に視覚情報を追加する．何を選ぶかだけでなくどこまで調べるかを問う根拠．Countingの正答率改善自体はこの説明から主張しない．

## 第4段落 ｜ 回答時に何を参照するか（初案と引用原文）

**本文案**　映像から得た情報を保存できたとしても，そのすべてを回答時に一度に利用すると，必要なGPUメモリや計算量が増大する場合がある（ReKV，OASIS）．そこで，質問に関連する情報を保存済みの情報の中から選択し，回答に用いる手法が提案されている（ReKV，Vista）．このように，映像の取得中にどの情報を保持するかに加え，回答時にどの情報を参照するかが課題となる．

長い履歴を外部に保持できても，その全量を一度に推論に使えるとは限らない．固定長に集約した記録なら全件入力できる場合もある．選択的参照は解決策の一つ．この説明だけから，特定のタスクで検索やフレーム照合が必須だとは結論できない．

### 主 ｜ Di et al. [ReKV（ICLR 2025）](https://proceedings.iclr.cc/paper_files/paper/2025/hash/67a9b444cbcd647572c88194619f72d5-Abstract-Conference.html)

Streaming Video Question-Answering with In-context Video KV-Cache Retrieval．動画のKVキャッシュを保存して複数の質問に再利用する．§2 Discussion-II では，全件利用の問題に続いて質問に関連するKVの検索を導入している．保持から参照へ移る論拠として最も直接的．

- 原文 “leading to excessive GPU memory consumption, computational overhead, and unnecessary distractions if all are used.”
- 和訳　すべてを使うと，GPUメモリの過剰な消費，計算負荷，無関係な情報による妨害が生じる．
- 適用範囲は保存済みKVの利用．フレームを毎回再入力する処理とは異なる．§2 のタスク定義は第1・3段落にも使える．

### 主 ｜ Liang et al. [OASIS（CVPR 2026，本文HTML）](https://arxiv.org/html/2604.17052v1) ・ [会議版](https://openaccess.thecvf.com/content/CVPR2026/papers/Liang_OASIS_On-Demand_Hierarchical_Event_Memory_for_Streaming_Video_Reasoning_CVPR_2026_paper.pdf)

階層的にイベントを記録し，必要に応じて過去を参照する．図1の Full Context Method が全フレーム入力を明示する．Multi-resolution event hierarchy の段落は，単純な蓄積がコンテキスト長の上限を超えることも説明する．

- 原文 “Blindly stacks all historical frames into the MLLM, leading to high cost and attention collapse.”
- 和訳　過去の全フレームを無選別にMLLMへ入力すると，高い処理コストと注意の崩れを招く．
- 図は著者の問題設定．すべてのモデルで必ず精度が低下するという実験的保証には使わない．固定件数の検索にも限界があると指摘する．

### 主 ｜ Lu et al. [Vista（AAAI 2026）](https://doi.org/10.1609/aaai.v40i9.37694) ・ [本文](https://arxiv.org/html/2602.08448v1)

シーンを圧縮表現で管理し，元解像度のフレームをCPU側やディスクに退避する．質問との関連度で選んだシーンのフレームを読み戻す．推論時のGPUメモリ制約と選択的な復元を同じ段落で結び付けている（式2直前・直後）．

- 原文 “our goal is to selectively restore only the most relevant scenes while adhering to strict memory usage bounds.”
- 和訳　厳しいメモリ使用量の制約を守りながら，最も関連性の高いシーンだけを選択的に復元することを目指す．
- 元フレームが外部に残る設定．破棄後の復元不能を裏付ける引用には使えない．

### 主 ｜ Zhang et al. [StreamScout（arXiv 2609.00291）](https://arxiv.org/abs/2609.00291)

テキストの時系列記録から始め，必要に応じて直近フレーム，過去の一様サンプル，質問に関連するフレームへと参照を広げる．保持と参照を並べる段落末に適する．

- Introduction “A streaming system must decide both what information to retain as the stream unfolds and what evidence to inspect when a question arrives.”
- 和訳　ストリームの進行中にどの情報を保持するかと，質問が届いたときにどの根拠を調べるかの両方を決める必要がある．
- 問いごとの参照量を制御する研究．全件入力の負担は上記の会議論文で補う．

## 第4段落 ｜ 映像の取得中に何を保持するか

### [主・StreamingEval（Findings of ACL 2026）](https://aclanthology.org/2026.findings-acl.295/)

ストリーミング評価の前提と記憶コストを整理する．付録の式で視覚埋め込みやKVを蓄積する場合を確認できる．生フレームの容量を実測した値とは区別する．第3段落では長さに上限を設けない入力環境の根拠にもなる．

- 本文／付録 A.1 “streaming video is characterized by unbounded temporal duration” ／ “We define the linearly growing storage cost as”
- 和訳　ストリーミング映像には時間的な上限がないという特徴がある／線形に増加する保存コストを次のように定義する．

### [主・Wu et al. VideoLLM-MoD（NeurIPS 2024）](https://proceedings.neurips.cc/paper_files/paper/2024/hash/c6a79e139ec4f371701ea8cc9e06018e-Abstract-Conference.html)

視覚トークンの処理を効率化する研究．第2段落のVLMの構造から計算量・記憶量の問題につなげる．質問応答の需要増加を直接示す用途には弱い．

- Abstract “while increasing the number of vision tokens generally enhances visual understanding, it also significantly raises memory and computational costs”
- 和訳　視覚トークンを増やすと一般に視覚理解が向上する一方，メモリと計算のコストも大きく増加する．

### [補・Gao et al. Elephant in the Fridge（NeurIPS 2026）](https://arxiv.org/abs/2610.16118)

[会議公式一覧](https://neurips.cc/Downloads/2026)に掲載．FramePack-Uはプロンプトとの関連度と多様性を基に解像度を変えて固定長に収める．通常のフレーム符号化の説明に採用．質問未知でのオンライン保持の根拠にはしない．

- Abstract “the standard recipe of encoding each frame into visual tokens yields sequences that grow linearly with video length”
- 和訳　各フレームを視覚トークンに符号化する標準的な方法では，系列長が映像の長さに対して線形に増える．

### [主・Yang et al. StreamMem（arXiv 2508.15717）](https://arxiv.org/html/2508.15717v1)

質問に依存せずKVを圧縮してメモリ使用量を抑える．入力長の上限と終了時刻未知の問題を結ぶ．質問未知の根拠は次の2本も参照．

- Introduction／§3 “exceeding the context length of the underlying Large Language Model (LLM)” ／ “the video length is typically unknown in advance”
- 和訳　基盤のLLMのコンテキスト長を超える／通常，映像の長さは事前には分からない．

### [主・Ko et al. SVMemAgent（arXiv 2609.18540）](https://arxiv.org/abs/2609.18540)

映像全体を保存せず一部のフレームを保持する．表1と導入で長さ未知・質問未知の設定を確認できる．一定間隔で間引くだけでは保持枚数の上限を保証できない理由に使える．

- Introduction “fixed-interval frame sampling cannot guarantee that the memory will remain below capacity before the query arrives.”
- 和訳　一定間隔のフレーム抽出では，質問が来るまでにメモリが容量を超えないことを保証できない．

### [主・Zeng et al. OneStreamer（arXiv 2610.01762）](https://arxiv.org/html/2610.01762v1)

第5段落の中心．§3ではPHCMのObserveで局所的な情報，Summaryでイベントの要約を記録し，Silenceでは記述を追加しない．回答時に過去の記述や対話履歴と直近の視覚情報を使う．テキスト全体が固定長，あるいは質問ごとに過去フレームを検索するとは書かない．

- §2.1 “Online assistants must instead retain evidence from observed prefixes even when its relevance to future queries is unknown.”
- 和訳　オンラインのアシスタントは，将来の質問との関連性が分からない段階でも，それまでに観測した範囲から根拠を保持する必要がある．

### [補・Zhang et al. MORSE（arXiv 2611.30011）](https://arxiv.org/abs/2611.30011)

失敗の分析と外部の文献・コードの探索を通じて記録・検索方法を改良する．容量制限と一度きりの観測を同時に扱う．質問未知はこの抜粋の直後に明記．同じ問題設定を示す文献が十分なら追加しなくてもよい．

- Abstract “A streaming video system must decide in a single pass what evidence to retain under bounded frame storage”
- 和訳　ストリーミング映像を扱うシステムは，保存できるフレーム数に制限がある中で，一度の走査でどの根拠を保持するか決める必要がある．

### [主・Sun et al. DeltaStreamer（arXiv 2610.19849）](https://arxiv.org/abs/2610.19849)

差分に着目した記録と過去フレームの再確認を組み合わせる．再確認の手段がないときに限って不可逆性を説明できる．提案手法自体には再確認の手段がある．

- Introduction “Without a mechanism to revisit the original frame, details omitted during observation cannot be recovered when a later question makes them relevant.”
- 和訳　元フレームを再確認する仕組みがなければ，観測時に省いた細部が後の質問で必要になっても復元できない．

### [補・Choi et al. ReSQue（arXiv 2611.41446）](https://arxiv.org/html/2611.41446v1)

キャッシュの更新と過去トークンの退避・破棄に関する研究．不可逆性をKVの単位で述べたい場合に限定する．

- §4.1 “the cache changes as new tokens arrive and earlier ones are evicted irreversibly”
- 和訳　新しいトークンが届き，古いトークンが不可逆的に追い出されるにつれてキャッシュが変化する．

## 第1段落 ｜ 応用例と需要

### [主・Wang et al. S-EMBER（arXiv 2607.02689）](https://arxiv.org/abs/2607.02689)

スマートグラスで撮影した一人称映像から過去の情報を検索するベンチマーク．実機の利用例に適する．普及の時系列変化まではこの抜粋で言えない．

- Abstract “organic activity captured via Ray-Ban Meta smart glasses”
- 和訳　Ray-Ban Metaスマートグラスで撮影した自然な活動．

### [補・Grauman et al. Ego4D（CVPR 2022）](https://ego4d-data.org/)

一人称映像のエピソード記憶タスク．鍵の例を採る理由．オンライン処理の根拠はS-EMBERやReKVで別に示す．

- 公式サイト Episodic Memory “remind a user where they left their keys”
- 和訳　利用者が鍵をどこに置いたかを思い出せるようにする．

### [主・Yao et al. TimeChat-Online（ACM MM 2025）](https://doi.org/10.1145/3746027.3754839)

冗長な視覚トークンの削減による効率化．ライブ配信サービスの成長に明示的に言及．[著者版](https://arxiv.org/abs/2504.17343)．

- Abstract “The rapid growth of online video platforms, particularly live streaming services, has created an urgent need for real-time video understanding systems.”
- 和訳　オンライン動画プラットフォーム，特にライブ配信サービスの急成長により，リアルタイム映像理解システムが急務となっている．

### [主・Yang et al. CatchLive（CHI 2022）](https://doi.org/10.1145/3491102.3517461)

配信内容と視聴者の反応を使った途中参加者向けの要約．途中までの調理工程の確認は卒論での例示．自然言語の質問応答を評価したとは書かない．

- 発表概要 “Viewers who join in the middle often want to understand what happened in the stream.”
- 和訳　途中から参加する視聴者は，配信で何があったかを知りたいことが多い．

### [補・Zeng et al. StreamForest（NeurIPS 2025）](https://proceedings.neurips.cc/paper_files/paper/2025/hash/6dd91fec726dbed8915a1fbadd91d1d2-Abstract-Conference.html)

ストリーミング映像を扱うMLLMの研究．オンライン処理への期待を示す．

- §2 “users increasingly expect MLLMs to support online processing and real-time interaction.”
- 和訳　利用者はMLLMにオンライン処理とリアルタイムの対話をますます期待している．

### [主・Zhang et al. QueryStream（ICLR 2026）](https://proceedings.iclr.cc/paper_files/paper/2026/hash/0b17d256cf1fe1cc084922a8c6b565b7-Abstract-Conference.html)

効率的なストリーミング映像理解の動機．需要の対象はリアルタイム対話．VideoQA単独の需要増加を示す統計ではない．

- Abstract “The increasing demand for real-time interaction in online video scenarios necessitates a new class of efficient streaming video understanding models.”
- 和訳　オンライン映像におけるリアルタイム対話の需要の高まりから，新たな効率的ストリーミング映像理解モデルが必要になっている．

## 第2段落 ｜ VLMの構成と適用例

### [主・Maaz et al. Video-ChatGPT（ACL 2024）](https://aclanthology.org/2024.acl-long.679/)

各フレームの特徴を抽出し，空間・時間方向の集約と線形射影を行う．視覚エンコーダの説明に使う．

- モデル構成 “The visual encoder encodes the T frames independently as a batch of images and produces frame-level embeddings”
- 和訳　視覚エンコーダはT枚のフレームを画像バッチとして個別に符号化し，フレームごとの埋め込みを出力する．

### [主・Li et al. LLaVA-OneVision（arXiv 2408.03326）](https://arxiv.org/html/2408.03326v1)

SigLIPの特徴をMLPで言語側の埋め込み空間へ写す．視覚特徴とLLMに入力する視覚トークン列との関係を示す．

- §3 “to project image features into the word embedding space, yielding a sequence of visual tokens”
- 和訳　画像特徴を単語の埋め込み空間に射影して，視覚トークン列を得る．

### [主・Lin et al. Video-LLaVA（EMNLP 2024）](https://aclanthology.org/2024.emnlp-main.342/)

画像と動画の表現をそろえ，共通の射影層を通す．全モデルがフレームを独立に処理すると一般化しない．

- §3 “The unified visual representation is fed into LLM after passing through a shared projection layer.”
- 和訳　統一された視覚表現は，共通の射影層を経てLLMに入力される．

### [主・Xiong et al. StreamChat（ICLR 2025）](https://proceedings.iclr.cc/paper_files/paper/2025/hash/ad2fa437f7c23e4e9875599c6065d18a-Abstract-Conference.html)

ストリーミング映像へのVLMの適用例．VLMの構成を示す先の3本とは引用の役割が違う．

- §3 “Given streaming broadcast video and timestamped questions as input, STREAMCHAT is designed to efficiently perform reasoning and deliver accurate answers across multiple rounds.”
- 和訳　配信映像と時刻付きの質問を入力し，複数回のやり取りで効率的に推論して正確に答えるよう設計されている．

## 第3段落 ｜ 処理設定と時間制約

### [主・Zhong et al. OnlineTAS（NeurIPS 2024）](https://proceedings.neurips.cc/paper_files/paper/2024/hash/6c6c5fccf3c8661fcae219be7ca226f7-Abstract-Conference.html)

オンライン動作セグメンテーション．未来フレームを使えるオフライン処理との比較に用いる．第2章のVideoQA以外の例にもなる．

- オンライン設定の説明 “The online setting uses only frames up to the current prediction time t, without access to future frames.”
- 和訳　オンライン設定では，未来のフレームにはアクセスせず，予測時刻tまでのフレームだけを使う．

### [主・Niu et al. OVO-Bench（CVPR 2025）](https://doi.org/10.1109/CVPR52734.2025.01761)

オンライン映像理解の評価．質問時刻までの動画を用意する評価と，システムが実際に逐次記録する処理とを区別する．

- オンライン映像理解の説明 “online video understanding demands models to process video streams sequentially, making decisions based on current and past information.”
- 和訳　オンライン映像理解では，映像を逐次処理し，現在と過去の情報に基づいて判断することが求められる．

### [主・Kim et al. 2PESNet（Pattern Recognition 2022）](https://doi.org/10.1016/j.patcog.2022.108871)

時間方向の動作区間検出．入力の長さが未知という条件に使える．第2章の動画像認識の例にも適する．

- Introduction “Understanding streaming video takes the unknown length of video as input, and uses only past and current frames to understand videos.”
- 和訳　ストリーミング映像理解では長さが未知の映像を入力とし，過去と現在のフレームだけを使って映像を理解する．

### [補・EventMemAgent（arXiv 2602.15329）](https://arxiv.org/abs/2602.15329)

イベント単位の記憶を用いる研究．onlineという語で上限のない入力も扱う用例．用語の境界が全論文に共通とは書けない．

- Abstract “Online video understanding requires models to perform continuous perception and long-range reasoning within potentially infinite visual streams.”
- 和訳　オンライン映像理解では，無限に続き得る映像に対して継続的な知覚と長期的な推論が求められる．

### [主・Zhang et al. Flash-VStream（ICCV 2025）](https://doi.org/10.1109/ICCV51701.2025.01957)

処理の因果性とは別に応答時間を課す例．1秒は著者らの基準．本稿ではリアルタイム性を要件に含めない．

- real-time の定義 “we define a video language model (VLM) as real-time if it can respond to user queries within one second.”
- 和訳　利用者の質問に1秒以内に応答できる動画言語モデルをリアルタイムと定義する．

## 引用候補と保留理由

以下は引用先の候補．本文に採用する前に該当箇所の原文と和訳を補う．

|対象|候補|確認すること|
|---|---|---|
|VideoQAの定義|[Bridge to Answer](https://openaccess.thecvf.com/content/CVPR2021/html/Park_Bridge_To_Answer_Structure-Aware_Graph_Interaction_Network_for_Video_Question_CVPR_2021_paper.html)，[IntentQA](https://openaccess.thecvf.com/content/ICCV2023/html/Li_IntentQA_Context-aware_Video_Intent_Reasoning_ICCV_2023_paper.html)，[Coarse to Fine Frame Selection](https://openaccess.thecvf.com/content/ICCV2023W/MMFM/html/Nuthalapati_Coarse_to_Fine_Frame_Selection_for_Online_Open-Ended_Video_Question_ICCVW_2023_paper.html)|構造的推論，意図推論，オンライン自由回答の例．最後はICCVワークショップ．一般定義の直接の記述を確認する|
|LLMの例|[GPT-3](https://proceedings.neurips.cc/paper/2020/hash/1457c0d6bfcb4967418bfb8ac142f64a-Abstract.html)，[Llama 3](https://arxiv.org/abs/2407.21783)|LLMの代表例としてのみ使う．各VLMの実際のバックボーンはモデル論文で確認|
|記録形式の比較|M3-Agent，InfiniPot-V，Video-SALMONN系，Memory as Weights|テキスト記録，視覚特徴，KV，重み更新を区別．容量が固定か，別途元映像が必要かを確認|
|記録の欠落|Video-EMem，Imprint，EGSD，CapMem|細部の欠落，反復イベントの集約，実体の被覆率，テキストと動画の比較はそれぞれ異なる評価．誤答原因の断定は保留|
|質問と根拠の距離|[MemInStream](https://arxiv.org/abs/2611.15640)|図4の距離の定義，区間数と正答率の関係を確認．Counting全般への一般化は別途検証|

## 第5段落の構成案（2026-12-28）

第4段落の「何を保持し，どう参照するか」を受けて，SVMemAgent（到着時にフレームを選択），ReKV（保存したKVを質問に応じて検索），OneStreamer（直近の視覚トークンと蓄積したテキストを併用）を対比する．いずれも保存済みの情報の利用と元映像への再アクセスを区別して読む．

[OneStreamer §3，図3とPHCMの説明](https://arxiv.org/html/2610.01762v1) では，視覚トークンを直近Nフレーム分に限定し，短い区間の物体・動作・状態変化や，完了したイベントの要約を区間に対応付けて記録する．元のフレームが直近の範囲から外れた後にも記述を残すため，過去のイベントを参照できる．次段落でCountingへ移る場合，個々のイベントの発生を記録から区別できるかを検討する．記録からの欠落が誤答の原因だとはこの論文だけでは断定できない．

### OneStreamerを選ぶ理由（案A）

[§5.2 Finding 1・表2](https://arxiv.org/html/2610.01762v1#S5.SS2)では，同一の学習済みモデルと直近16フレームを用い，生成した記録を後で使えるよう保持するかだけを変えている．OVO-Bench BackwardのASIは63.5から71.6，EPMは62.0から62.6へ向上した．付録E.2表18では記録の種類も比較している．これらはテキスト記録の有用性を示す．Counting固有の改善や誤答原因は別途検証する．

本研究での選定理由は，直近の視覚情報とそれ以前のテキスト記録が分かれているため，既存の記録を維持したまま過去のフレームを追加で保持・参照する効果を比較しやすいこと．これは研究設計上の判断．

### 第5段落で比較する3手法の詳細（2026-12-28）

- [SVMemAgent §3.1–3.2・図2](https://arxiv.org/html/2609.18540v1#S3.SS1) は画像内容と時刻を別々に処理し，両者のスコアを組み合わせる．新規フレームの破棄を先に判定し，残すなら交換先を選択．§3.1 の “When the query arrives at an arbitrary timestamp” は「任意の時点で質問が届くと」の意．その時点での最大K枚と質問をVideoLLMへ渡す．
- [ReKV §3・図2](https://arxiv.org/html/2503.00540v1#S3) は “All video KV-Caches are stored for future retrieval.”（映像のKVキャッシュは後の検索に備えてすべて保存する）．外部検索はCLIP系の特徴，内部検索は層ごとにフレームのKeyと質問のQueryをそれぞれ平均したベクトルで類似度を計算．回答に使うKV量を絞っても保存総量は増える．
- [OASIS §3.1–3.2・式1，5，6](https://arxiv.org/html/2604.17052v1#S3.SS1) はテキストとキーフレームを併用する．区間ごとの要約と代表画像を階層化する．第1段階では直近の2種類のフレーム列，最上位の要約，対話要約を使う．不足時は検索文を生成し，要約の埋め込みで関連区間を選び，保存したキーフレームと関連する過去のQAを追加する．テキストだけで過去を参照する例として扱わない．

## 更新履歴

- 2026-12-28　第5段落の構成案とOneStreamerの根拠を追記．

- 2026-12-28　第4段落の再検討案と7本の前後関係・手法・実験の読み方を追記．

- 2026-12-28　初版．第1〜4段落の引用根拠と第5段落以降の候補を整理．第4段落では保存時と回答時の制約を分離．
