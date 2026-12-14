---
date: 2026-12-14
project: agentic-streaming-videoqa
type: experiment
status: completed
topic: チートありの Counting（映画の差し込みの回数）で試したプロンプト 12 版の設定と結果のまとめ。プロンプトの中身と組み合わせ、注釈の外で yes・中で no と言った頻度を版ごとに並べた
---

# チートありの Counting: プロンプト 12 版の設定と結果のまとめ（2026-12-14）

StreamingBench の Counting のうち「講義の中で映画のクリップが何回差し込まれたか」を聞く 170 問（33 本）を対象に、2026-12-13〜14 に試したプロンプトをまとめる。個々の実験の記録は末尾の「元の記録」にある。

## 1. 手法（どの版も同じ）

- 質問の時刻より前の動画を 1 秒に 1 枚取り出し、1 枚ずつ（前のフレームや過去の答えは渡さない）Qwen3-VL-4B-Instruct に渡して yes / no で答えさせる
  - 画像は 1280×720 を 416×224 に縮める（337 トークン）。貪欲デコード、出力は 4 トークンまで
- no → yes に変わった回数を数える（最初は no とみなす。ならしはしない）
- 選択肢のうち、数えた回数に一番近いものを選ぶ（ちょうど真ん中なら小さい方）
- 変えたのはプロンプト（user の文）だけ。system はどの版も同じ

**system（全版共通）**

```
You are a frame classifier. Your task is to look at a single frame from a lecture video and decide whether the frame is part of a movie clip inserted into the lecture. Answer with only yes or no.
```

訳: あなたはフレームの分類器です。講義動画の 1 枚のフレームを見て、それが講義に差し込まれた映画クリップの一部かどうかを判断してください。yes か no だけで答えてください。

## 2. プロンプト（user の文）

### 2.1 部品

m1・m4・x1〜x6 は、次の部品をつないで作った（I → B → 問いの順。B と問いの間は空行）。

| 部品 | 英語の全文 | 訳 |
|---|---|---|
| **I**（動画の説明） | About the video: it is a film-studies lecture. A man explains film techniques in front of a whiteboard on an easel. Short excerpts from movies are sometimes inserted into the lecture as examples. | 動画について: 映画学の講義である。男性がイーゼルの上のホワイトボードの前で映画の技法を説明する。例として、映画の短い抜粋がときどき講義に差し込まれる。 |
| **B**（長い説明） | A movie scene is footage from a film: a photographed or animated shot in which actors or animated characters appear in the story world of the film, with cinematic framing and lighting. It is often shown in widescreen with black bars at the top and bottom.<br>The lecture also inserts other material that is not a movie scene: pages of text (including a film script), notes, diagrams, title cards, photos of sets or of filmmaking, and recordings of people teaching or talking to the camera.<br><br>Answer yes if the frame shows a movie scene.<br>Answer no if the frame shows the man explaining in front of the whiteboard, or any other material that is not a movie scene. | 映画の場面とは、映画の映像で、俳優やアニメのキャラクターが映画の物語の世界に現れる、撮影またはアニメのショット（映画らしい構図と照明）。上下に黒い帯のある横長で映ることが多い。<br>講義には、映画の場面ではないものも差し込まれる: 文字のページ（脚本を含む）、メモ、図、タイトルカード、セットや撮影の写真、教えている人やカメラに向かって話す人の映像。<br><br>映画の場面なら yes。ホワイトボードの前で説明する男性、または映画の場面ではないものなら no。 |
| **Qi**（差し込みを聞く問い） | Is this frame part of an inserted movie clip? Answer yes or no. | このフレームは差し込まれた映画クリップの一部ですか？ yes か no で答えてください。 |
| **Qs**（映画そのものを聞く問い） | Is this frame a shot taken directly from a movie, that is, a scene of the film itself as shown in a theater? Pages of text, notes, diagrams, title cards, photos, and people giving a lecture are not. Answer yes or no. | このフレームは、映画からそのまま取ったショット、つまり劇場で上映されるときの映画そのものの場面ですか？ 文字のページ、メモ、図、タイトルカード、写真、講義をしている人は違います。yes か no で答えてください。 |

### 2.2 版と組み合わせ

| 版 | user の文 | 動画の説明 | 説明の中身 | 最後の問い |
|---|---|---|---|---|
| p2（第 2 案） | 下の全文 | あり（I に似た文＋見た目の説明） | 映画ではないものの一覧 | Qi |
| c4（案 4） | 下の全文 | あり（p2 と同じ形） | 映画の場面**かつ**作品名の字幕があれば yes | Qi |
| m1 | I + B + Qi | あり | B | Qi |
| m2 | I + 下の本文 + Qi | あり | 場面の映像で、かつ物語の中の場面なら yes | Qi |
| m3 | I + 下の本文 + Qi | あり | 講義の素材か映画の抜粋かの 2 つに分ける | Qi |
| **m4** | Qs | なし | なし（Qs の中の除外の一覧だけ） | Qs |
| x1 | Qi | なし | なし | Qi |
| x2 | I + Qi | あり | なし | Qi |
| x3 | I + Qs | あり | なし | Qs |
| **x4** | B + Qi | なし | B | Qi |
| x5 | B + Qs | なし | B | Qs |
| x6 | I + B + Qs | あり | B | Qs |

- x1〜x6 と m1・m4 は、I・B・問いの 3 つを「あり / なし」「Qi / Qs」で組み合わせた 8 通り（2 × 2 × 2）になっている

**p2 の全文**

```
About the video: it is a film-studies lecture. A man explains film techniques in front of a whiteboard on an easel. Clips from movies are sometimes inserted into the lecture. In an inserted movie clip, the movie scene usually fills the frame, often with black bars at the top and bottom, and the movie title and year (for example, "Titanic (1997)") appear as a small caption at the bottom of the screen.

Answer yes if the frame shows a scene from a movie.
Answer no if the frame shows the man explaining in front of the whiteboard (even if a movie title is written on the whiteboard), or any other material that is not a movie scene, such as a diagram, a photo, a note, a text card, a demonstration video, a software screen, or a black or blank frame.

Is this frame part of an inserted movie clip? Answer yes or no.
```

**c4 の全文**

```
About the video: it is a film-studies lecture. A man explains film techniques in front of a whiteboard on an easel. Clips from movies are sometimes inserted into the lecture. Every inserted movie clip shows a scene from a movie together with a small printed caption with the movie title and year, such as "Titanic (1997)", centered at the bottom edge of the screen.

Answer yes only if both of the following are true: (1) the frame shows a scene from a movie, and (2) the movie title caption appears at the bottom of the screen.
Answer no in all other cases, including the man explaining in front of the whiteboard (even if a movie title is handwritten on the whiteboard), documents, photos, diagrams, text cards, and black or blank frames.

Is this frame part of an inserted movie clip? Answer yes or no.
```

**m2 の本文**（I と Qi の間）

```
Answer yes only if both of the following are true:
(1) The frame is footage of a scene, not text, a document, a diagram, or a graphic.
(2) The scene is part of the story of a movie: actors or animated characters acting in the world of the film, not a teacher, a lecture, or a photo of a set or a film crew.
Answer no otherwise. The man explaining in front of the whiteboard is no.
```

**m3 の本文**（I と Qi の間）

```
Everything in this video is one of two kinds:
- Lecture material: the man explaining at the whiteboard, and anything prepared to support his explanation, such as scripts, notes, diagrams, title cards, photos, and other teaching videos.
- Movie excerpt: a clip taken directly from a released movie, showing the movie itself as the audience sees it in a theater.

Answer yes if the frame is a movie excerpt. Answer no if it is lecture material.
```

## 3. 実行と物差し

- 実行: 139（A6000、p2）と 143（RTX A4000、ほかの版）。どの版も、yes / no 以外の出力は 0
- 143 と 139 で同じ結果になることを確かめた（p2 の sample_75 で 397 秒すべて一致）。同じ版を 2 回回しても同じ結果になる（m4 の 10 本・4,610 秒がすべて一致）
- 注釈: 林が付けた、差し込み 1 回ごとの区間 [始まり, 終わり]。最初に sample_71〜80 の 10 本、2026-12-14 に残り 23 本を付けて 33 本そろった
- 1 秒ずつの正解: 注釈の区間の中なら yes、外なら no。sample_73 の 423〜471 秒（49 秒）は、区間に入っているが実際は解説の場面なので、注釈の誤りとして除いた
- 外で yes（注釈の外の秒で yes と言った）は、2 つに分けた
  - **境目**: 区間の始まりの前 1 秒・終わりの後 1 秒。切り替わりの 1 秒のずれで、数える回数には響かない
  - **離れた yes**: それより遠い秒。続く秒をまとめて 1 回と数えた回数も出した。離れた yes が始まるたびに no → yes が 1 回増えるので、数えすぎの原因になる
- 中で no（注釈の区間の中の秒で no と言った）も、2 つに分けた
  - **境目**: 区間の始まり・終わりから 1 秒以内
  - **区間の中の no**: それより内側。前後が yes なら、1 本を 2 回に数える原因になる
- 集計のスクリプト: `2026_12_hayashi_streamingbench_counting` の `scripts/summarize_frames.py`（`e623cae`）。出力は `outputs/2026-12-14_19-03-02_summary/summary.md`

## 4. 結果 [実験]

### 4.1 注釈のある 10 本（sample_71〜80、50 問、12 版）

外の秒は 3,620 秒、中の秒は 941 秒。

| 版 | 正答 | 外で yes | 率 | うち境目 | うち離れた yes（回数） | うち映画ではない差し込み | 中で no | 率 | うち区間の中の no（回数） |
|---|---|---|---|---|---|---|---|---|---|
| p2 | 45 | 126 | 3.48% | 74 | 52（4） | 50 | 0 | 0.00% | 0（0） |
| c4 | 43 | 99 | 2.73% | 74 | 25（8） | 23 | 4 | 0.43% | 3（1） |
| m1 | 44 | 118 | 3.26% | 74 | 44（7） | 42 | 0 | 0.00% | 0（0） |
| m2 | 41 | 122 | 3.37% | 74 | 48（5） | 46 | 2 | 0.21% | 2（1） |
| m3 | 45 | 126 | 3.48% | 74 | 52（4） | 50 | 0 | 0.00% | 0（0） |
| **m4** | **46** | **74** | **2.04%** | 74 | **0（0）** | **0** | 5 | 0.53% | 4（2） |
| x1 | 44 | 112 | 3.09% | 74 | 38（15） | 36 | 0 | 0.00% | 0（0） |
| x2 | 45 | 129 | 3.56% | 74 | 55（6） | 53 | 0 | 0.00% | 0（0） |
| x3 | 45 | 126 | 3.48% | 74 | 52（4） | 50 | 0 | 0.00% | 0（0） |
| x4 | 45 | 89 | 2.46% | 74 | 15（4） | 13 | 1 | 0.11% | 1（1） |
| x5 | 44 | 88 | 2.43% | 74 | 14（5） | 12 | 0 | 0.00% | 0（0） |
| x6 | 45 | 126 | 3.48% | 74 | 52（4） | 50 | 0 | 0.00% | 0（0） |

- 「映画ではない差し込み」は、注釈のメモに区間が書かれた 4 か所（sample_73 の円の図、sample_74 の脚本の文書、sample_76 の「15 MINUTES LATER」のカード、sample_79 の写真）の中の yes
- 境目の yes はどの版も 74 秒で同じ。映画の始まり・終わりの 1 秒のずれ
- m3・x3・x6 は、4,610 秒の yes / no が p2 とすべて同じ

### 4.2 33 本すべて（170 問、動画の説明のない 4 版）

外の秒は 9,313 秒、中の秒は 2,976 秒。

| 版 | 正答 | 外で yes | 率 | うち境目 | うち離れた yes（回数） | 中で no | 率 | うち区間の中の no（回数） | 外の no → yes | 1 本を 2 回以上 |
|---|---|---|---|---|---|---|---|---|---|---|
| x1 | 150 | 402 | 4.32% | 215 | 187（43） | 2 | 0.07% | 0（0） | 40 | 1 |
| m4 | 149 | **223** | **2.39%** | 206 | **17（11）** | 76 | 2.55% | 59（23） | **9** | 17 |
| **x4** | **155** | 329 | 3.53% | 215 | 114（25） | 5 | 0.17% | 3（2） | 22 | 3 |
| x5 | 154 | 314 | 3.37% | 215 | 99（27） | **4** | **0.13%** | 2（1） | 24 | 2 |

- Counting（193 問、170 問を置き換え）は x1 84.97、m4 84.46、x4 87.56、x5 87.05（置き換える前 54.92）
- Real-Time（2,500 問）は x1 88.60、m4 88.56、x4 88.80、x5 88.76（置き換える前 86.28）

### 4.3 どこで間違えたか（AI が判定の列と画像で確かめた）

**m4 の区間の中の no（59 秒・23 回）**: 劇映画ではない映画の中

| 動画 | 秒（回数） | 中身 |
|---|---|---|
| sample_98 | 15（4） | Gertie the Dinosaur（1914、線画のアニメ）、Money for Nothing（1985、初期の CG） |
| sample_96 | 13（6） | Primary（1960）、High School（1968、教室で教師が話す場面）などのドキュメンタリー |
| sample_86 | 8（2） | Sesame Street（1975、人形） |
| sample_95 | 8（5） | Lumière の 1895 年の作品、ドキュメンタリー |
| sample_93 | 7（1） | Family Guy（1999、TV のアニメ）。区間の境目を除き、ほぼ全体を no |
| sample_73 | 3（1） | Almost Famous の雑誌の表紙を大きく映したショット |
| ほか | 5（4） | sample_77 の Half Nelson の教室の場面など |

**x4 の離れた yes（114 秒・25 回）**: 映画ではない差し込みと、注釈で外した映像

| 動画 | 秒（回数） | 中身 |
|---|---|---|
| sample_87 | 30（6） | 撮影の舞台裏（The Social Network の撮影現場、クレーン） |
| sample_97 | 19（5） | 字幕のない TV 番組のような映像と Muybridge の連続写真（注釈は外し、正解は数えているように見える） |
| sample_96 | 18（4） | 字幕のない着色した古い記録映像（注釈は外し、正解は数えているように見える） |
| sample_98 | 14（2） | ストップモーションの撮影の舞台裏（人形を動かす手、録音する人） |
| sample_79 | 10（1） | セットの写真 |
| sample_95 | 9（1） | 字幕の出る前の映像（野球の場面、映画館の前の 2 人） |
| sample_85 | 8（2） | レンズの違いを見せる実演の映像（「Telephoto Lens: 105mm」） |
| ほか | 6（4） | sample_74 の脚本の文書、sample_76 のカードなど |

## 5. 分かったこと [AI の読み]

- **動画の説明（I）を入れると、判定が p2 と同じになる**。I を入れた x3・x6・m3 は p2 と 1 秒も違わず、最後の問いや説明を変えても効かなかった。I の中の「inserted into the lecture」が、講師以外の画面を広く yes にしていると考えられる
- **外で yes と中で no は、引き換えになっている**。m4 は外で yes が一番少ない（離れた yes 17 秒）が、中で no が一番多い（59 秒）。x4・x5 は反対で、中で no はほぼない（2〜3 秒）が、外で yes が多い（99〜114 秒）
- **数える回数に響くのは「離れた yes」と「区間の中の no」の回数**。境目の yes（206〜215 秒）は切り替わりの 1 秒のずれで、回数には響かない。10 本では m4 が両方とも少なく 46/50 だったが、33 本では区間の中の no が 23 回に増え、149/170 に下がった
- **10 本と 33 本で順位が入れ替わった**。10 本は劇映画が中心で、劇映画ではない映画（ドキュメンタリー・初期の映画・アニメ・TV）がほとんどなかった。33 本では x4（155/170）が一番よい
- x4・x5 の残りの間違いは、撮影の舞台裏・写真・実演の映像・文書を yes と言うこと。B には「セットや撮影の写真、教えている人の映像」は違うと書いてあるが、効いていない

## 6. 注釈と正解の食い違い [データ]

注釈から数えた回数がデータセットの正解と違う問が 9 問（sample_72 が 1 問、sample_96 が 3 問、sample_97 が 2 問、sample_99 が 3 問）。

- 正解の数え方は、動画によってそろっていないように見える。sample_76 のカード・sample_79 の写真は数えていないが、sample_97 の字幕のない映像は数えている
- sample_95 では 6 作品の連続を 1 回、sample_99 では講師の画面を 3 秒ほどはさんだ 2 回を 1 回と数えている
- この 9 問を除いた 161 問でも、順位は同じ（x4 152、x5 151、x1 147、m4 145）
- sample_100〜103 の 4 本は講師の説明だけで、差し込みは 0 回（問の正解もすべて 0）

## 7. まだ決めていないこと

- どの版で進めるか。x4 なら、撮影の舞台裏・写真・実演の映像・文書を落とす対策が要る
- 注釈と正解が食い違う 9 問をどう扱うか

## 元の記録

- [第 2 案（p2）を 10 本で](2026-12-13-streamingbench-counting-movie-yesno-annot10.md)
- [字幕を条件にする案 4（c4）](2026-12-13-streamingbench-counting-caption-prompt-c4-annot10.md)
- [映画であることを理解させる 4 案（m1〜m4）](2026-12-13-streamingbench-counting-movie-prompts-m1-m4-annot10.md)
- [短さ・最後の問い・動画の説明を分けた 6 版（x1〜x6）](2026-12-13-streamingbench-counting-prompt-factors-x1-x6-annot10.md)
- [m4 で 170 問](2026-12-13-streamingbench-counting-movie-m4-170q.md)
- [動画の説明のない 4 版で 170 問、33 本の注釈](2026-12-14-streamingbench-counting-no-intro-prompts-170q.md)
- [spec](../specs/2026-12-13-streamingbench-counting-movie-yesno-spec.md)
