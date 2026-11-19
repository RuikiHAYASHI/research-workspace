---
date: 2026-11-20
project: agentic-streaming-videoqa
topic: Step 7 厳選 30 問で、8B に証拠の場所を探させ、time・SigLIP・記録と比べる
status: approved
tags: [spec, evidence, qwen3-vl-8b, siglip, viewer, streamingbench, onestreamer]
---

# Step 7: 厳選 30 問で、証拠の場所と「記録に書かれているべき文」を確かめる

- 全体: [計画の全体](2026-11-19-stm-00-overview-spec.md)
- 林の指示（2026-11-20 未明）: 30 問ほどを厳選し、8B に証拠の場所を挙げさせ、`time`・SigLIP と比べ、林が確かめて 11/20 の MTG に持っていく。さらに、8B の証拠の場所で「記録に書かれていないといけない文」を出し、OneStreamer の再現で書かれた記録（Observe）に載っているかを確かめる。これを 1 つの実験の塊とする。最終形は、30 問をビューアから Notion に埋め込める HTML にすること
- 背景: これまでの 8B（実験 3 の段 1）は、`time` の区間の映像だけに正解も見せたので、区間の外の証拠は原理的に見つけられず、88% の問題で「答えられる」と甘く判定した（[振り返り](../materials/2026-11-20-short-term-memory-week-review-mtg-materials.md) §2.3）
- 承認（2026-11-20 02:10）: 林が計画を承認し、実装と 1 問の試走（7.3）までを許可した。**30 問の実行（7.4）は、林が試走の出力と指示文を見てから決める**
- 林と決めたこと（2026-11-20 01:55）: 問題は SigLIP 計算済みの 50 問からサブタスクごとに 3 問。8B は正解を隠して区切りごとに答えさせ、当たった区切りを証拠とする。範囲は SigLIP と同じで 10 秒の区切りを 5 秒ずつずらす。記録との比較は LLM の判定と林の目視の両方

## 問い

1. 8B が「答えを選べる」と示した場面（証拠）は、`time` の区間と重なるか。質問の時刻からどれだけ前か
2. SigLIP の山は、8B の証拠と同じ場所を指すか
3. 林の目視（`time` は証拠か）と、8B の証拠は合うか
4. 証拠の場面で「記録に書かれているべき事実」は、OneStreamer が質問の時刻までに書いた記録に載っているか

## 対象の問題（30 問）

- 元: `configs/experiments/clip_sample.json` の 50 問（SigLIP・CLIP 計算済み）
- サブタスク 10 種類 × 3 問。各サブタスクの中で、次の順で選ぶ
  1. 林が目視した問題（`annotations/streamingbench_evidence_check.jsonl` の最後の行が有効）。判定（はい・一部・いいえ・分からない）がばらけるように
  2. `time` と直近 16 枚の重なり方（0%・一部・100%）がばらけるように
  3. 残りは種 0 で無作為
- 出力: `configs/experiments/step7_sample.json`（問題ごとに、選んだ理由を付ける）。スクリプト `analysis/select_step7_samples.py`

## 段 1: 証拠の場所（正解を見せない）

- 範囲: 動画の 0 秒から max(質問の時刻 t, `time` の終わり e) まで（SigLIP と同じ）
- 区切り: 10 秒の区切り [a, a+10] を 5 秒ずつずらす（a = 0, 5, 10, …）。1 fps で 11 枚。最後の区切りは範囲の終わりで切る
- モデル: Qwen3-VL-8B-Instruct（`paths.yaml` の `qwen3_vl_8b`）、温度 0
- 画像の大きさ: 1 枚 416×224（`max_pixels` 100,352、1 枚 91 トークン）。**OneStreamer が記録を書くときと同じ大きさ**（2026-11-20 に確かめた。公式の `configs/streamingbench.json` の caption が `max_pixels` 100,352 で、`caption_video.py` が `smart_resize` で縮める。30 問の元の動画 1920×1080・1280×720・640×360 は、どれも 416×224 になる）。OneStreamer が答えるときの直近 16 枚だけは元の大きさ（`source_pixels`）
- 指示文 `prompts/evidence_locate_v1.txt`（下書き。林が確かめる）:

```text
You are watching a video. The frames below are one per second from {a}s to {b}s of the video.
Imagine these frames are what you have just seen, and the question below is asked now.

Question: {question}
Options:
{options}
E. Cannot be determined from these frames.

Reply with JSON only, in this format:
{"answer": "A" | "B" | "C" | "D" | "E", "seconds": [seconds where the key visual information is visible], "reason": "one short sentence describing what you saw"}
```

- 判定: 区切りの答えが正解 → 「証拠」、E → 「分からない」、ほかの選択肢 → 「誤り」。区切りの終わりが t より後のものは「t より後」の印を付ける
- 証拠の区間: 「証拠」の区切りのうち、重なる・隣り合うものをつないだもの

## 段 2: 記録に書かれているべき事実（正解を見せる）

- 対象: 段 1 の「証拠」の区切りのうち 1 つ。終わりが t 以前で t に一番近いもの。なければ、t より後で一番早いもの（印を付ける）。「証拠」が 1 つもない問題は段 2 をしない
- 指示文 `prompts/evidence_caption_v1.txt`（下書き）:

```text
The frames below are one per second from {a}s to {b}s of a video.
Question: {question}
Options:
{options}
Correct answer: {answer}

List the visual facts in these frames that a written record of the video must contain, so that someone who reads only the record (not the video) can choose the correct answer.
Reply with JSON only, in this format:
{"facts": ["short factual sentence", ...], "seconds": [seconds where each fact is visible]}
Use 1 to 3 facts. Each fact must describe what is visible (people, actions, objects, colors, positions, text, counts), not the option letter.
```

## 段 3: 記録に載っているか

- LLM の判定: 実験 3 と同じ指示文 `prompts/evidence_judge_v1.txt` で、段 2 の事実ごとに、OneStreamer の記録（本番の、質問の時刻 t までの Observe と Summary 全部。行番号・時刻付き）に contained / partial / absent と行番号を出させる（8B、テキストだけ）
- 林の目視: ビューアで、段 2 の事実の隣に、証拠の区切りの前後 10 秒の Observe を並べる

## まとめる数（`analysis/step7_summary.py` → `summary.md`）

問題ごと:
- 区切りの数と、証拠・分からない・誤りの数
- 証拠の区間と `time` の区間が重なるか。証拠が直近 15 秒（[t−15, t]）に入るか。t から一番近い証拠までの秒数（t より後なら負）
- SigLIP の「質問＋正解」の山（上位 3 つ）が証拠の区間に入るか
- 林の目視（`time` は証拠か）と、8B の証拠が `time` と重なるかの突き合わせ
- 段 3 の判定（事実ごと）と、使った行が証拠の区切りの前後 10 秒に入るか

全体: 上を数えた表（サブタスク別も）

## ビューア

- 一覧: 「Step 7 の 30 問」の絞り込み。サブタスクを日本語の短い名前と一言の説明で出す（例: Object Recognition → 物体「画面の中の物を聞く」、Counting → 回数「これまでに合計何回か」）。サブタスクごとにまとめて並べる
- 詳細のタイムライン: `time` の区間・直近 15 秒・質問の時刻に加え、段 1 の区切りの結果（証拠・分からない・誤りを色分け）、SigLIP の山、林が記入した本当の証拠の秒を同じ横軸に重ねる。区切りをクリックするとその秒へ飛ぶ
- 段 1 の各区切りの答えと理由（表、畳める）、段 2 の事実、段 3 の判定と、証拠の前後 10 秒の Observe を横に並べる
- 記入欄（自動保存 → `annotations/streamingbench_step7_check.jsonl`）: 「8B の証拠は正しいか」（はい・一部・いいえ・分からない）、「事実は記録に載っているか」（はい・一部・いいえ）、メモ。既存の `time` の記入欄（本当の証拠の秒を含む）はそのまま使う

## Notion に埋め込める HTML（最終形）

- 30 問分を、ビューアと同じ見た目の静的な HTML に書き出す（データを埋め込み、サーバーなしで開ける）
- 置き場所（Notion の埋め込みは URL が要る）と、動画を入れるか（大きさ）は、7.7 に入る前に林と決める。11/20 の MTG にはビューアで持っていく

## Microsteps

- [x] 7.1 30 問の選び方（`analysis/select_step7_samples.py`、`step7_sample.json`）（b47d16e）
- [x] 7.2 段 1・段 2・段 3 のスクリプト（`experiments/evidence_locate.py`）と指示文 2 つ。1 問 1 行で書き足し、続きから再開。区切りの作り方と証拠の区間のつなぎ方の test（c5cb1af）
- [x] 7.3 1 問で試走し、出力を林に見せる（0352、`outputs/step7-smoke/`。23 区切り、1 区切り 3.6 秒、GPU メモリ最大 17 GB）
- [x] 7.4 30 問を GPU 0〜3 で回す（tmux）（林が 02:05 に許可。02:17〜02:41。最初は区切りごとの seek が遅かったので、問題ごとに先頭から 1 回だけ順に読むように変えて回し直した。画素は同じ）
- [x] 7.5 まとめ（`analysis/step7_summary.py`）（e2168d2）
- [x] 7.6 ビューアの強化（絞り込み、サブタスクの説明、タイムラインの重ね書き、段 1〜3 の表示、記入欄）（936d8c6。headless の Firefox で表示を確かめた）
- [ ] 7.7 Notion 用の静的な HTML（置き場所を決めてから）
- [x] 7.8 research-workspace に記録（[実験の記録](../experiments/2026-11-19-short-term-memory-and-evidence-distance.md) の Step 7）

## 成功条件（実装）

- 区切りの作り方とつなぎ方の test が通る
- 30 問すべてで段 1 の出力が残る（JSON として読めない出力も生の文を残し、数を報告する）
- ビューアで、30 問の絞り込みと、タイムラインの重ね書き・段 1〜3 の表示・記入が動く（ブラウザで確かめる）

## 見込み

- 範囲の中央値はおよそ 4 分 → 1 問 50 区切りほど。1 回 3〜5 秒として、30 問で 4 GPU なら 20〜30 分

## 注意・対象外

- 4 択なので、区切りの答えが偶然当たることがある（E を足して減らす）。動画のどこでも分かる問題（天気など）は、多くの区切りが「証拠」になる。どちらも結果の読みで扱い、ここでは直さない
- 証拠の場所を使った手法や、全 2,500 問への拡大は対象外
- 指示文は第 1 版。林が試走（7.3）を見て直す
