---
date: 2026-12-18
project: agentic-streaming-videoqa
type: meeting-materials
topic: Counting の QA の実例（映画の差し込み・今見えている数・累積・OVO-Bench REC）
status: draft
target_meeting: null
notion_url: null
notion_export: null
tags: [meeting-materials, counting, streamingbench, ovo-bench, rec, x4, p2]
---

# Counting の QA の実例（2026-12-18）

既存の実行ログだけから、説明に使える実例を拾った。新しい推論は回していない。

- 数字・記号・原文は、末尾の「集計元」のファイルから読んだもの
- 「解釈」と書いたところは AI の読みで、確かめていない
- 確かめられなかったことは「未確認」と書いた

## 0. 言葉の約束

| 言葉 | この資料での意味 |
|---|---|
| 映画の差し込み 170 問 | StreamingBench Real-Time の Counting のうち、`How many times in total have movie clips been inserted during this person's explanation so far?` を聞く 170 問（sample_71〜103 の 33 本） |
| x4 の判定 | 1 秒 1 枚を Qwen3-VL-4B に「差し込まれた映画の場面か」と yes / no で聞いたもの（プロンプト x4、実行 `2026-12-14_17-10-09_x4_all`） |
| no → yes の時刻 | x4 の判定で、直前の秒が no で、その秒が yes になった秒 |
| 保持枚数 | 質問の時刻より前の no → yes の秒の数。x4 の置き換えでは、この秒のフレームを 1 枚ずつ OneStreamer に入れた |
| 元の OneStreamer | 記録＋直近 16 枚、窓 32 秒の実行（Real-Time 86.28） |
| p2 | 直近 16 枚を保持したフレームに置き換え、記録も入れ、質問の直前に数え方の 1 文を足した版（107/170） |
| p2-nomem | p2 から記録だけを外した確かめ（保持枚数が 1 枚以上の 114 問だけ。点数の版ではない） |
| 枚数の確かめ | p2 と同じ入力で、選択肢ではなく「入れたフレームの枚数」を数字で答えさせた確かめ（114 問） |
| 誤検出 | no → yes の秒が、林の注釈の区間（前後 1 秒を含む）の外にあるもの |
| 重複保持 | 1 つの注釈の区間（前後 1 秒を含む）の中で、2 回目以降の no → yes（1 回の差し込みを 2 枚保持した） |

誤検出と重複保持の決め方は、x4 の照合の表（`analysis/all.md`）と同じ。

## 1. 映画の差し込み 170 問の実例

### 一覧

| 例 | 設問 ID | 動画 | 質問の時刻 | 正解 | 保持枚数 | 元の OneStreamer | p2 | p2-nomem | 枚数の確かめ |
|---|---|---|---|---|---|---|---|---|---|
| ① 一致・p2 正解 | streamingbench-realtime-2335 | sample_74_real | 198 秒 | A（2） | 2 | A（2）○ | A（2）○ | A（2）○ | 2 |
| ② 一致・p2 過大 | streamingbench-realtime-0065 | sample_83_real | 58 秒 | A（1） | 1 | D（4）× | D（4）× | A（1）○ | 7 |
| ③a 誤検出 | streamingbench-realtime-0511 | sample_73_real | 192 秒 | A（2） | 3 | A（2）○ | A（2）○ | B（3）× | 3 |
| ③b 重複保持 | streamingbench-realtime-0061 | sample_98_real | 86 秒 | D（1） | 2 | A（2）× | A（2）× | A（2）× | 2 |

- 4 問とも保持枚数 1〜4 枚の問から選んだ
- 4 問とも、林の注釈で質問の時刻より前に始まる区間の数は正解と同じ（①2、②1、③a 2、③b 1）
- 枚数の確かめの列は、入れたフレームの枚数を数字で答えさせた答え（選択肢ではない）

### ① 保持枚数 = 正解で、p2 も正解: streamingbench-realtime-2335

**問**

- 動画 sample_74_real、質問の時刻 198 秒
- 選択肢: A. 2. / B. 3. / C. 4. / D. 0.
- 正解: A（2）

**手動注釈**（`sample_74_real.json`、updated_at 2026-12-05T21:35:28+0900。最初の 10 本の注釈。ファイルに版の番号はない）

- 全区間: 144–160、189–196、199–204、223–246、251–257、459–468 秒
- 質問の時刻より前に始まる区間: 144–160、189–196 秒（2 区間）
- note: 「297～396にて，映画の差し込みではないメモのようなものの映像の差し込みがあった」（質問の時刻より後）

**x4 の判定**

- 動画全体の no → yes: 145, 190, 200, 223, 252, 297, 459 秒
- 質問の時刻までの yes の続き: 145–161、190–196 秒
- 保持した秒: 145, 190（2 枚）。入れたフレームの時刻は 144.978 秒・189.981 秒、1280×720
- 誤検出 0、重複保持 0

**回答**: 元の OneStreamer A（2）○、p2 A（2）○、p2-nomem A（2）○、枚数の確かめ 2

**記録の原文**（p2 に入れた記録から。806 トークン、9 行）

```text
[161s-163s] [144s-162s] A montage of scenes from the movie 'Dazed and Confused' (1993) is shown.
[161s-162s] [144s-162s] A montage of scenes from the movie 'Dazed and Confused' (1993) is shown. The scenes include students walking down a hallway, a girl in a car, ...
[189s-190s] [162s-189s] The man stands in front of a whiteboard with the title 'LESSON 1.3: PARALLEL STORIES & SCREENWRITING'. ...
[196s-197s] [189s-197s] The man continues to explain that parallel stories can be shot in your shot list, with a short shot of a girl in a car, followed by a shot of a girl in a schoolyard. ...
```

**解釈**（AI の読み、未確認）

- 1 回目の差し込み（144–160 秒）は、記録でも 1 つのモンタージュとして 1 行で書かれていて、保持枚数・記録・正解がそろっている
- 2 回目（189–196 秒）は、記録では「映画」ではなく解説の続きとして書かれている。記録から数えれば 1 回になりうるが、p2 はフレームの数どおり 2 を選んだ

**保持画像**: リポジトリ内に、この問の保持フレームの画像は見つからなかった（x4 の置き換えの実行は画像を保存しておらず、出力にはフレームの時刻と大きさだけがある）

### ② 保持枚数 = 正解だが p2 が多く答え、p2-nomem で正解: streamingbench-realtime-0065

**問**

- 動画 sample_83_real、質問の時刻 58 秒
- 選択肢: A. 1. / B. 2. / C. 3. / D. 4.
- 正解: A（1）

**手動注釈**（`sample_83_real.json`、updated_at 2026-12-14T17:19:12+0900。2026-12-14 に付けた残り 23 本の注釈。版の番号はない）

- 全区間: 12–57、65–73、101–106、129–133、151–161、173–179、204–214、244–255、307–314、336–342 秒
- 質問の時刻より前に始まる区間: 12–57 秒（1 区間）
- note: なし

**x4 の判定**

- 動画全体の no → yes: 13, 66, 102, 130, 152, 173, 204, 245, 307 秒
- 質問の時刻までの yes の続き: 13–57 秒
- 保持した秒: 13（1 枚）。入れたフレームの時刻は 12.980 秒、1920×1080
- 誤検出 0、重複保持 0

**回答**: 元の OneStreamer D（4）×、p2 D（4）×、p2-nomem A（1）○、枚数の確かめ 7（入れたのは 1 枚）

- p2 の D（4）は、選択肢の中で一番大きい数

**記録の原文**（p2 に入れた記録から。393 トークン、10 行。差し込みの区間の行を抜き出した）

```text
[12s-13s] [12s] A clip from '2001: A Space Odyssey' is shown, demonstrating a tracking shot.
[15s-16s] [15s] A black and white clip from 'A Trip to the Moon' is shown, demonstrating a dolly shot.
[23s-24s] [23s] A sepia-toned clip from 'Wings' is shown, demonstrating a crane shot.
[32s-33s] [32s] A clip from 'The Wizard of Oz' is shown, demonstrating a hand-held shot.
[36s-37s] [36s] A clip from 'The Cocoanuts' is shown, demonstrating a steadicam shot.
[39s-40s] [39s] A clip from 'The Cocoanuts' is shown, demonstrating a point-of-view shot.
[44s-45s] [44s] A clip from 'Notorious' is shown, demonstrating a tracking shot.
[49s-50s] [49s] A clip from 'Rocky' is shown, demonstrating a dolly shot.
[52s-53s] [52s] A clip from 'Picnic at Hanging Rock' is shown, demonstrating a tracking shot.
```

**解釈**（AI の読み、未確認）

- 注釈では 12–57 秒が 1 回の差し込みだが、記録はその中のショットを「A clip from …」と 9 行に分けて書いている（作品名は 8 種類）。p2-nomem の記録で見た「記録の作品の行が保持枚数より多い問で、上限を超えやすい」の典型に見える
- 記録を外すと 1 を選んだので、多く答えた原因は記録の行の多さ、という読みと合う。ただし p2 の 4 は「一番大きい選択肢」でもあり、記録を数えた結果か、大きい選択肢へ寄った結果かは分けられない
- 枚数の確かめ（記録あり）でも、1 枚のフレームを 7 枚と答えた。記録があると、フレームの枚数を数える段階からずれている可能性がある

**保持画像**: [experiments/figures/2026-12-15-vlm-s1-realtime-0069.jpg](../experiments/figures/2026-12-15-vlm-s1-realtime-0069.jpg) の「Frame 1 (13s)」（2001: A Space Odyssey）が、同じ動画の同じ 13 秒のフレーム。ただしこれは別の問（realtime-0069、333 秒）を VLM で選ぶ形（s1）に入れたときの一覧で、p2 に入れた元の画素の画像そのものではない

### ③a 誤検出を保持した例: streamingbench-realtime-0511

**問**

- 動画 sample_73_real、質問の時刻 192 秒
- 選択肢: A. 2. / B. 3. / C. 4. / D. 0.
- 正解: A（2）

**手動注釈**（`sample_73_real.json`、updated_at 2026-12-05T22:02:47+0900。最初の 10 本の注釈。版の番号はない）

- 全区間: 115–128、174–184、202–211、254–263、273–287、331–341、406–471.61、471–479、494–504、515–522、689–698 秒
- 質問の時刻より前に始まる区間: 115–128、174–184 秒（2 区間）
- note: 「75～105謎の円の解説動画があるんだけど映画じゃないっぽい」
- 別の記録で見つかった注釈の誤り: 406–471.61 秒のうち 423〜470 秒はホワイトボードの前の解説だった（[yes / no の記録](../experiments/2026-12-13-streamingbench-counting-movie-yesno-annot10.md)）。この問の時刻より後なので、この問には関係しない

**x4 の判定**

- 動画全体の no → yes: 98, 115, 175, 203, 254, 273, 332, 341, 406, 472, 494, 515, 689 秒
- 質問の時刻までの yes の続き: 98（1 秒だけ）、115–129、175–184 秒
- 保持した秒: 98, 115, 175（3 枚）。入れたフレームの時刻は 97.973・114.990・174.966 秒、1280×720
- 誤検出 1（98 秒。note の「謎の円の解説動画」の区間の中）、重複保持 0

**回答**: 元の OneStreamer A（2）○、p2 A（2）○、p2-nomem B（3）×、枚数の確かめ 3

**記録の原文**（p2 に入れた記録から。681 トークン、9 行）

```text
[105s-107s] [76s-106s] The presenter draws a circle on the whiteboard and labels the points.
[105s-106s] [76s-106s] The presenter draws a circle on the whiteboard and labels the points 1 through 8. ...
[129s-130s] [106s-129s] The presenter explains that the protagonist's home is the place where they are most comfortable. He then shows a clip from the movie Toy Story, where Woody is lying on a bed and then flying through the air.
[174s-175s] [0s-174s] A man stands in front of a whiteboard with a Venn diagram labeled 'KNOWN' and 'UNKNOWN'. ... He uses the example of a character named 'Buddy' from the movie 'Almost Famous' ...
```

**既存の記録にある 98 秒の画像の説明**: 「円の図と別の男性の映像（[adult swim]）」（[yes / no の記録](../experiments/2026-12-13-streamingbench-counting-movie-yesno-annot10.md)。このときの判定は x4 ではなく p2 のプロンプトだが、同じ 98 秒を yes と言っている）

**解釈**（AI の読み、未確認）

- 98 秒は、注釈の note にある映画ではない差し込み（円の図の解説）を、x4 が 1 秒だけ yes と言ったもの。保持枚数が 1 多くなった
- 記録なしではフレームの数どおり 3 を選び、記録ありの p2 は 2 を選んで正解した。記録はこの区間を「ホワイトボードに円を描く」と書いているので、記録を見て 1 枚外した可能性はあるが、モデルが何を根拠に 2 を選んだかは未確認

**保持画像**: [experiments/figures/2026-12-15-x4-not-in-annotation-15.jpg](../experiments/figures/2026-12-15-x4-not-in-annotation-15.jpg) の 1 枚目「sample_73 98s」（x4 の注釈の外の no → yes 15 回を並べた図）

### ③b 重複保持の例: streamingbench-realtime-0061

**問**

- 動画 sample_98_real、質問の時刻 86 秒
- 選択肢: A. 2. / B. 3. / C. 4. / D. 1.
- 正解: D（1）

**手動注釈**（`sample_98_real.json`、updated_at 2026-12-14T17:56:30+0900。2026-12-14 に付けた残り 23 本の注釈。版の番号はない）

- 全区間: 49–64、101–108、117–121、146–151、158–167、185–193、237–241、267–272 秒
- 質問の時刻より前に始まる区間: 49–64 秒（1 区間）
- note: なし

**x4 の判定**

- 動画全体の no → yes: 49, 62, 101, 118, 146, 159, 185, 237, 253, 267 秒
- 質問の時刻までの yes の続き: 49–59、62–63 秒（60・61・64 秒は注釈の中なのに no）
- 保持した秒: 49, 62（2 枚）。入れたフレームの時刻は 48.982・61.995 秒、1920×1080
- 誤検出 0、重複保持 1（62 秒。49–64 秒の区間の中の 2 回目）

**回答**: 元の OneStreamer A（2）×、p2 A（2）×、p2-nomem A（2）×、枚数の確かめ 2

**記録の原文**（p2 に入れた記録から。262 トークン、4 行）

```text
[49s-50s] [0s-50s] A man in a suit stands next to a whiteboard titled 'LESSON 6.4: TYPES OF ANIMATION'. He explains the three main types of animation: Traditional, Stop Motion, and Motion Graphics. He then transitions to a clip of 'Gertie the Dinosaur (1914)', a traditional hand-drawn animation.
[75s-76s] [50s-76s] The video shows a man drawing a lioness on paper, illustrating the traditional animation process. The man then returns to the whiteboard to explain the next type of animation.
```

**解釈**（AI の読み、未確認）

- 1 回の差し込みの途中で x4 が 2 秒だけ no と言い、2 回目の no → yes ができて、保持枚数が 1 多くなった。3 つの版とも保持枚数どおり 2 を選んだ
- 60・61 秒に何が映っていたか（差し込みの中の別のショットか）は、この資料では画像を見ておらず未確認

**保持画像**: リポジトリ内に、この問の保持フレームの画像は見つからなかった

## 2. 映画以外の Counting と OVO-Bench REC の実例

### StreamingBench の Counting 193 問の内訳

| 種類 | 問 | 中身 |
|---|---|---|
| 映画の差し込み | 170 | 上の 1 章 |
| 今見えている数 | 21 | 質問の時刻に見えているものの数 |
| 映画以外の累積 | 2 | so far を聞く、映画以外の問 |

- 分類は、12/11 の v2 の分析の問ごとの表（`cases.csv` の `kind` 列。`right_now`・`so_far_other`・`movie`）による。この分類は AI が付けたもので、21 問のうち文に now を含むのは 9 問（ほかは「表示されている」「並んでいる」などを聞く）
- 下の「元の OneStreamer」は 86.28 の実行の答え（参考）

#### 今見えている数（21 問から代表 2 問）

| 設問 ID | 動画・質問の時刻 | 原文 | 日本語訳 | 選択肢 | 正解 | 元の OneStreamer |
|---|---|---|---|---|---|---|
| streamingbench-realtime-1201 | sample_31_real・372 秒 | How many pieces of fried chicken are there in the frying pan right now? | 今、フライパンの中にフライドチキンは何個ありますか？ | あり（A. 3. / B. 4. / C. 7. / D. 9.） | B（4） | B ○ |
| streamingbench-realtime-2249 | sample_208_real・265 秒 | How many green blocks are stacked now? | 今、緑のブロックはいくつ積み重なっていますか？ | あり（A. Ten. / B. Three. / C. Nine. / D. Eight.） | C（9） | B × |

- 選んだ理由: どちらも文に now があり、数が時間とともに変わる対象（揚げている途中の鶏肉、積んでいる途中のブロック）なので、「今の画面を数える」問の代表になる

#### 映画以外の累積（2 問とも）

| 設問 ID | 動画・質問の時刻 | 原文 | 日本語訳 | 選択肢 | 正解 | 元の OneStreamer |
|---|---|---|---|---|---|---|
| streamingbench-realtime-1160 | sample_201_real・139 秒 | How many colors of bricks have been used so far? | ここまでに、何色のブロックが使われましたか？ | あり（A. Two. / B. Three. / C. Four. / D. Five.） | C（4） | D × |
| streamingbench-realtime-2101 | sample_333_real・35 秒 | How many buses have been shown in the video so far? | ここまでの動画で、バスは何台映りましたか？ | あり（A. One. / B. Two. / C. Three. / D. Four.） | C（3） | C ○ |

- bricks は「ブロック（レンガ形の部品）」と訳した。動画の中身は見ておらず、何のブロックかは未確認

### OVO-Bench REC（動作の違う 3 問）

REC は選択肢なしで、回数を数字で答える（採点は数字の一致）。698 問・元の動画 82 本・動作 34 種類。1 本の元の動画を時刻で区切り、区切りごとに 1 問（どれも 0 秒から）。

**問の原文**（3 問とも同じ形で、`{action}` の部分だけが違う。誤字も原文のまま）

```text
You're watching a video in which people may perform a certain type of action repetively. 
The person performing this kind of action are referred to as 'they' in the following statement.
You're task is to count how many times have different people in the video perform this kind of action in total.
One complete motion counts as one. 
Now, answer the following question: How many times did they {action}?
Provide your answer as a single number (e.g., 0, 1, 2, 3…) indicating the total count.
Do not include any additional text or explanation in your response.
```

**日本語訳**: 人がある種類の動作を繰り返し行うかもしれない動画を見ています。以下では、この動作をする人を「they」と呼びます。動画の中で、異なる人も含めてこの動作が合計何回行われたかを数えてください。1 回のひとまとまりの動作を 1 回と数えます。では次の質問に答えてください: they は何回 {action} をしましたか？ 合計の回数を表す数字 1 つ（例: 0, 1, 2, 3…）で答えてください。ほかの文や説明は含めないでください。

| 設問 ID | 元の動画・区切り | 質問の時刻 | 動作（`{action}`） | 訳 | 選択肢 | 正解 | 記録＋直近 16 枚 | 直近 16 枚だけ | 記録だけ |
|---|---|---|---|---|---|---|---|---|---|
| ovo-2352 | 1562・1 | 14 秒 | showing something to the camera | 何かをカメラに見せる | なし | 2 | 2 ○ | 2 ○ | 2 ○ |
| ovo-2735 | 1614・6 | 122 秒 | baseball pitch | 野球の投球 | なし | 2 | 2 ○ | 1 × | 2 ○ |
| ovo-2567 | 1599・13 | 199 秒 | javelin throw | やり投げ | なし | 4 | 1 × | 1 × | 3 × |

- 選んだ理由: 短い動画で 3 条件とも正解する問（日常の動作）、直近 16 枚だけでは 1 と答え、記録があると正解する問（2 回目の投球は 84〜122 秒の区切りで増えた。直近 16 枚に何が映っていたかは未確認）、回数が多く長い動画で 3 条件とも少なく数える問（陸上の投てき）
- 「区切りで増えた区間」は、前の区切りから正解の回数が増えたことから出したおおよその区間で、各回の時刻の注釈はない

## 3. p2 の 170 問のクロス表（実測）

「枚数一致」は、保持枚数 = 正解の数。「回答正解」は p2 の記号が正解。

| | p2 正解 | p2 誤答 | 計 |
|---|---|---|---|
| 枚数一致 | 93 | 48 | 141 |
| 枚数不一致 | 14 | 15 | 29 |
| 計 | 107 | 63 | 170 |

保持枚数ごと（一致・正解 / 一致・誤答 / 不一致・正解 / 不一致・誤答）

| 保持枚数 | 問 | 一致・正解 | 一致・誤答 | 不一致・正解 | 不一致・誤答 |
|---|---|---|---|---|---|
| 0 枚 | 56 | 56 | 0 | 0 | 0 |
| 1〜4 枚 | 43 | 13 | 27 | 1 | 2 |
| 5 枚以上 | 71 | 24 | 21 | 13 | 13 |

- 枚数が合わない 29 問は、29 問とも保持枚数が正解より多い（少ない問はない）
- 合計の正解 107 は、p2 の記録（107/170）と一致する。1〜4 枚の正解 14（13＋1）・5 枚以上の正解 37（24＋13）も記録と一致する
- 枚数一致なのに誤答の 48 問が、p2 の失点 63 問の大部分

参考: 同じ表を元の OneStreamer と p2-nomem で作ったもの

| 版 | 対象 | 一致・正解 | 一致・誤答 | 不一致・正解 | 不一致・誤答 |
|---|---|---|---|---|---|
| 元の OneStreamer | 170 問 | 82 | 59 | 10 | 19 |
| p2-nomem | 保持 1 枚以上の 114 問 | 72 | 13 | 14 | 15 |

- 元の OneStreamer は x4 のフレームを見ていないので、「枚数一致」は問の分け方として使っているだけ
- p2-nomem の「一致の 85 問のうち 72 問が正解」は、[p2-nomem の記録](../experiments/2026-12-17-onestreamer-x4-frames-nomem-check.md)の数と一致する

## 4. 今回言えること / まだ言えないこと

**言えること**（既存ログで確かめた）

- 保持枚数が正解と同じでも、記録を入れた p2 は多く答える問がある（例 ②。1〜4 枚では一致 40 問のうち 27 問が誤答）
- 同じ問で記録を外すと、保持枚数どおりに答える問がある（例 ②、③a）
- 誤検出・重複保持で保持枚数が正解より多くなる問がある（例 ③a・③b）。170 問で枚数が合わない 29 問は、すべてこの向き

**まだ言えないこと**

- p2 の答えが、記録の行を数えた結果か、大きい選択肢へ寄った結果か（例 ②）
- 例 ③a で p2 が 98 秒のフレームを外した根拠
- 例 ③b の 60・61 秒に何が映っていたか
- StreamingBench の映画以外の 23 問と REC で、保持したフレームに置き換える形を回したらどうなるか（回していない）

## 5. 集計元（実行 ID）

| 中身 | 実行 ID・ファイル |
|---|---|
| x4 の判定（no → yes の秒） | `2026_12_hayashi_streamingbench_counting/outputs/2026-12-14_17-10-09_x4_all/`（`answers.jsonl` の `rising_seconds`、`judge/<動画>.json`、照合の表 `analysis/all.md`）。commit `628a0aa`、143 の RTX A4000 |
| 手動注釈 | `/mnt/HDD18TB/hayashi/data/_annotations/streamingbench_movie_insertions/<動画>.json`（リポジトリの外。sample_71〜80 は 2026-12-05、残り 23 本は 2026-12-14） |
| 元の OneStreamer | `2026_11_hayashi_onestreamer_recon/Eval/outputs/OneStreamer-4B/streamingbench/merged-recon2-3-4-predictions.jsonl`（86.28 の実行） |
| p2 | `2026_11_hayashi_onestreamer_window/Eval/outputs/OneStreamer-4B/streamingbench/2026-12-17_17-58-28-x4frames-p2/answer/x4/shard-0-of-1.jsonl` |
| p2-nomem | 同じ場所の `2026-12-17_19-23-12-x4frames-p2-nomem/answer/x4/shard-0-of-1.jsonl` |
| 枚数の確かめ | 同じ場所の `2026-12-17_18-30-29-x4frames-count/answer/x4/shard-0-of-1.jsonl` |
| Counting 193 問の分類 | 同じ場所の `fsel-p1-all/analysis/cases/cases.csv`（`kind` 列） |
| OVO-Bench REC | `2026_11_hayashi_onestreamer_window/Eval/outputs/_analysis/2026-12-11_13-48-18-rec-viewer/data.json`（元は recon の worktree の `recon-fwd-full` の memory・recent16 と `_analysis/2026-11-11_09-53-03-noframe`）。問の原文は `recon-fwd-full/memory/ovobench/shards/predictions-*.jsonl` |

- 1 章の例の選び方と 3 章のクロス表は、上のファイルを読み合わせて数えた（新しいスクリプトはリポジトリに残していない）

## 6. 参照ファイル

- [x4 の置き換えの spec](../specs/2026-12-17-onestreamer-x4-frames-counting-spec.md)
- [p1 の記録](../experiments/2026-12-17-onestreamer-x4-frames-counting.md)・[p2 の記録](../experiments/2026-12-17-onestreamer-x4-frames-counting-p2.md)
- [p2-nomem の記録](../experiments/2026-12-17-onestreamer-x4-frames-nomem-check.md)・[枚数の確かめの記録](../experiments/2026-12-17-onestreamer-x4-frames-count-check.md)
- [yes / no の判定の記録（注釈 10 本）](../experiments/2026-12-13-streamingbench-counting-movie-yesno-annot10.md)
- [v2 のまとめ（Counting の内訳、REC）](../experiments/2026-12-11-onestreamer-v2-results-summary.md)
- [VLM で選ぶ形 s1 の記録](../experiments/2026-12-15-streamingbench-counting-vlm-choice-s1-x4.md)
