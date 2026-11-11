---
date: 2026-11-12
project: agentic-streaming-videoqa
topic: 証拠が質問から離れていて、その距離が分かる streaming 動画QAベンチの調査
status: draft
tags: [benchmark, streaming, long-range-evidence, survey]
---

# 証拠が離れていて距離が分かる streaming ベンチ（2026-11-12 調査）

- 依頼: 林（2026-11-12 夜）「証拠が離れた位置にあって、どれだけ離れているのかもしっかり分かる streaming のベンチを調べてきてほしい」
- 調べた人: AI（Claude のサブエージェント）。10/18 の調査（[secretary/notes/brainstorm/2026-10-18-long-range-evidence-benchmark-online-methods.md](../../../../secretary/notes/brainstorm/2026-10-18-long-range-evidence-benchmark-online-methods.md)）を原文で確かめ直し、新しいものを足した
- 確かさの印: [注釈で確認] 注釈ファイルを取得して集計 / [原文抽出] arXiv HTML・GitHub・HF を要約ツール経由で読んだ（数値は PDF で見直すこと） / [API確認] HF・GitHub の API / [検索] 検索結果だけ / 未確認
- メインの AI の再確認（2026-11-12 04:15）: RIVER Retro-Memory の注釈（1,488 行）を自分で集計し直した。4 区分とも 372 問で、**4 区分の質問はすべて同じ 372 問**。証拠の終わり→質問の時刻は short 15.0〜30.0 秒（中央値 22.9）、medium 30.0〜59.8（45.7）、long 301.6〜898.7（599.6）、very_long 1,806〜3,580（2,343）。証拠の長さの中央値 10 秒。動画 91 本（LVBench 1,448 行・LongVideoBench 28 行・Vript-RR 12 行）

## 結論（上位 3 候補）

条件: OneStreamer-4B（テキスト記録あり）を、直近の画像 0 枚または 1 枚で評価する。

1. **RIVER Retro-Memory**（ICLR 2026、arXiv 2603.03985）
   - 同じ 372 問を、証拠からの間隔を変えて 4 回聞く（short 15–30 秒 / medium 30–60 秒 / long 5–15 分 / very long 30–60 分）[注釈で確認]。問題の中身を固定して距離だけ変えられる
   - 1 問ごとに `question_time` と証拠区間 `time_reference` [注釈で確認]
   - 4 択（LongVideoBench 由来の 28 問は 5 択）。1,488 評価、91 本、約 104 時間
   - 注釈は HF `nanamma/RIVER`・GitHub `OpenGVLab/RIVER`（gated なし、データのライセンスの記載なし）[API確認]。動画は LVBench（本体は YouTube ID だけ。第三者の HF ミラー `AIWinter/LVBench` 約 61.8GB）。LongVideoBench の 7 本は手元にある
   - 別の論文（arXiv 2606.20726）が Qwen3-VL-4B を評価: 区分別 0.46 / 0.43 / 0.44 / 0.32（オフライン評価）[原文抽出]
   - 弱点: 最大の間隔は約 1 時間。一人称ではない
2. **EgoLifeQA**（arXiv 2503.03803）
   - 1 問ごとに `query_time` と `target_time` [注釈で確認]。A1_JAKE の 500 問のうち単一の証拠時刻を持つ 463 問で、間隔は約 4.9 分〜138.5 時間（中央値 5.9 時間）。3–30 分 75 問、30 分–12 時間 214 問、12 時間以上 174 問
   - 4 択。HF `lmms-lab/EgoLife`（MIT、gated なし）。A1_JAKE の動画は約 101.6GB [API確認]
   - 弱点: 音声が要る問題 202/500、人の名前が要る問題 318/500。画像だけで解ける 298 問に絞る必要がある。streaming の公式の評価手順はない
3. **S-EMBER**（arXiv 2607.02689、Meta）
   - 1 問ごとに `question_time`・`answer_start_time`・`answer_end_time`、grounding 側には `memory_recency`（証拠から質問までの秒数）[原文抽出]。公式コードは入力を質問時刻で切る
   - 5 択、9,448 問、3,141 本、388 時間。HF `facebook/S-EMBER`（gated、CC BY-NC、396GB）。公式コードに Qwen3-VL-4B のスクリプトがある
   - 弱点: 動画は 5〜20 分なので、間隔は最大 20 分ほど

外した有力候補（今は動かせない）: EGOSTREAM（注釈が "coming soon"）、EgoProbe（"will be released"、URL なし）、APM-Bench（注釈が準備中）

## 一覧表

| ベンチ | 採録先 / arXiv | 質問の出し方 | 証拠の距離の分かり方 | 規模 | 形式 | 公開状況 | 評価された streaming モデル |
|---|---|---|---|---|---|---|---|
| **RIVER Retro-Memory** | ICLR 2026 / 2603.03985 | 時刻つきの質問。過去だけを使う | 1 問ごとに証拠区間＋質問時刻。同じ問題を 4 つの間隔で聞く | 372 問×4、91 本、約 104 時間 | 4 択（一部 5 択） | 注釈公開。動画は LVBench（YouTube ID、HF ミラー約 62GB） | Flash-VStream、VideoLLM-Online（論文）。Qwen3-VL-2B〜32B・StreamingVLM など（2606.20726、オフライン） |
| **EgoLifeQA** | CVPR 2025（未確認）/ 2503.03803 | 質問時刻あり。streaming の公式手順なし | 1 問ごとに query_time と target_time。約 4.9 分〜138.5 時間 | 500 問、7 日分、約 101.6GB | 4 択 | HF で MIT | 公式の評価は未確認 |
| **S-EMBER** | 記載なし / 2607.02689 | 質問時刻までだけ（コードが切る） | 1 問ごとに証拠区間・question_time・memory_recency。0–30 秒〜8 分超で区分 | 9,448 問、3,141 本、388 時間 | 5 択 MCQ ほか | HF で gated、CC BY-NC、396GB。コード公開 | 専用の streaming モデルなし。Qwen3-VL 4/8/32B、キャプションを使う Socratic |
| EGOSTREAM | NeurIPS 2026（プロジェクトページ）/ 2605.31557 | 質問時刻で初めて見せる | 証拠の時刻＋7 区分（0 秒〜8 時間超） | 2,250 問→8,528 評価 | 4 択 | **注釈未公開**。動画は Ego4D などの許諾が必要 | Qwen3-VL-8B 上の KV メモリ方式 |
| EgoProbe | 記載なし / 2610.17128 | 指定時刻に初めて見せる | 質問時刻−証拠の終わり。4 区分、31.6 秒〜138.5 時間 | 2,366 問、671 本 | 4 択 | **未公開** | 10 本（StreamForest、VST、MEMO、EventMemAgent など） |
| APM-Bench | 記載なし / 2609.37559 | 過去の回の記憶＋今の回 | 証拠の位置（日・回・時刻）。セッション数で集計 | 2,719 問、104 本の連続記録 | 4/5 択ほか | 動画は HF（322GB）。**注釈未公開** | OASIS、HERMES、StreamForest、ReKV、VST。テキスト要約メモリの条件あり |
| StreamArena | 記載なし / 2608.05703 | 質問時刻より前だけ | 質問・証拠ごとに時刻。中央値 12.1 分、30 分超 20.6% | 3,646 問（過去を問う 877）、243 本 | **自由記述**（Gemini 採点） | 注釈 CC BY 4.0、動画は YouTube ID | AURA、MiniCPM-o-4.5、VST、StreamForest、ThinkStream |
| OmniStarPro | 2606.17798 | 未来を見ない | 証拠の時刻と記憶の長さ。<10 分 / 10–30 分 / >30 分 | 記憶の問題 12,704 問 | 生成＋GPT-4o 採点 | GitHub `sotayang/LiveStarPro` | VideoLLM-online、MMDuet、LiveStar |
| TeleEgo | 2510.23981 | 証拠の終わりの時刻に質問 | 間隔は 0（離れた位置で聞く設計ではない） | 3,291 問 | 選択・二値・自由記述 | GitHub あり | MiniCPM-o |
| EgoMemReason | 2605.09874 | オフライン | 平均約 26 時間さかのぼる | 500 問（EgoLife） | 選択式 | GitHub あり | StreamingVLM のみ |
| EgoMonth | 2608.13113 | オフライン | 間隔の注釈なし | 1,443 問 | 4 択 | 研究用のみ | なし |
| 参考: OVO-Bench Backward / StreamingBench / LongVideoBench / OVBench | — | streaming（LVB はオフライン） | 証拠の時刻なし（StreamingBench は粗い区間だけ。LVB の `position` は意味が未確定） | — | 選択式 | 手元にある | — |

## 補足（確認した箇所）

- **RIVER**（arXiv HTML 3.1・3.2・3.4・4.1 節、表2・表4 [原文抽出]）: 表4 の MC（short → very long）は GPT-4o 63.26 → 52.21、VideoChat-Flash 43.92 → 38.12、Flash-VStream 28.73 → 26.52。キャプション・テキストのメモリの方法は評価されていない。同じ質問の `question_time` だけを 4 つに変えていることは本文に明記がない（付録 A.1 は「証拠の後にランダム」）
- **EgoLifeQA**（`EgoLifeQA_A1_JAKE.json` を集計 [注釈で確認]）: 種類は EventRecall 126 / EntityLog 125 / RelationMap 125 / TaskMaster 63 / HabitInsight 61。最大間隔 138.5 時間は EgoProbe の最大間隔と一致（EgoProbe は A1_JAKE を元にしていると見られる。推論）
- **S-EMBER**（arXiv HTML、GitHub の README と `data/README.md` [原文抽出]）: 間隔別は両端だけ本文にある。Gemini 3.1 Pro 50.3%（0–30 秒）→ 29.2%（8 分超）、Qwen3-VL-32B 28.7% → 11.5%。MCQ で Socratic（GPT-4o のキャプションから答える）31.21%、映像なし 20.17%
- **EGOSTREAM**（arXiv HTML v3 [原文抽出]）: 7 区分 0 / 0–5 秒 / 5–30 秒 / 30 秒–3 分 / 3–30 分 / 30 分–8 時間 / >8 時間。キャプション・テキストのメモリは評価されていない。映像なしの基準 25.42%
- **EgoProbe**（arXiv HTML [原文抽出]）: 元データは Ego4D（QaEgo4D）と EgoLife の A1_JAKE。VST 53.99 / 50.55 / 44.03 / 39.00、MEMO 46.01 / 54.68 / 43.62 / 40.00（Short → Ultra-long）
- **APM-Bench**: テキスト要約をメモリにする条件あり（各回の終わりに要約）。Gemini 3.6 Flash 53.54、Qwen3.8-27B 42.38 [原文抽出]
- **ProtoKV**（ICML 2026、arXiv 2606.26762 [原文抽出]）: ベンチではなく評価の作法。既存の質問時刻を Δ 分だけ後ろにずらす（delayed-query protocol）。手元の OVO-Bench Backward に応用できるが、距離は「少なくとも Δ」という下限しか分からない
- OneStreamer（2610.01762）への言及は、どのベンチの論文にも見つからなかった（読めた範囲で）
- 検索だけ: EgoSAT（2606.24422、セッション約 5 分で短すぎる）

## 実験計画への示唆（AI の意見）

- 最初は RIVER Retro-Memory。「直近 0 枚 or 1 枚＋記録」で 4 区分を比べれば、記録が持つ情報の量が距離でどう減るかを直接測れる。LongVideoBench の 7 本は手元にあるので配管の確認に使える
- 2 本目は EgoLifeQA の画像だけで解ける 298 問（数時間〜数日の距離）
- 計算量は未確認: RIVER は約 104 時間。OneStreamer の記録づくりは 4fps で 1 秒ごとに更新するので、処理速度の実測が要る

## 参考 URL

- RIVER: https://arxiv.org/abs/2603.03985 / https://github.com/OpenGVLab/RIVER / https://huggingface.co/datasets/nanamma/RIVER
- RIVER で Qwen3-VL-4B を評価した論文: https://arxiv.org/abs/2606.20726
- LVBench: https://huggingface.co/datasets/zai-org/LVBench / ミラー https://huggingface.co/datasets/AIWinter/LVBench
- EgoLife: https://arxiv.org/abs/2503.03803 / https://huggingface.co/datasets/lmms-lab/EgoLife
- S-EMBER: https://arxiv.org/abs/2607.02689 / https://github.com/facebookresearch/S-EMBER / https://huggingface.co/datasets/facebook/S-EMBER
- EGOSTREAM: https://arxiv.org/abs/2605.31557 / https://github.com/coai-iplab/EgoStream
- EgoProbe: https://arxiv.org/abs/2610.17128
- APM-Bench: https://arxiv.org/abs/2609.37559
- StreamArena: https://arxiv.org/abs/2608.05703
- LiveStarPro / OmniStarPro: https://arxiv.org/abs/2606.17798
- TeleEgo: https://arxiv.org/abs/2510.23981
- EgoMemReason: https://arxiv.org/abs/2605.09874
- EgoMonth: https://arxiv.org/abs/2608.13113
- ProtoKV: https://arxiv.org/abs/2606.26762
