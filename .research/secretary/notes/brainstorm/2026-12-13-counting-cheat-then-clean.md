---
date: 2026-12-13
project: agentic-streaming-videoqa
source_todo: null
topic: StreamingBench の Counting で、チートありの事前分析からクリーンな条件の手法を考える
status: exploratory
tags: [brainstorm, research, counting, streamingbench, onestreamer-v2, cheat-analysis, evaluation-fairness]
---

# StreamingBench の Counting で、チートありの事前分析からクリーンな条件の手法を考える（2026-12-13）

## 出発点（林）

- 12/11 MTG のまとめを見たうえで、新しく設計・実装・実験していきたい
- StreamingBench に対して、**チートあり**（自分で動画を見て、それに特化した手法で実装する。性能を上げることが目的）で性能を上げ、その理由を分析したうえで、**クリーンな条件**でどうやったらうまくいくかを考える
- まず 12/11 MTG の設計の条件と、これまでの分析からの Counting の傾向をまとめ、それを見てからアプローチを相談する

## 読み込んだ文脈

- [2026-12-11 MTG 議事録](../../../lab/projects/agentic-streaming-videoqa/meetings/2026-12-11-mtg.md)
- [OneStreamer v2 の結果のまとめ](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-11-onestreamer-v2-results-summary.md)
- [記録の窓の実験](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-11-22-onestreamer-record-window.md)
- [OVO-Bench・OVBench の結果と間違いの分析（11/11〜12）](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-11-11-onestreamer-ovobench-ovbench-results-and-failures.md)
- [Counting のフレームのキューの壁打ち（12/02〜05）](2026-12-02-counting-frame-queue-plan.md)

## 1. 12/11 MTG の設計の条件（まとめ）

### 決まったこと

- 変えるのはプロンプトとフレーム選択の部分だけ。記録（OneStreamer の文章）と答えるモデル（OneStreamer-4B）はそのまま
- 評価セットの中身を設計に入れない（「人が解説しているか」「映画のクリップが始まったか」はチートに近い）。カウンティング一般に通じる言い方にする
- 見る長さは 32 秒に揃えなくてよい（1 秒、4 fps の 4 枚で真ん中が切り替わったか、など試行錯誤してよい）

### 出た案

- プロンプト: 質問文から数えるもの・数えなくてよいものを特定させ、今のフレームにそれが出ているかを判定させる
- 前段に LLM を置き、質問ごとに見るフレーム数を出させて VLM に渡す
- VLM でなくてもよいのでは（今の v2 は切り替わりを聞いているだけ。画素の差でも境目 70/70）
- ショット検出などは差し替えられるモジュールにし、AI の変更は diff で確かめる
- sample_73・95 で CHANGE が止まらない原因（バグの可能性）を調べる

### 引き継いでいる条件（12/05）

- 記録するときは質問の中身を知らない（時刻は知っている）
- Counting の質問のときだけ、答えるときのフレーム列を選んだフレームに置き換える（直近 16 枚は足さない。質問の時刻まで選ぶ）

## 2. StreamingBench の Counting の傾向（まとめ）

### 問題の中身

| 種類 | 問 | 中身 |
|---|---|---|
| 映画の差し込み（so far） | 170 | 33 本（sample_71〜103）、同じ映画講義シリーズ、同じ質問を時刻を変えて聞く |
| 今見えている数（right now） | 21 | 過去を覚える必要は薄い |
| ほかの so far | 2 | 別々の質問 |

### 正解の数え方（林の注釈、10 本・50 問）

- 数えるのは「解説 → 映画」の回数。差し込みの中の映画のカットは数えない
- 映画ではない差し込み（図、メモ、字幕のカード、写真）は数えない
- 同じ映画が短い解説を挟んで続くときの数え方はそろっていない（sample_72 は 1 回、sample_74 は 2 回）
- 映画の場面には画面の下に作品名と年の字幕（見た範囲）
- 人には簡単（50 問中 49 問一致）。正解 0 回が多い（5 本は全問 0 回、OOM でない 152 問中 56 問）

### モデルの成績

| 条件 | Counting 193 | so far 172 |
|---|---|---|
| 記録＋直近 16 枚（再現、窓 32 秒） | 54.92 | 54.07 |
| 窓 16 / 8 / 4 秒 | 59.59 / 59.07 / 58.03 | 59.30 / 58.14 / 56.98 |
| 記録なし（直近 16 枚だけ） | 45.08 | 43.02 |
| v2 | 49.74 | 52.91 |

- SB の 10 タスクで記録が大きく効くのは Counting だけ（記録だけ 52.8、何もなし 18.1、1 枚だけ 42.0、記録＋1 枚 57.0）
- 記録の窓 4〜32 秒で変わらない（答えるときは 0 秒からの記録がすべて入る）
- 質問の時刻が遅いほど下がる（60 秒未満 80.9 → 300〜600 秒 35.7）
- 数え方の偏り（映画の差し込み、OOM でない問、答え − 正解の平均）: 既存 −0.07、記録なし −1.31、v2 +0.52
- 論文 61.7 との差 −6.8 はほぼ Counting から（作り直した注釈が候補、未確認）

### v2 から分かったこと

- 難しいのは「選ぶ」より「数える」と「量」。境目は 70/70 拾えるが、映画の中のカットまで数えて多く答える（正解 1 回で v2 の答えの中央値 3.5）。約 12 万トークン（1080p で約 60 枚）を超えると OOM（23 問）
- 今見えている数の 21 問は置き換えで下がる（61.90 → 23.81）
- OVO-Bench REC も同じ傾向（回数 2 以上で 23.33、4 回以上はほぼ解けない、少なく数える）

## 3. 林の判断（2026-12-13）

### MTG で決まっていなかったこと

- **評価データであっても、チートありで最強のものを作ることを目指す**。根拠は先輩と話したが忘れたので、いま先輩に確認中（根拠は確認でき次第ここに追記する）
- 前段の LLM が出すフレーム数の話は、**設計の 1 つの案に下げてよい**（決定事項・必須の構成ではない）

### v2 でまだ分かっていないこと

- **v2 が多く答えた理由は確かめたい**
- 残りの問題（33 本のうち注釈のない 23 本、残りの 23 問）にも注釈は付けるべきだが、時間がかかるので**手が空いたときにする**

### チートあり・クリーンの位置づけ

| | チートあり | クリーン |
|---|---|---|
| 質問 | 最初から知っている | 最初は知らない |
| どんな動画が来るか | 人が確かめたあとの知識を参考にしてよい | 人の手が加わっていない |
| 役割 | クリーンな条件のアプローチを考えるための**事前分析** | 手法としての条件 |

### チートありで最強を目指す根拠についての林の推測（未定、2026-12-13）

- **まだ決まっていない**。先輩からの返事を待つ
- 林の推測: メインの目標は、**このベンチマークで出せるオラクルな結果（上限の値）を知ること**。クリーンな条件で設計するときに「この値まで伸ばせるかもしれない」と言えるようにすることが目標だった気がする

## 4. v2 が多く答えた理由の確かめ方（2026-12-13）

### 既存の出力から分かったこと [実験]（新しい推論なし）

映画の差し込みで、OOM でない、正解が 1 回以上の 96 問（`fsel-p1-all` の `answer/v2`・`analysis/cases/cases.csv`）。

| | 選択肢の中で最大の数を選んだ問 |
|---|---|
| 正解が選択肢の最大である問 | 30 / 96 |
| v2 | **62 / 96** |
| 既存（記録＋直近 16 枚） | 22 / 96 |

- 選んだ選択肢の大きさの順位（小さい方から 1〜4 番目）: v2 は 1・7・26・62、既存は 5・25・44・22
- 多く答えた 50 問のうち 41 問は、選択肢の最大を選んでいた。多く答えた 50 問で、正解が選択肢の最大だった問は 0
- 答えるときの入力: 選択肢つきの 4 択で、出力は記号だけ（最大 16 トークン）。モデルが頭の中でいくつと数えたかは出力に残っていない

### ここから言えること [AI の読み]

- v2 は「選択肢の中で一番大きい数」に強く寄っている。考えられる理由は 2 つで、まだ区別できない
  - (H1) 1 回の差し込みの中のカットや、残した枚数を数えている。数えた数が選択肢を超えるので、一番大きい選択肢を選ぶ（例: sample_80 の 242 秒は、差し込みの中に残した 9 枚、選択肢 2・3・4・6 から 6 を選んだ）
  - (H2) 数えてはおらず、「画像がたくさんある → 多い」という大まかな判断で大きい選択肢を選ぶ

### 確かめ方の候補（AI の案、未決）

1. 選択肢を外し、同じ入力で数字を直接答えさせる。数えた数が、残した枚数・差し込みの中の枚数・正解のどれに近いかを見る（H1 と H2 を分けられる）
2. 差し込みの一覧（何秒〜何秒、何の映画か）を書かせる。人手で注釈を付けた 10 本だけで、注釈と比べる
3. 入力を変える: 記録の文章を外す、1 回の差し込みにつき 1 枚だけにする（注釈を使うチートの条件）

### 林の考え: 設計そのものを変えて確かめる方が価値がある（2026-12-13）

- 今の設計は大きく間違っていると思う。動画のことを知っているなら、「男性が解説しているカット」と「映画のカット」の切り替わりだけを押さえればよい
- 案（チートあり）:
  1. 2 秒・8 フレームの画像列を順に渡し、「解説のカットから映画のカットに切り替わったか」「映画のカットから解説のカットに切り替わったか」を聞いて、切り替わったときのフレームを残す。理想的には解説と映画のフレームが交互に残る
  2. 最後にもう 1 段 VLM を通して解説のフレームを消す。残ったフレームの数が差し込みの回数になる
- 上の「確かめ方の候補」1〜3 より、この設計で確かめる方に価値がある

### AI の考え

- 賛成。既存の出力では、答えるモデルが数える段で崩れている（選択肢の最大に 62/96）。この案は数えるのをフレームの数え上げにするので、その段を通らない。残る枚数も差し込みの回数の約 2 倍なので、OOM も起きない。チートありで「このベンチで出せる値」を知る目的に合う
- 12/11 の決定（変えるのはプロンプトとフレーム選択だけ）からは外れる（答える段も変わる）。チートありの事前分析なのでよいと考えるが、MTG で説明するときは明示する
- 決めること（AI の整理）: 窓の境目をまたぐ切り替わりの扱い、映画ではない差し込み（図、写真、字幕のカード）の扱い、数を 4 択の選択肢にどう当てるか、人手の注釈 10 本で残し方を先に確かめるか

### 窓の境目: 2 秒・ストライド 1 秒のスライディングウィンドウ（林の案、2026-12-13）

- 林の案: 窓 2 秒（4 fps・8 枚）、ストライド 1 秒でずらす
- AI の考え:
  - 境目の問題はなくなる。隣り合う 2 枚（0.25 秒差）はどれも、どこかの窓の中に入る
  - 新しく起きるのは**二重の検出**。重なった 1 秒の中の切り替わりは、2 つの窓で続けて「切り替わった」と出る。映画のフレームが 2 枚残ると、最後に数えるとき多くなる
  - 対策の候補: (i) 「後ろの 1 秒（前の 1 秒の最後の 1 枚からの境目を含む）で切り替わったか」だけを聞き、前の 1 秒は比べる文脈にする（各境目をちょうど 1 回だけ聞く）、(ii) 両方聞いて、残したフレームの時刻が近いもの（1 秒以内）を 1 つにまとめる
  - ほかに: 動画の最初のフレームは必ず残す（最初から映画のこともありうる）。質問の時刻の手前の端の窓の扱い。2 秒より長いフェードがあると、窓の中で切り替わりに見えないかもしれない（この講義シリーズにあるかは未確認）
  - 見落としや誤検出への強さ: 最後に「映画のフレームの数」ではなく「解説 → 映画に変わった回数」（続けて残った映画のフレームは 1 回）を数えると、映画の中のカットを切り替わりと間違えても回数が増えない

### 1 秒 1 枚にして、隣り合う 2 枚の間の変化を聞く（林の案、2026-12-13）

- 林の案: fps を下げて 1 秒 1 枚にし、隣り合う 2 枚の間で切り替わったかを聞く
- 人手の注釈（10 本、区間 76 個。映画ではない差し込みも含む）[データ]: 差し込みの長さは最短 5 秒・中央値 13 秒。差し込みの間の解説は最短 3 秒（ほかに −0.61 秒が 1 か所。前の区間の終わりと次の区間の始まりが重なっていて、解説を挟まずに続いている）
- AI の考え:
  - よい。どの境目もちょうど 1 回だけ聞くので、境目の問題も二重の検出も起きない。1 回の入力が 2 枚なので軽く、林の注釈（1 秒 1 枚で付けた）とも同じ細かさで比べられる
  - 1 秒より短い差し込み・解説の隙間は見落とすが、注釈の 10 本では最短 5 秒・3 秒なので、問題になりにくい
  - 弱いところ: 取った 1 枚が暗転やフェードの途中のフレームだと、「解説 → 暗転」「暗転 → 映画」のどちらも「解説 → 映画」に見えず、見落とす。解説を挟まずに映画から別の映画へ続く場合（注釈の −0.61 秒）は、「映画 → 解説」「解説 → 映画」のどちらでもない
  - 別の形（参考）: 2 枚を比べさせる代わりに、1 枚ずつ「解説 / 映画 / その他」を判定させ、変わり目はプログラムで出す。暗転は「その他」として飛ばせる。1 秒 1 枚なら比べる形とほぼ同じ手間

### 1 枚ずつ「解説 / 映画 / その他」を判定する形にする（林、2026-12-13）

- 林: これが一番単純。1 秒 1 枚を 1 枚ずつ VLM に渡し、解説・映画・その他のどれかを出させる。解説 → 映画に変わったときだけ映画のフレームを残し、その数を数える。映画 → 解説のときは残さなくてよい
- AI の考え:
  - 賛成。チートありでは、人が 1 秒 1 枚を見て数えたのとほぼ同じことを VLM にさせる形で、人の注釈（50 問中 49 問一致）に近い値が出るはず。答えるモデル（OneStreamer）は Counting の映画の差し込みの問では使わなくなる
  - 残したフレームは数えるのには要らないが、どこで数えたかを目で確かめるのに使える
  - 決めること:
    - 「その他」（暗転、図、写真、字幕のカード）を挟んだときの扱い。案: 「その他」は飛ばし、直前の解説・映画の状態を引き継ぐ。解説 → その他 → 映画は 1 回、映画 → 暗転 → 映画は 0 回、解説 → 図 → 解説は 0 回になる
    - 1 枚だけの判定の誤り（映画の中の人が話す場面を解説と間違えるなど）で回数が増えるのを防ぐか。案: 解説が N 秒続いたときだけ解説に戻ったとみなす（注釈の間の解説は最短 3 秒）
    - 解説を挟まずに別の映画へ続く場合は 0 回になる（正解の数え方は未確認）。同じ映画が短い解説を挟んで続く場合は 2 回になる（正解の数え方はそろっていない）
    - 数えた数を 4 択にどう当てるか（同じ数がなければ一番近い数、など）
    - 注釈の 10 本で、1 枚ごとの判定の正しさを先に確かめるか

### 映画か、映画でないかの 2 択にする（林、2026-12-13）

- 林: 「解説 / 映画 / その他」ではなく、映画のカットかそうでないかの 2 択にすればよい
- AI の考え:
  - 賛成。「その他」の扱いを決める必要がなくなり、数えるのは「映画でない → 映画」の回数だけになる。解説 → 暗転 → 映画は 1 回、解説 → 図 → 解説は 0 回で、3 択のときと同じ
  - 変わるのは**映画の中の暗転**（映画 → 暗転 → 映画）。2 択だと 2 回に分かれる。映画の中で人が話す場面を「映画でない」と 1 秒だけ間違えたときも同じ
  - これは上の「1 枚だけの判定の誤り」と同じ対策で防げる: 「映画でない」が N 秒続いたときだけ差し込みが終わったとみなす。注釈の 10 本では差し込みの間の解説は最短 3 秒なので、N = 2 なら正しい区切りは消えない見込み
  - 映画の中に暗転があるかは、まだ確かめていない

### 決定: 最初は単純な yes / no で、no → yes のフレームを残す（林、2026-12-13）

- 1 秒 1 枚を 1 枚ずつ VLM に渡し、映画のカットかを yes / no で判定させる。no → yes になったときのフレームを残し、その数を差し込みの回数とする
- 「N 秒続いたら終わりとみなす」などの条件は**最初は入れない**。映画の中に暗転があるかも、結果への影響も分からないので、うまくいかなそうなら足す

### 決定と案（林、2026-12-13）

- 全問の前に、人手で注釈を付けた 10 本で確かめる（林: 「確かめたいかもしれない」。その方向で進める）
- 4 択への当て方: 残したフレームの数に一番近い選択肢を選ぶ。検証用に、数えた数・選んだ選択肢・数えた数が選択肢にあったかを記録する
- 動画が映画から始まることはないと想定する（最初の状態は no）
- VLM: とりあえずすぐ動かせるもの。画像の大きさは AI のおすすめを聞く（下）
- プロンプト: AI の案を英語と日本語訳で示す（下）

### 画像の大きさの確認 [データ]（AI、2026-12-13）

元の動画は 1280×720。416×240（約 10 万画素、v2 の 1 枚の上限 100,352 画素とほぼ同じ）に縮めて見た。

- sample_72 の 160 秒（Titanic）・200 秒（Jurassic Park）: 下の字幕「Titanic (1997)」「Jurassic Park (1993)」は読める。映画の場面は上下に黒い帯がある（レターボックス）
- sample_72 の 185 秒（解説）: ホワイトボードに「VIEWING: KNIVES OUT (2019)」と、作品名と年が書かれている。**「作品名と年の文字があれば映画」とすると間違える**
- sample_73 の 90 秒（映画ではない差し込み）: 黒い背景に円の図と、別の男性がホワイトボードの前で話す映像。右下に「[adult swim]」
- sample_85 の 348 秒（レンズの実演）: 左下に太字で「Wide Angle Lens: 35mm」。黒い帯はない

### プロンプト（AI の第 2 案、林が承認 2026-12-13）

林（2026-12-13）: Qwen の役割とやるべきことを最初に示した方がよい。それを受けて、役割と作業を先頭に置き、そのあとに動画の説明と判定の基準を書く形に直した（第 2 案）。

```text
You are a frame classifier. Your task is to look at a single frame from a lecture video and decide whether the frame is part of a movie clip inserted into the lecture. Answer with only yes or no.

About the video: it is a film-studies lecture. A man explains film techniques in front of a whiteboard on an easel. Clips from movies are sometimes inserted into the lecture. In an inserted movie clip, the movie scene usually fills the frame, often with black bars at the top and bottom, and the movie title and year (for example, "Titanic (1997)") appear as a small caption at the bottom of the screen.

Answer yes if the frame shows a scene from a movie.
Answer no if the frame shows the man explaining in front of the whiteboard (even if a movie title is written on the whiteboard), or any other material that is not a movie scene, such as a diagram, a photo, a note, a text card, a demonstration video, a software screen, or a black or blank frame.

Is this frame part of an inserted movie clip? Answer yes or no.
```

日本語訳:

```text
あなたはフレームの分類器です。あなたの作業は、講義動画の 1 枚のフレームを見て、そのフレームが講義に差し込まれた映画のクリップの一部かどうかを判定することです。yes か no だけで答えてください。

動画について: 映画学の講義です。男性がイーゼルに載せたホワイトボードの前で映画の技法を解説します。講義の途中に、映画のクリップがときどき差し込まれます。差し込まれた映画のクリップでは、映画の場面が画面いっぱいに映り、上下に黒い帯があることが多く、画面の下に小さな字幕で作品名と年（例: "Titanic (1997)"）が出ます。

映画の場面が映っていれば yes と答えてください。
ホワイトボードの前で男性が解説している場面（ホワイトボードに映画の題名が書かれていても）、または映画の場面ではないもの（図、写真、メモ、文字だけのカード、実演の映像、ソフトウェアの画面、黒い画面や何も映っていない画面）なら no と答えてください。

このフレームは、差し込まれた映画のクリップの一部ですか？ yes か no で答えてください。
```

- 入れ方の案: 1 段落目（役割と作業）を system、2 段落目以降を画像のあとの user の文にする
- 林（2026-12-13）: 「良さそう」。この第 2 案で 10 本を回す

### 実装の案（AI、2026-12-13、未承認）

置き場所: OneStreamer の作業コピー（`/mnt/HDD18TB/hayashi/2026_11_hayashi_onestreamer_window`、v2 の枝 `exp/frame-select`）から新しい枝を切り、`repro/` の下に新しいフォルダを作る。v2 の `repro/framesel/common.py`（Counting の 193 問の読み込み、注釈のある 10 本の一覧と注釈の場所、GPU への動画の振り分け、JSON の書き出し）を使い回し、v2 のコードは変えない。

部品に分ける（12/11 の「差し替えられる部品にする」に合わせる）:

1. 判定（GPU）: 動画ごとに 0, 1, 2, … 秒のフレームを最後の質問の時刻まで読み、Qwen3-VL-4B-Instruct（v2 と同じ手元の複製、リビジョン ebb281e）に 1 枚ずつ渡して yes / no を出させる。transformers で直接読み、bf16、貪欲デコード、1 枚の上限 100,352 画素、出力の上限は数トークン。秒ごとに生の出力と yes / no を保存する。判定は質問に関係しないので、動画ごとに 1 回だけ回し、同じ動画の質問はこの結果を使い回す
2. 数える（GPU なし）: 判定の列から no → yes の秒を拾う（最初の状態は no）。質問ごとに、質問の時刻までの数を数える
3. 答える（GPU なし）: 数に一番近い選択肢を選ぶ。数・選んだ選択肢・数が選択肢にあったかを記録する。答えるところに OneStreamer は使わない

10 本での照合（GPU なし）:

- 1 枚ずつの判定: 注釈の区間の中を yes、外を no として一致率を出す。外して yes と言った秒が、映画ではない差し込み（注釈の note にある区間）なのか、解説なのかを分けて数える
- 差し込みの始まりと no → yes の対応: 始まりを ±1.5 秒以内に拾えたか、差し込みの外で no → yes になった回数（v2 の `eval_select.py` と同じ物差し）
- 50 問の正答率を、窓 32 秒の実行（86.28）・v2 と比べる

規模: 10 本で 4,610 枚、全 33 本（170 問）で 12,338 枚。1 枚ずつで履歴を持たないので、v2（1 秒ごとに直近 32 秒の映像を渡す）よりずっと軽い。

出力: v2 と同じく、作業コピーの `Eval/outputs/OneStreamer-4B/streamingbench/<run-id>/`（git の追跡外）。

進め方: 実装の前に spec にして林の承認をもらい、実装 → GPU の空きの確認 → 10 本の順に進める。

決定（林、2026-12-13）: 数がちょうど 2 つの選択肢の真ん中に来たときは、一旦小さい方を選ぶ（v2 が大きい方へずれた傾向と逆向きにしておく、AI の案）。真ん中だった問には印を付けて記録する。

### モジュールの置き場所の案（AI、2026-12-13、未承認）

12/11 の「差し替えられるモジュール単位にし、AI の変更は diff で確かめる」に合わせ、判定・数える・答えるを別のファイルにする。差し替える判定は 1 つのフォルダにまとめ、名前で選ぶ。

```text
repro/movie_count/              （新しい枝 exp/movie-count、exp/frame-select から切る）
  judges/
    base.py          判定の約束: (動画, 秒の並び) → 秒ごとの yes / no と生の出力
    qwen_yesno.py    今回の判定（Qwen3-VL-4B、プロンプト第 2 案 = p2）
    __init__.py      名前 → 判定の登録表（"qwen_yesno": ...）
  frames.py          1 秒 1 枚の読み出し（どの判定でも共通）
  count.py           数える: no → yes の秒、質問の時刻までの回数
  answer.py          答える: 一番近い選択肢、真ん中なら小さい方
  run_judge.py       GPU: --judge qwen_yesno --prompt p2 --videos annot10 → <run-id>/judge/<動画>.json
  run_answer.py      GPU なし: 判定の結果 → 数える → 答える → <run-id>/answers.jsonl
  evaluate.py        10 本の照合
  run.sh             起動（v2 の run.sh と同じ形）
```

- 判定を足すときの diff は「judges/ にファイルが 1 つ増え、登録表に 1 行増える」だけになるはず。count.py・answer.py が変わっていたらおかしい
- 判定（GPU）と数える・答える（GPU なし）の実行を分ける。数え方や答え方を変えても GPU を回し直さなくてよい
- 「N 秒続いたら」の条件は、必要になったら判定と数えるの間に別の部品として足す（今は作らない）
- v2 の common.py（193 問の読み込み・10 本の一覧・注釈の場所・振り分け）は import して使い、v2 のファイルは変えない

### OneStreamer との関係・Counting を別経路にする設計（林の問い、2026-12-13）

林: この手法は OneStreamer とまったく関係ない。けれどコードとしては最終的に「Counting が来たら別の経路をたどる」形にしないといけない。v2 は「両方の記録を取っておき、後から来た質問が Counting ならフレームの記録を使う」だったが、今回は別の話になっている気がする。

AI の考え（未決）:

- 形としては v2 と同じに置ける。1 秒ごとの yes / no の判定は質問に関係なく、質問の時刻より前のフレームしか見ないので、「流れている間ずっと取っている 2 つ目の記録」とみなせる
  - 記録 A: OneStreamer の文字の記録 → 答える A: OneStreamer
  - 記録 B（v2）: CHANGE の秒のフレーム → 答える B: OneStreamer に残したフレームを渡す
  - 記録 C（今回）: 秒ごとの yes / no → 答える C: no → yes の回数に一番近い選択肢（OneStreamer を使わない）
  - 振り分け: 質問が来たときにどの記録・答え方を使うかを決める。チートありでは質問文で決める（映画の差し込みの問 → C、ほか → A）。クリーンでどう決めるかは別に考える
- チートありの今は、振り分けを実行中に作らなくても、後から予測を合わせれば同じ結果になる（記録 C は質問の時刻より前しか見ないため）。OneStreamer の 86.28 の実行の予測のうち、振り分けで C に回る問だけを C の答えに置き換えれば、StreamingBench 全体の点も出る。実行中に切り替える仕組みはクリーンの設計のときに作ればよい
- 振り分けもモジュールの 1 つ（「質問 → 経路の名前」）にしておけば、チートありの振り分け（質問文で決める）とクリーンの振り分けを差し替えて比べられる

決定（林、2026-12-13）: チートありの振り分けで C に回すのは、一旦映画の差し込みの 170 問だけ。残りの Counting 23 問は OneStreamer（A）のまま。

### OneStreamer のコードに足すのは振り分けだけ（林の想定、2026-12-13）

林: OneStreamer 自身のコードに足すのは、先に質問を確かめて、映画の差し込みの回数を数える問なら別の経路をたどる、という処理くらいのはず。

AI の確認:

- OneStreamer の問ごとの処理は `Eval/Proactive_Eval/OneStreamer/src/onestreamer/local_runner.py` の `infer`（1 問ずつ、記録を読む・作る → 直近 16 枚と記録で答える）。この繰り返しの先頭で振り分ければ、OneStreamer 側の差分は数行で済む。映画の問では OneStreamer の記録も作らない
- 別経路の答えは、OneStreamer の出力と同じ項目（選んだ記号・parsed_output・hit）で返し、公式の採点がそのまま通るようにする。数えた数などは項目を足して残す
- 回すのは対象の問だけ（`--sample-ids`）にし、86.28 の実行の予測と合わせて採点する（既存の `repro/reconstruct/score_streamingbench_merged.py` と同じやり方）
- 問ごとに 0 秒から判定し直すと、同じ動画の問どうしで同じ秒を何度も判定する。判定は質問に関係しないので、数える側の中で動画ごとに使い回せばよい（OneStreamer 側は知らなくてよい）
- v2 の出力はこの手法では使わない。10 本の照合で v2 の正答率と並べるだけ（12/11 の分析の表にある値を使う）
- 注意: 再現の時は公式の Eval/ のコードを変えない方針だった。実験の枝で local_runner.py を変えるのは、record-window で caption_optimized.py に測定を足したのと同じ扱い

### OneStreamer を介さずに回す別リポジトリ（林の案、2026-12-13）

林: 先に映画の差し込みの回数を数える問だけに対象を絞る機能も付け、OneStreamer を介さずに実験するリポジトリを作ってしまってもよいかもしれない。やっていることは同じで、後から統合もできる。

AI の考え: 賛成。

- 数える経路は OneStreamer の重みも記録も使わないので、OneStreamer の評価の仕組み（ジョブ・キュー・manifest）を通さなくても同じ結果になる。10 本の確かめのように何度も回すところが軽くなる
- 同じ結果にするための条件: 問（動画・質問の時刻・選択肢・正解）は 86.28 の実行の予測ファイルから読む（動画の終わりで止めた問などの直しが入ったもの）。フレームの時刻の取り方もそろえる
- 後から統合できるようにするための条件: 振り分け（質問 → 経路の名前、今は「映画の差し込みの問か」）と、数える経路の入口（動画・質問の時刻・選択肢 → 答えと記録）を、OneStreamer の local_runner.py から呼べる形にしておく。統合のときは local_runner.py に、この 2 つを呼ぶ数行を足すだけになる
- 全体の点: 86.28 の実行の予測のうち対象の問の答えを置き換えて計算する

林（2026-12-13）: リポジトリ `/mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting` を作って clone した（GitHub の tamaki-lab、まだ commit なし）。上の「モジュールの置き場所の案」（OneStreamer の作業コピーの repro/ の下）は、このリポジトリに置き換える。

### リポジトリの中の置き方の案（AI、2026-12-13、未承認）

```text
2026_12_hayashi_streamingbench_counting/
  README.md
  .gitignore                outputs/、configs/paths.yaml、__pycache__
  configs/paths.example.yaml  86.28 の予測ファイル・動画・注釈・モデルの場所（paths.yaml は手元だけ）
  sbcount/                  統合のときに OneStreamer から import する部分
    questions.py            問の読み込み（86.28 の予測ファイルの Counting 193 問）
    route.py                振り分け: 質問 → 経路の名前（今は映画の差し込みの問か）
    frames.py               1 秒 1 枚の読み出し（OneStreamer と同じ時刻の取り方）
    judges/                 差し替える判定（base.py・qwen_yesno.py・登録表の __init__.py）
    count.py                no → yes の回数
    answer.py               一番近い選択肢（真ん中なら小さい方）
    pipeline.py             入口: (動画, 質問の時刻, 選択肢) → 答えと記録
  scripts/                  実行するもの
    run_judge.py            GPU: 動画ごとに判定して保存
    run_answer.py           GPU なし: 判定 → 数える → 答える
    evaluate_annot10.py     10 本の照合
    score_merged.py         86.28 の予測と合わせた全体の点
  outputs/<日時>/           生の出力（git の追跡外）
```

- Python は OneStreamer の評価と同じ `/mnt/HDD18TB/hayashi/envs/onestreamer-eval`（Qwen3-VL と transformers が入っている）
- 置き方を決めたら、spec にして承認をもらってから実装する

### OneStreamer に組み込んだ形が先か、Counting に特化した形が先か（林が迷っている、2026-12-13）

AI の考え（未決）: Counting に特化した形を先にする。

- 今知りたいのは「1 枚ずつの yes / no で差し込みを数えられるか」。どちらで作っても答えは同じなので、組み込みはこの問いに何も足さない。プロンプトを直して 10 本で確かめる繰り返しは、特化した形の方が軽い
- 今 OneStreamer に組み込める振り分けは、チートありのもの（質問文を最初から見て決める）だけ。クリーンでは質問を最初は知らないので、v2 のように記録を並べて取り、質問が来てから選ぶ形になるはずで、作りが違う。今組み込んでも、最終の設計にはならない
- 組み込みの手間は、入口（振り分け・数える経路）の形を先に決めておけば小さい。組み込むのは、手法がうまくいくと分かってから（10 本、または 170 問の後）でよい
- 後から組み込めることを口約束にしないため、そのときに数問を両方で回して答えが一致するかを確かめる

### 10 本の結果を受けて: 映画ではない差し込みを映画と判定する（林「考えた方がいいかも」、2026-12-13）

10 本・50 問で 45/50。間違えた 5 問はすべて、映画ではない差し込みを yes と言って 1 多く数えたもの（[実験の記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-13-streamingbench-counting-movie-yesno-annot10.md)）。

画像を見て分かったこと [データ]（AI、2026-12-13）:

- yes と言った映画ではない差し込み: sample_74 の 298〜336 秒は脚本の文書（「INT. RICK'S CAFE ...」、ピンクの強調）、sample_79 の 280〜288 秒はドラマのセットの写真（黒い帯も字幕もない）。ほかに 1 秒だけのもの 2 つ（円の図の映像、「15 MINUTES LATER...」のカード）
- 注釈の映画の区間からでたらめに選んだ 18 枚のうち 17 枚は、画面の下に「作品名 (年)」の字幕があった（Toy Story (1995)、Pulp Fiction (1994) など）。映画ではない 4 か所には、この字幕がない
- 字幕のない 1 枚は sample_79 の 381〜390 秒（林の注釈では映画）。グリーンバックの撮影と完成した場面を並べる視覚効果の解説の映像だった。最後の質問（333 秒）より後なので、正解の数には関わっていない。字幕のない「映画」が残りの 23 本にもあるかは分からない

対策の候補（AI、未決）:

- A. プロンプトで「画面の下に作品名と年の字幕があること」を yes の条件にする（チートあり: このシリーズの映画のクリップには字幕が付く、という知識を使う）。いちばん単純。危険は、映画の途中で字幕が読めない・出ない秒があると no が挟まり、1 つのクリップを 2 回に数えること。ホワイトボードの手書きの作品名と取り違えないように書き分ける必要もある
- B. 判定はそのままにして、no → yes の秒だけをもう一度確かめる段を足す（例: その秒の画像に字幕があるかを聞く）。数える回数を減らす方向にしか働かないので、クリップを分けて数える危険がない。部品が 1 つ増える
- C. ならし（N 秒続いたら）。1 秒だけの 2 か所は消えるが、39 秒と 9 秒の 2 か所は残る

決定（林、2026-12-13）: **A（プロンプトで字幕を yes の条件にする）**で試す。AI は B を勧めたが、林は A がよいとした。

### プロンプト第 3 案（AI、2026-12-13、未承認）

第 2 案から、1 段落目（役割と作業、system）と最後の問いはそのまま。動画の説明と判定の基準を、字幕を条件にする形に直す。

```text
[system]
You are a frame classifier. Your task is to look at a single frame from a lecture video and decide whether the frame is part of a movie clip inserted into the lecture. Answer with only yes or no.

[user] <画像>
About the video: it is a film-studies lecture. A man explains film techniques in front of a whiteboard on an easel. Clips from movies are sometimes inserted into the lecture. Every inserted movie clip has a small printed caption with the movie title and year, such as "Titanic (1997)", centered at the bottom edge of the screen. Other inserted material, such as documents, photos, diagrams, and text cards, does not have this caption.

Answer yes if this caption with a movie title and year appears at the bottom of the screen.
Answer no if there is no such caption. A frame of the man explaining in front of the whiteboard is no, even if a movie title and year are handwritten on the whiteboard.

Is this frame part of an inserted movie clip? Answer yes or no.
```

日本語訳（user の部分）:

```text
動画について: 映画学の講義です。男性がイーゼルに載せたホワイトボードの前で映画の技法を解説します。講義の途中に、映画のクリップがときどき差し込まれます。差し込まれた映画のクリップには必ず、画面の下の端の中央に、作品名と年を印字した小さな字幕（例: "Titanic (1997)"）があります。文書、写真、図、文字だけのカードなど、ほかの差し込みには、この字幕はありません。

画面の下に、作品名と年のこの字幕があれば yes と答えてください。
この字幕がなければ no と答えてください。ホワイトボードの前で男性が解説している場面は、ホワイトボードに作品名と年が手書きされていても no です。

このフレームは、差し込まれた映画のクリップの一部ですか？ yes か no で答えてください。
```

- 第 2 案から外したもの: 上下の黒い帯の説明、no の例の長い並び（字幕の有無だけで決めさせるため）
- 確かめるときに見るもの（案）: 1 つの差し込みの中で no が挟まって 2 回以上 no → yes になった回数（A の危険）。今の照合の表は差し込みの外の no → yes しか数えていないので、区間の中の 2 回目以降の no → yes も数える

### 143 で回すときの段取り（林、2026-12-13、別のチャット「サーバ139とサーバ143のリソース連携」から共有）

- 143 の GPU 0・1・2（RTX A4000 16GB）は全部使ってよい。使う前に他のプロセスがないかを確かめる
- コードの変更と commit は 139 のリポジトリで行い、143 では直さない。実験のときだけ 143 に反映して回す
- 決定（林）: 反映は**案 A**。143 で 139 のリポジトリを ssh 越しに clone し、実験の前に `git pull` する（GitHub への push は要らない）
- 未決: 143 側のリポジトリとデータの置き場所、143 用の paths.yaml（動画の場所の読み替えのコード変更が要る）、Python 環境
- 139 で 10 本を回したときの GPU メモリの最大は 8,550 MiB（A4000 に収まる見込み、143 では未測定）

林（2026-12-13）: プロンプトだけ先に決めたい。案を 5 個くらい、日本語訳つきで。→ 下の「プロンプトの案（字幕を条件にする、5 案）」

### プロンプトの案（字幕を条件にする、5 案）（AI、2026-12-13、未承認）

system は案 2 以外、第 2 案と同じ:

```text
You are a frame classifier. Your task is to look at a single frame from a lecture video and decide whether the frame is part of a movie clip inserted into the lecture. Answer with only yes or no.
```

（あなたはフレームの分類器です。あなたの作業は、講義動画の 1 枚のフレームを見て、そのフレームが講義に差し込まれた映画のクリップの一部かどうかを判定することです。yes か no だけで答えてください。）

共通の書き出し（案 1・3・4・5 の user の最初）:

```text
About the video: it is a film-studies lecture. A man explains film techniques in front of a whiteboard on an easel. Clips from movies are sometimes inserted into the lecture.
```

（動画について: 映画学の講義です。男性がイーゼルに載せたホワイトボードの前で映画の技法を解説します。講義の途中に、映画のクリップがときどき差し込まれます。）

#### 案 1: 字幕があれば yes（第 3 案）

```text
Every inserted movie clip has a small printed caption with the movie title and year, such as "Titanic (1997)", centered at the bottom edge of the screen. Other inserted material, such as documents, photos, diagrams, and text cards, does not have this caption.

Answer yes if this caption with a movie title and year appears at the bottom of the screen.
Answer no if there is no such caption. A frame of the man explaining in front of the whiteboard is no, even if a movie title and year are handwritten on the whiteboard.

Is this frame part of an inserted movie clip? Answer yes or no.
```

（差し込まれた映画のクリップには必ず、画面の下の端の中央に、作品名と年を印字した小さな字幕（例: "Titanic (1997)"）があります。文書、写真、図、文字だけのカードなど、ほかの差し込みには、この字幕はありません。／画面の下に、作品名と年のこの字幕があれば yes と答えてください。／この字幕がなければ no と答えてください。ホワイトボードの前で男性が解説している場面は、ホワイトボードに作品名と年が手書きされていても no です。／このフレームは、差し込まれた映画のクリップの一部ですか？ yes か no で答えてください。）

#### 案 2: 字幕を見つけることだけを聞く（いちばん短い）

system も字幕を見つける作業に変える。

```text
[system]
You are a caption detector. Your task is to look at a single frame and decide whether a printed caption showing a movie title and year appears at the bottom of the screen. Answer with only yes or no.

[user] <画像>
Look at the bottom edge of the screen. Is there a small printed caption showing a movie title followed by a year in parentheses, such as "Titanic (1997)" or "Pulp Fiction (1994)"? Handwritten text on a whiteboard does not count. Answer yes or no.
```

（[system] あなたは字幕の検出器です。あなたの作業は、1 枚のフレームを見て、作品名と年を示す印字の字幕が画面の下にあるかを判定することです。yes か no だけで答えてください。／[user] 画面の下の端を見てください。"Titanic (1997)" や "Pulp Fiction (1994)" のような、作品名のあとに括弧で年が続く、小さな印字の字幕がありますか？ ホワイトボードの手書きの文字は数えません。yes か no で答えてください。）

#### 案 3: 字幕か、上下の黒い帯があれば yes（字幕が読めない秒を拾う）

```text
Inserted movie clips have a small printed caption with the movie title and year, such as "Titanic (1997)", centered at the bottom of the screen, and the movie scene usually has black bars at the top and bottom. Other inserted material, such as documents, photos, diagrams, and text cards, has neither the caption nor the black bars.

Answer yes if the movie title caption appears at the bottom of the screen, or if a movie scene is shown with black bars at the top and bottom.
Answer no otherwise. A frame of the man explaining in front of the whiteboard is no, even if a movie title and year are handwritten on the whiteboard.

Is this frame part of an inserted movie clip? Answer yes or no.
```

（差し込まれた映画のクリップには、画面の下の中央に作品名と年を印字した小さな字幕（例: "Titanic (1997)"）があり、映画の場面には上下に黒い帯があることが多いです。文書、写真、図、文字だけのカードなど、ほかの差し込みには、字幕も黒い帯もありません。／画面の下に作品名の字幕があるか、上下に黒い帯のある映画の場面が映っていれば yes と答えてください。／それ以外は no と答えてください。ホワイトボードの前で男性が解説している場面は、ホワイトボードに作品名と年が手書きされていても no です。／このフレームは、差し込まれた映画のクリップの一部ですか？ yes か no で答えてください。）

#### 案 4: 映画の場面で、かつ字幕がある（2 つとも要る）

```text
Every inserted movie clip shows a scene from a movie together with a small printed caption with the movie title and year, such as "Titanic (1997)", centered at the bottom edge of the screen.

Answer yes only if both of the following are true: (1) the frame shows a scene from a movie, and (2) the movie title caption appears at the bottom of the screen.
Answer no in all other cases, including the man explaining in front of the whiteboard (even if a movie title is handwritten on the whiteboard), documents, photos, diagrams, text cards, and black or blank frames.

Is this frame part of an inserted movie clip? Answer yes or no.
```

（差し込まれた映画のクリップには必ず、映画の場面と、画面の下の端の中央に作品名と年を印字した小さな字幕（例: "Titanic (1997)"）が一緒に映ります。／次の 2 つがどちらも当てはまるときだけ yes と答えてください: (1) 映画の場面が映っている、(2) 画面の下に作品名の字幕がある。／それ以外はすべて no と答えてください。ホワイトボードの前で男性が解説している場面（ホワイトボードに作品名が手書きされていても）、文書、写真、図、文字だけのカード、黒い画面や何も映っていない画面も含みます。／このフレームは、差し込まれた映画のクリップの一部ですか？ yes か no で答えてください。）

#### 案 5: 案 1 に、この講義で間違えた差し込みを名指しで足す

```text
Every inserted movie clip has a small printed caption with the movie title and year, such as "Titanic (1997)", centered at the bottom edge of the screen.

Answer yes if this caption with a movie title and year appears at the bottom of the screen.
Answer no if there is no such caption. In this lecture, inserted material without the caption includes a page of a screenplay, a still photo of a TV or film set, a title card such as "15 MINUTES LATER...", a diagram, and a clip of another lecturer. These are all no. A frame of the man explaining in front of the whiteboard is also no, even if a movie title and year are handwritten on the whiteboard.

Is this frame part of an inserted movie clip? Answer yes or no.
```

（差し込まれた映画のクリップには必ず、画面の下の端の中央に、作品名と年を印字した小さな字幕（例: "Titanic (1997)"）があります。／画面の下に、作品名と年のこの字幕があれば yes と答えてください。／この字幕がなければ no と答えてください。この講義では、字幕のない差し込みとして、脚本のページ、テレビや映画のセットの写真、"15 MINUTES LATER..." のような文字のカード、図、別の講師の映像があります。これらはすべて no です。ホワイトボードの前で男性が解説している場面も、ホワイトボードに作品名と年が手書きされていても no です。／このフレームは、差し込まれた映画のクリップの一部ですか？ yes か no で答えてください。）

- 案 5 は、10 本の照合で間違えたものそのものを書き込むので、10 本の数字はよく見えやすい（チートありの中でも強い使い方）。残りの 23 本で確かめないと効き目が分からない

決定（林、2026-12-13）: **案 4（映画の場面で、かつ字幕がある）**で 10 本を回す。

143 で回すための段取りの案（AI、2026-12-13、未承認）:

- 139 の GPU 0〜3 はほかの人の job で埋まっている（ray の Learner など）。143 の GPU 0・1・2 は空いている
- 143 の既存の環境は torch 2.14・transformers 5.19 で flash-attn がなく、139 の onestreamer-eval（Python 3.10、torch 2.6.0+cu124、transformers 4.57.6、flash-attn 2.7.4.post1）と違う。143 はインターネットにつながる
- 送るもの: 映画の問の動画 33 本（実体 3.97 GiB）、注釈の json 10 個、予測ファイル（20 MB）、Qwen3-VL-4B（8.3 GB）

### 映画であることを理解させるプロンプト（林の方針、2026-12-13）

林: 字幕などの手がかりより、映画であるか否かを判定できるようにした方が簡単で綺麗。映画であることを理解させるプロンプトを作りたい。

案 4（字幕を条件にする、43/50）は写真・カードを消したが、文字のある画面（脚本のページ、講師の名前の字幕）で取り違えた。

#### 案（AI、2026-12-13、未承認）

system はどれも第 2 案と同じ。案 M1〜M3 の user は、次の書き出しのあとに続ける。

```text
About the video: it is a film-studies lecture. A man explains film techniques in front of a whiteboard on an easel. Short excerpts from movies are sometimes inserted into the lecture as examples.
```

（動画について: 映画学の講義です。男性がイーゼルに載せたホワイトボードの前で映画の技法を解説します。講義の途中に、例として映画の短い抜粋がときどき差し込まれます。）

**M1: 映画の場面とは何かを定義する**

```text
A movie scene is footage from a film: a photographed or animated shot in which actors or animated characters appear in the story world of the film, with cinematic framing and lighting. It is often shown in widescreen with black bars at the top and bottom.
The lecture also inserts other material that is not a movie scene: pages of text (including a film script), notes, diagrams, title cards, photos of sets or of filmmaking, and recordings of people teaching or talking to the camera.

Answer yes if the frame shows a movie scene.
Answer no if the frame shows the man explaining in front of the whiteboard, or any other material that is not a movie scene.

Is this frame part of an inserted movie clip? Answer yes or no.
```

（映画の場面とは、映画の映像です。俳優やアニメのキャラクターが映画の物語の世界の中に現れる、撮影された、またはアニメーションのショットで、映画らしい構図と照明があります。上下に黒い帯のある横長の画面で映ることが多いです。／講義には、映画の場面ではないものも差し込まれます: 文章のページ（映画の脚本を含む）、メモ、図、文字のカード、セットや撮影の様子の写真、人が教えたりカメラに向かって話したりする映像。／映画の場面が映っていれば yes と答えてください。／ホワイトボードの前で男性が解説している場面、または映画の場面ではないものなら no と答えてください。／このフレームは、差し込まれた映画のクリップの一部ですか？ yes か no で答えてください。）

**M2: 2 つの点を両方確かめさせる**

```text
Answer yes only if both of the following are true:
(1) The frame is footage of a scene, not text, a document, a diagram, or a graphic.
(2) The scene is part of the story of a movie: actors or animated characters acting in the world of the film, not a teacher, a lecture, or a photo of a set or a film crew.
Answer no otherwise. The man explaining in front of the whiteboard is no.

Is this frame part of an inserted movie clip? Answer yes or no.
```

（次の 2 つがどちらも当てはまるときだけ yes と答えてください: (1) 文章、文書、図、グラフィックではなく、場面の映像である。(2) その場面が映画の物語の一部である: 俳優やアニメのキャラクターが映画の世界の中で演じている。教師、講義、セットや撮影スタッフの写真ではない。／それ以外は no と答えてください。ホワイトボードの前で男性が解説している場面は no です。／このフレームは、差し込まれた映画のクリップの一部ですか？ yes か no で答えてください。）

**M3: 講義の資料か、映画そのものの抜粋かで分ける**

```text
Everything in this video is one of two kinds:
- Lecture material: the man explaining at the whiteboard, and anything prepared to support his explanation, such as scripts, notes, diagrams, title cards, photos, and other teaching videos.
- Movie excerpt: a clip taken directly from a released movie, showing the movie itself as the audience sees it in a theater.

Answer yes if the frame is a movie excerpt. Answer no if it is lecture material.

Is this frame part of an inserted movie clip? Answer yes or no.
```

（この動画の中のものは、すべて次の 2 種類のどちらかです: ・講義の資料: ホワイトボードで解説する男性と、その解説を助けるために用意されたもの（脚本、メモ、図、文字のカード、写真、ほかの教える映像など）。・映画の抜粋: 公開された映画からそのまま取り出したクリップで、観客が映画館で見る映画そのものを映している。／映画の抜粋なら yes、講義の資料なら no と答えてください。／このフレームは、差し込まれた映画のクリップの一部ですか？ yes か no で答えてください。）

**M4: いちばん短い（動画の説明を入れない）**

```text
Is this frame a shot taken directly from a movie, that is, a scene of the film itself as shown in a theater? Pages of text, notes, diagrams, title cards, photos, and people giving a lecture are not. Answer yes or no.
```

（このフレームは、映画からそのまま取り出したショット、つまり映画館で上映される映画そのものの場面ですか？ 文章のページ、メモ、図、文字のカード、写真、講義をしている人は違います。yes か no で答えてください。）

- どの案も、出力は yes / no だけ（理由を書かせない）。1 枚だけでは、映画の場面と、セットの写真のような静止画との区別は難しいことがある
- 「脚本」「セットの写真」「ほかの教える映像」は、10 本で間違えたものから足した言葉（チートありの使い方）

### 「短さ」「最後の問い」「動画の説明」を分けて比べるプロンプト（AI、2026-12-13、未承認）

10 本の比較（m1〜m4）で m4 が 46/50。林の問い「なぜ短いプロンプトでうまくいく？」に対し、AI は「短さではなく、最後の問いの言い方と動画の説明の有無が効いた」と推測した（m1〜m3 は最後の問いが第 2 案と同じ「inserted movie clip」で、m3 は第 2 案と 4,610 秒すべて同じ）。3 つを分けるため、user の文を 3 つの部品の組み合わせで作る。system はどれも第 2 案と同じ。

部品（どれも m1・m4 の文をそのまま使う）:

- **I（動画の説明）**: `About the video: it is a film-studies lecture. A man explains film techniques in front of a whiteboard on an easel. Short excerpts from movies are sometimes inserted into the lecture as examples.`
  - 訳: 動画について: 映画学の講義である。男性がイーゼルの上のホワイトボードの前で映画の技法を説明する。例として、映画の短い抜粋がときどき講義に差し込まれる。
- **B（長い説明）**: m1 の本文。`A movie scene is footage from a film: a photographed or animated shot in which actors or animated characters appear in the story world of the film, with cinematic framing and lighting. It is often shown in widescreen with black bars at the top and bottom.` / `The lecture also inserts other material that is not a movie scene: pages of text (including a film script), notes, diagrams, title cards, photos of sets or of filmmaking, and recordings of people teaching or talking to the camera.` / `Answer yes if the frame shows a movie scene.` / `Answer no if the frame shows the man explaining in front of the whiteboard, or any other material that is not a movie scene.`
  - 訳: 映画の場面とは、映画の映像で、俳優やアニメのキャラクターが映画の物語の世界に現れる、撮影またはアニメのショット（映画らしい構図と照明）。上下に黒い帯のある横長で映ることが多い。／講義には、映画の場面ではないものも差し込まれる: 文字のページ（脚本を含む）、メモ、図、タイトルカード、セットや撮影の写真、教えている人やカメラに向かって話す人の映像。／映画の場面なら yes。／ホワイトボードの前で説明する男性、または映画の場面ではないものなら no。
- **最後の問い**（どちらか 1 つ）
  - **Qi（差し込みを聞く）**: `Is this frame part of an inserted movie clip? Answer yes or no.`（第 2 案・m1〜m3 と同じ）
    - 訳: このフレームは差し込まれた映画クリップの一部ですか？ yes か no で答えてください。
  - **Qs（映画そのものを聞く）**: `Is this frame a shot taken directly from a movie, that is, a scene of the film itself as shown in a theater? Pages of text, notes, diagrams, title cards, photos, and people giving a lecture are not. Answer yes or no.`（m4 の user そのもの）
    - 訳: このフレームは、映画からそのまま取ったショット、つまり劇場で上映されるときの映画そのものの場面ですか？ 文字のページ、メモ、図、タイトルカード、写真、講義をしている人は違います。yes か no で答えてください。

組み合わせ（user = I・B・問いを、この順に改行でつなぐ。B と問いの間は空行 1 つ、m1 と同じ）:

| 版 | I | B | 問い | 備考 |
|---|---|---|---|---|
| x1 | なし | なし | Qi | 新 |
| m4 | なし | なし | Qs | 済（46/50） |
| x2 | あり | なし | Qi | 新 |
| x3 | あり | なし | Qs | 新 |
| x4 | なし | あり | Qi | 新 |
| x5 | なし | あり | Qs | 新 |
| m1 | あり | あり | Qi | 済（44/50） |
| x6 | あり | あり | Qs | 新 |

- 読み方: 問いだけ違う組（x1 と m4、x2 と x3、x4 と x5、m1 と x6）で「最後の問い」、I だけ違う組で「動画の説明」、B だけ違う組で「長さ（説明の量）」の効きを見る
- 注意
  - 「長さ」は中身のある説明を足すことで、意味のない文で長くするのではない。長さと説明の中身は分けられない
  - Qs には除外のリスト（文書・図・写真・講義をしている人）が入っている。「問いの言い方」と「問いのすぐ隣の除外のリスト」は、この組み合わせでは分けられない
  - system には「a movie clip inserted into the lecture」があり、どの版でも同じ。「inserted」という語を完全になくした版はこの中にない
  - B は「the man explaining in front of the whiteboard」と書くので、I なし（x4・x5）では「the man」が前に出てこない
  - B の中にも「The lecture also inserts other material」とある
- 回す量: 新しい 6 版。m1〜m4 と同じく 143 の GPU 0・1・2 で 1 版 10〜11 分、合わせて 65 分ほど

### プロンプトと短い no を無視するだけで足りるか（林の問い、2026-12-14）

林の問い: 仕組みとしては、プロンプトと短い no を無視するもの（ならし）の 2 つを変えるくらいで、ほかに大きな変更はなさそうか。

**机上の確かめ [実験]**（AI、新しい推論なし。m4 の 170 問の判定 `outputs/2026-12-13_19-12-23_m4_all/` に、ならしを後から当てた）

| ならし | 170 問の正答 |
|---|---|
| なし | 149 |
| 前後が yes の N 秒以下の no を yes にする、N = 1 | 151 |
| N = 2 | 151 |
| N = 3 | 144 |
| N = 4、5 | 130 |
| N = 4 に加えて 1〜2 秒以下の yes を消す | 130 |
| N = 8、1 秒以下の yes を消す | 113 |

- 注釈のある 10 本では、差し込みと差し込みの間の講義が 3・4・4・5・5 秒しかない場所がある（sample_74・72・80・77）。N を 3 以上にすると、別々の差し込みをつなげてしまう
- 残る間違い（sample_93・95・96・98・99）は、1〜2 秒の no ではなく、差し込みの中の数秒以上の no や、差し込み全体の no（Family Guy、Gertie the Dinosaur、着色した記録映像）。ならしでは直らない

**AI の読み**

- ならしは 1〜2 秒なら少し効く（+2 問）が、主な問題は判定そのもの（劇映画ではない映像を no と言う）
- 仕組みを変える案（AI、未決）: 1 枚ずつ映画かを聞いて数える代わりに、(1) 講師の画面かどうかで区間に切る（講師の画面は見た目がそろっていて判定しやすい）、(2) 講師の画面ではない区間ごとに、映画の差し込みかを決める（区間の中の yes の割合、字幕の有無など）。正解は「講師の画面から離れた回数」で数えているように見える（sample_95 で 6 作品の連続を 1 回）ので、それと合う。区間の中の no の入れ替わりの影響を受けない。ただし、講師の画面ではない映画ではない差し込み（写真・脚本・カード）を区間ごとに落とす判定は要る

### 正解は GPT-4o が作ったもので、映画ではないシーンも数えている（林の結論、2026-12-15）

**経緯**

- system の文（全版共通）にも「lecture video」「a movie clip inserted into the lecture」が入っていて、user の文の動画の説明（I）と内容が重なっていることを確認した。I を外した版（x1・m4・x4・x5）も、system には講義に差し込まれたという前提が残っている
- 林: 1 フレームを渡して映画かどうかを判定するのに、差し込まれたかどうかを気にする必要はないのではないか。初心に帰って「映画かどうか」を判定させた方がいい気がする
- 林の注釈の基準: 主観で映画の映像だと判断したものを映画とした。字幕と年のない映像もあり、それを数えないと正解と合わない、という意識も入っていたと思う
- 林: 正解に合わせる注釈より、映画にしっかり合わせた注釈の方が合っているのではないか

**注釈の区間の中身 [データ]（AI、2026-12-15）**

- 注釈の 215 区間で真ん中のフレームの画面下を見ると、210 区間に作品名と年の字幕があった
- 字幕のない 5 区間: sample_90 360〜381 秒（The Greatest Showman の字幕が消えた続き）、sample_91 258〜262・278〜282・300〜305 秒（クレショフ効果の実験と思われる白黒の映像）、sample_79 381〜390 秒（Avengers: Endgame の場面のあと、グリーンバックの撮影の映像）
- 字幕はあるが一般には映画と呼ばないもの: Sesame Street (1975)（sample_86）、"Family Guy" I Never Met the Dead Man (1999)（sample_93）、"Money for Nothing" - Dire Straits (1985)（sample_98）、The Horse in Motion (1878)（sample_97、連続写真）、Possibly in Michigan (1983)・Modern Times Forever (2011)（sample_99）
- この区間と、注釈の外で映画かもしれない区間（sample_95・96・97）を表にして、林が確認した

**StreamingBench の作り方 [文献]（arXiv 2411.03628、3.2 節）**

- "For real-time visual understanding tasks and the proactive output task, we first sample frames from the video at 1 fps and use GPT-4o to generate captions for every 20 frames."
- "Using these timestamped, fine-grained captions, GPT-4o then generates QA pairs for different tasks and automatically assign a question timestamp."
- "we implement a rigorous human verification process for both automatically generated and manually annotated QA pairs."
- Counting は real-time visual understanding に入る。Counting を名指しした説明はなく、この作り方が Counting にも当てはまるというのは推測。付録は直接読めていない

**林の結論（2026-12-15）**

- StreamingBench の正解も VLM（GPT-4o）が作っていて、そのために映画ではないシーンも数えている、ということにする
- AI の読み: 20 秒ごとの説明文から数えたなら、sample_95 の 6 作品の連続を 1 回、sample_99 の講師の画面をはさんだ 2 回を 1 回と数えていることも説明がつく（推測）

**注釈の変更（林、2026-12-15）**

- sample_96: 87〜119 秒を足した（5 → 6 区間）
- sample_97: 75〜79・101〜120・173〜176 秒を足した（2 → 5 区間）
- 12/14 版は `/mnt/HDD18TB/hayashi/data/_annotations/streamingbench_movie_insertions_2026-12-14_snapshot/` に控えた。これまでの実験の結果は 12/14 版で出したもの

### 答える段階に、VLM で選択肢を選ぶ形を足す（林、2026-12-15）

**林の方針**

- 今の答える段階（no → yes の回数に一番近い選択肢を機械的に選ぶ）に加えて、もう一度 VLM に通して選択肢を選ばせる機能を足す
- 今後は、機械的に選ぶものと VLM で選ぶものの両方で測っていく

**決定（林、2026-12-15）**

- VLM に渡すのは、no → yes になった秒のフレーム（差し込み 1 回につき 1 枚）と、質問文と、選択肢（AI が挙げた 3 案のうち A。ほかは、回数を文字で渡す B と、フレームと回数を両方渡す C）
  - 林: 多くのフレームを持ってきたときにさらに選ばせる機能も、プロンプト次第で足せる
- 1 回につき取るフレームは、no → yes になった秒の 1 枚（yes の続きの真ん中や、複数枚を取る案もあった）
- 選ばせる VLM は Qwen3-VL-4B-Instruct（1 秒ずつの判定と同じ）。あとで 8B と比べられるよう、モデルは設定で替えられるようにする
- no → yes が 0 回の問（フレームが 0 枚）は VLM を呼ばず、機械的なやり方と同じく 0 に一番近い選択肢を選ぶ（AI が挙げた 3 案のうち 1。ほかは、画像なしで「フレームは 0 枚」と添えて選ばせる 2、画像なしで質問と選択肢だけ渡す 3）
  - 林: 渡すフレームがなければ VLM を通す意味がない
  - 問ごとに VLM を呼んだかを出力に残し、VLM が選んだ問だけの正答も出せるようにする
  - [データ] x4・m4 とも 170 問のうち 56 問が 0 回。56 問とも正解は 0 で、機械的なやり方で全問正解。正解が 0 の問はこの 56 問だけ
- 渡すフレームは縮めず、元の 1280×720 のまま（AI が挙げた 3 案のうち 3。ほかは、判定と同じ 416×224 の 1、半分の 640×360 の 2）
  - AI の理由: k 秒のフレームの作品名と年の字幕は小さい文字で、見分けの手がかりになる。VLM を呼ぶのは 114 問で 1 問 1 回なので、時間はあまり増えない
  - [データ] x4 で 1 問に渡す枚数は多くが 4〜7 枚、いちばん多い問で 15 枚（1 枚約 880 トークン、15 枚で約 13,000 トークン）。A4000（16GB）に収まるかは、実装後にまずこの問で確かめる
- フレームは時刻の順に並べ、それぞれの前に番号だけを添える（例 `Frame 1:`）（AI が挙げた 3 案のうち 2。ほかは、何も添えない 1、番号と動画の中の時刻を添える 3）
  - AI は 3 を勧めた（同じ差し込みの中での 2 回目の no → yes は 2〜4 秒しか離れていないことが多く、手がかりになる）。ただ、時刻を見せると間の短い別々の差し込みまでまとめる方向に引っ張られるおそれもあり、林は 2 を選んだ
- まずは、VLM には選択肢の記号（A〜D）だけを答えさせる（AI が挙げた 3 案のうち 1。ほかは、数えた回数と記号を答えさせる 2、考えた過程を書いてから記号を答えさせる 3）
  - どこで間違えたかは、選んだ選択肢の数・機械的なやり方の回数・正解を並べれば分かる
  - どのフレームを数えるかを選ばせる形（2・3 の延長）は、プロンプトを差し替えれば足せるように作る
- 記号として読めない答えは、あとで扱うのではなく、出ないように作る（林）。仕組みはプロンプトだけ: 最後に答え方をはっきり書き、出す長さを数トークンに絞る（AI が挙げた 2 案のうち 1。もう 1 つは、最初の 1 トークンを A〜D の 4 つの中から確率で選ばせる 2）
  - [データ] 1 秒ずつの判定（x4・m4・x1・x5 の 170 問、4 × 12,338 回）は、最後に `Answer yes or no.` と書いて greedy・4 トークンで出させ、読めない答えは 0 回。生の出力も全部 `yes` か `no` ちょうど
  - 生の出力は問ごとに残す。万一読めない答えが出たら、点を付ける前に止めてプロンプトを直す
- プロンプトの流れ（林）: 入力のフレームの枚数は差し込みの回数になり得る候補。その中から実際に映画だと分かるものを厳選して数え、その数から選択肢を選ばせる
  - AI が挙げた、フレームが何かの説明 3 案（なし・事実だけ・事実に加えて映画ではないものや同じ差し込みの 2 枚目を数えないよう頼む）からは選ばず、林が上の流れを足した
  - 「映画の場面」の説明は、1 秒ずつの判定の x4 の本文（映画の場面の定義と、映画ではない差し込みの例）をそのまま入れる（AI が挙げた 2 案のうち 2。もう 1 つは説明せず VLM に任せる 1）。判定と同じ物差しで厳選させる
  - AI の注意: 答えは記号だけなので、厳選は頭の中でさせることになり、本当にしているかは出力から見えない。また、正解は映画ではない差し込みも数えているので（12/15 の結論）、厳選で点が下がる問もあり得る。まずこの形で測り、どの問で上がり下がりしたかを見る
- system は、役割と答え方だけを短く書く（判定と同じ組み立て。AI が挙げた 2 案のうち 2。もう 1 つは置かない 1）。答え方は system と user の最後の両方に書く
- まずは x4 の判定（`outputs/2026-12-14_17-10-09_x4_all/`、機械的に選んで 155/170）にだけかける（AI が挙げた 3 案のうち 1。ほかは、x4 と m4 の 2、x1・x4・x5・m4 の 4 つ全部の 3）。判定はやり直さない
  - 114 問で、15 枚の問がメモリに収まるか・記号だけで答えるか・正答がどう動くかを確かめてから、残りの判定にかけるかを相談する
- 組み上げたプロンプト（2026-12-15 に林に見せたもの。実装前に spec で確定する）

```text
[system]
You are a video analyst. You will see candidate frames from a lecture video and answer a multiple-choice question about how many movie clips have been inserted. Answer with only the option's letter.

[user]
Frame 1: [画像]
Frame 2: [画像]
...

The frames above are candidates for movie clips inserted into this person's explanation. Each frame was taken from the video so far, at a moment when the video switched from the lecture to something else. So the number of frames is the largest possible number of insertions.

A movie scene is footage from a film: a photographed or animated shot in which actors or animated characters appear in the story world of the film, with cinematic framing and lighting. It is often shown in widescreen with black bars at the top and bottom.
The lecture also inserts other material that is not a movie scene: pages of text (including a film script), notes, diagrams, title cards, photos of sets or of filmmaking, and recordings of people teaching or talking to the camera.

First, look at each frame and keep only the frames that clearly show a movie scene. Then count the frames you kept, and choose the option closest to that count.

Question: How many times in total have movie clips been inserted during this person's explanation so far?
Options:
A. 1
B. 3
C. 4
D. 0
Answer with the option's letter from the given choices directly.
```

**no → yes になった秒のフレームの確認 [データ]**（AI、2026-12-15。x4 の 33 本の判定 `outputs/2026-12-14_17-10-09_x4_all/` の no → yes 230 回すべてで、k−1・k・k+1・k+2 秒のフレームを並べて見た。注釈は 12/15 版）

- k 秒のフレームに講師が映っていたものはなかった。講師が映っているのは k−1 秒の方。劇映画の差し込みでは、k 秒でほぼ必ず作品名と年の字幕が出ている
- 注釈の始まりとの比べ: 同じ秒 103 回、1 秒後 103 回、1 秒前 1 回、区間の中での 2 回目の no → yes 8 回、注釈の外 15 回
- 切り替わりの途中のフレーム: 白く飛ぶ切り替え（sample_85・95）は k−1 秒の方。k 秒が重ね合わせの途中だったのは 2 回で、どちらも映画ではない差し込み（sample_74 の 297 秒の脚本、sample_79 の 280 秒のセットの写真）
- 注釈の外の 15 回: セットの写真、TV 番組（TMZ）、クレーンなどの撮影の舞台裏、脚本、「15 MINUTES LATER」のカード、レンズの実演、ストップモーションの舞台裏など
- 区間の中での 2 回目の 8 回: sample_96・97 の字幕のない記録映像、sample_98 の Gertie、sample_73 の雑誌の表紙など。直前の no → yes と同じ作品に見える
- 同じ作品が別々の差し込みで何度も出る動画がある（sample_72 の Toy Story、sample_91 のクレショフ効果の映像、sample_90 の The Greatest Showman）。同じ作品をまとめる、という頼み方は危ない
- yes の続き 1 つの中で作品が変わることがある（見た限り 6 回。sample_83 の 2001 → A Trip to the Moon など）

### 判定は 4B、回答は 8B にする理由をどう示すか（林の問い、2026-12-15）

**経緯**: VLM で選ぶ形（s1）は、4B で 104/170、モデルだけ 8B に替えて 126/170 だった（機械的に選ぶ形は 155/170）。全部違う作品の 5 枚以上の問は、4B 2/14 → 8B 11/14 で、4B が 5 枚以上を数えきれないという仮説を支えた（[4B の記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-15-streamingbench-counting-vlm-choice-s1-x4.md)、[8B の記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-15-streamingbench-counting-vlm-choice-s1-x4-8b.md)）。

**林の問い**: 回答のモデルをなぜ 8B にしたのか、と聞かれる。判定は 4B で十分だが、回答は 4B では足りなかった、ということを示さないといけない。

**示すことと、いまの材料**（AI が整理）

- 回答は 4B では足りない: 材料あり（上の 2/14 → 11/14。変えたのはモデルだけ）
- 判定は 4B で十分: 材料なし。判定を 8B で回したことはない。x4 のプロンプトのまま判定だけ 8B にして 170 問を回し、正答（今 155/170）・差し込みの始まりの拾い方・注釈の外の yes・区間の中の 2 回目の no → yes が 4B とほぼ変わらないかを見れば確かめられる
- 理由づけの柱になりそうなこと: 呼ぶ回数の違い [データ]。判定（4B）は動画の 1 秒ごとに呼び、170 問で 12,338 回・5,673 秒（1 枚 約 0.46 秒）。回答（8B）は質問ごとに呼び、114 回・384 秒（1 問 約 3.4 秒）。ストリーミングでは判定はずっと動き、回答は質問が来たときだけなので、ずっと動く部分は軽いモデル、たまに動く部分は重いモデルでよい、と言える
- 注意: いまは 8B で選んでも機械的に選ぶ形に負けている。「なぜ回答を 8B に」の前に「なぜ VLM で選ぶのか」を問われる

**決定（林、2026-12-15）**: 回答のプロンプトの改善を先にし、VLM で選ぶ形が機械的に選ぶ形を上回るか確かめる。判定を 8B で回して「判定は 4B で十分」を確かめるのは、その後（AI が挙げた 2 案のうち 1。もう 1 つは判定の 8B を先に回す 2）。判定の 8B は、143 では GPU 2 枚の組（0・2 か 1・2）で 1 本しか回せず、数時間かかる見込み

**143 の GPU について [データ]**（AI、2026-12-15）: GPU 0 と 1 の組は P2P の直接コピーでデータが壊れる。8B のように 2 枚に分けて載せるときは、0・2 か 1・2 の組を使う

### 8B で正答を上げる: 同じ映画を数えさせる（林、2026-12-15）

- **決定（林）**: 同じ作品でも別の差し込みとして数える 2 文を足した版 s2 を 8B で回す → 133/170（[記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-15-streamingbench-counting-vlm-choice-s2-x4-8b.md)）。重なりが 3 回以上の問には効かなかった
- **林**: 「もっと厳選を緩くした方がいい」。続けて、AI が緩める方向そのものに話を寄せたのを正して「同じ映画を数えるようにするために緩くする必要がある。目的がルールを緩くする方に引っ張られている」
- **AI の見立て [仮説]**: 厳選（はっきり映画と分かるものだけを残す）を頼むと、フレームどうしを比べて同じ映画の 2 枚目以降を外す。比べるのをやめさせ、同じ映画でも数えると書く文に置き換える
- **決定（林）**: その文に置き換えた版 s3 を 8B で回す → 147/170（s2 から 16 問増え 2 問減った。重なり 3 回以上も 4 → 9/15。[記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-15-streamingbench-counting-vlm-choice-s3-x4-8b.md)）。機械的に選ぶ形（155）にはまだ 8 問届かない
- **負けた 15 問のフレームを見た**（[記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-15-streamingbench-counting-vlm-choice-s3-x4-8b.md)の「負けた 15 問のフレームを見た」）: 作品でまとめたのが確かな問 5。残り 10 問は、映画ではない・暗いフレームを外したのか、ほぼ同じ絵をまとめたのか、答えの文字からは分からない

### 話し合いの前提: フレームを数えないことはほとんどない（林、2026-12-15）

- **林**: 判定の段階（no → yes のフレームを選ぶところ）ですでにうまくいっているので、うまくいっていない数問だけがうまくいく仕組みにしないといけない。そこが難しい。基本的に「フレームを数えない」動作はほとんど行われない、という前提で話し合う
- **それを裏づける数 [データ]**（AI、x4 の判定）: no → yes 230 回のうち、外すべきもの（注釈の外 15、区間の中の 2 回目 8）は 23 回（1 割）。VLM を呼ぶ 114 問では、渡すフレーム 629 枚のうち外すべきは 51 枚（約 8%）で、1 枚も外さなくてよい問が 85 問
- **s3 の外し方 [データ]**: 1 枚も外さなくてよい 85 問のうち 14 問で外してしまい、外すべき 29 問では 20 問で正しく外した。いまは外しすぎている
- **決定（林、2026-12-15）**: 同じ差し込みの中での 2 回目は、答える段階で扱わない。フレームを選ぶ（判定の）段階で起こらなければいい事象だから。答える段階で外す理由は、映画ではない差し込みだけを考える
- **外すべき 15 回（x4 の判定で、注釈の外の no → yes）を見た [データ]**（AI、2026-12-15。[図](../../../lab/projects/agentic-streaming-videoqa/experiments/figures/2026-12-15-x4-not-in-annotation-15.jpg)。作り方は `make_sheets.py` と同じく `iter_frames` で切り出し、生の出力は `outputs/2026-12-15_19-45-28_x4_vlm_s3_8b_losses/far_events.jpg`）
  - 文字・図・タイトルカード 3: 物語の円の図と講義する人（sample_73）、脚本のページ（sample_74）、「15 Minutes Later...」（sample_76）
  - 撮影の舞台裏の写真・映像 6: セットの写真（sample_79）、録音係の写真 2（sample_87）、クレーンやカメラの映像 2（sample_87）、人形アニメを動かす手（sample_98）
  - 写真 2: 投球する女性（sample_95）、マイブリッジの馬の連続写真（sample_97）
  - 講義のために撮った説明の映像 2: 同じ女の子をレンズを替えて撮ったもの、「Extreme Wide Angle Lens: 18mm」の文字つき（sample_85）
  - TV のインタビュー 1: TMZ（sample_87）
  - 映画の 1 場面に見えるもの 1: 白黒の皿とコップ（sample_91、字幕なし）
- **反対に、注釈にあって数えるべきなのに s3 が外した候補**（負けた 15 問から）: TV 番組（Sesame Street、Family Guy）、2 人の Joker を並べた比べる絵、暗いフレームや人の写らないフレーム
- **AI の見立て [仮説]**: 外すべきものはほとんど「映画についての素材」（文字・舞台裏・写真・説明の映像）で、x4 の定義の 2 段落目に並べたものとほぼ重なる。一方で x4 の定義の 1 段落目（映画からの場面）は TV 番組を外す書き方になっており、注釈と合わない

### 映画ではない差し込みの線引き（林の問い、2026-12-15）

- **林**: 注釈は答え（正解）に合うように付けた。だから TV 番組でも、注釈になるケースとならないケースがある。その線引きをどうするかを考えた方がよい
- **字幕の有無で分けると [データ]**（AI、x4 の判定の no → yes 230 回、字幕は no → yes の秒のフレームで AI が書き起こしたもの）
  - 動画が付けた「作品名 (年)」の字幕があるフレーム 202 回は、すべて注釈の中。注釈の外の 15 回は、すべて字幕なし
  - TV 番組でも、字幕のある Sesame Street・Family Guy は注釈の中、字幕のない TMZ のインタビューは注釈の外。マイブリッジも、字幕のある The Horse in Motion は注釈の中、字幕のない馬の連続写真（sample_97 の 199 秒）は注釈の外
  - 字幕なしで注釈の中の 13 回（[図](../../../lab/projects/agentic-streaming-videoqa/experiments/figures/2026-12-15-x4-annotated-without-caption-13.jpg)、+0・+3・+6 秒）
    - 区間の中の 2 回目 6 回（sample_96 の古い記録映像 4、sample_97 の 2）: 答える段階では扱わない（上の決定）
    - 差し込みの始まりの 1 秒後で、後から字幕が出るか出そうなもの 4 回: sample_77 の 2 人の Joker（+6 秒で The Dark Knight の字幕）、sample_90 の暗い劇場（The Greatest Showman）、sample_97 の 174 秒（マイブリッジの女性 → 馬の絵）、sample_97 の 102 秒（男と女の子が装置で遊ぶ TV 番組のような映像。字幕は未確認）
    - 字幕のない差し込みの始まり 3 回: sample_91 のクレショフの実験（同じ男の顔のあとに皿・寝ている女・棺の女）。正解はこれを数えている。ただし同じ流れの 263 秒（皿）は注釈の外
- **AI の見立て [仮説]**: 正解（GPT-4o が作った）の線引きは、ほぼ「講義が作品名の字幕を付けて引いた作品」で説明できる。映画か TV かではない。例外は sample_91 のクレショフの実験くらい。字幕に頼るのは、この動画の作りと正解の作り方に寄せた線引きなので、チートありでは使えても、クリーンな条件に持ち込むときは「評価セットの中身が設計に入る」問題（未解決）に当たる
- **決定（林、2026-12-15）**: 字幕で線を引くのは駄目（ややこしい）。「映画か否か」という条件で、行けるところまで正答を上げる。正解と矛盾するケース（字幕のある TV 番組を正解が数えるなど）は当然あるが、そこを見て合わせにいくのは良くない
- **AI の案（2026-12-15）**: 「映画ではないと確信したときだけ外す」仕組みを、(1) 今の形（VLM が全部のフレームを見て選択肢を選ぶ）のままプロンプトの既定を逆にする、(2) 8B に 1 枚ずつ映画か否かを聞き、数えるのはコードにする、の 2 つで考えた。AI は (2) を推した
- **決定（林、2026-12-15）**: プロンプトにはまだ精度を上げる余地がある。今の形のまま、映画ではないと確信したら外す仕組みを考えていく（(1) の方向）
- **AI の見立て [仮説]**: s3 の「映画の場面が写っているフレームを数える」と定義の 1 段落目（俳優・映画らしい構図と光）は、フレームが映画らしいと示せないと数えない書き方。暗いカーテン・コップの寄り・人の写らない路地が外される原因になっていそう
- **決定（林、2026-12-15）**: 立場を逆にする。既定は全部数え、映画ではない（定義の 2 段落目に並べた種類のどれか）とはっきり分かったときだけ外す。迷ったら数える
- **定義の 1 段落目（映画らしさの説明）の扱い**: AI は、残すと「映画らしく見えないものは外す」引っ張りが残るとして、2 段落目だけ残す案（B）を推した。林は 2 段落とも残した全文を見て、そのまま 8B で回すと決めた（2026-12-15）→ 版 s4（[spec 追記 4](../../../lab/projects/agentic-streaming-videoqa/specs/2026-12-15-streamingbench-counting-vlm-choice-spec.md)）
- **s4 の結果 [データ]**: 151/170（s3 は 147、機械的 155）。外さなくてよい 85 問で外した問 14 → 9、外すべき 29 問で正しく外した問 20 → 19。残る失点の中心は sample_90・91 で作品でまとめる問（[記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-15-streamingbench-counting-vlm-choice-s4-x4-8b.md)）

### 選んだフレームを OneStreamer の直近 16 枚と置き換える（林、2026-12-17）

**林の方針**: これまでの実験で選んだフレームを、OneStreamer の答える段階の入力（直近 16 枚）と置き換える。

**AI の整理**: 形は v2 と同じで、置き換えるフレームを x4 の判定の no → yes の秒に替えるもの。v2 の答える段階（OneStreamer の worktree `2026_11_hayashi_onestreamer_window` の `exp/frame-select`、`repro/framesel/answer.py`）は、残した時刻の一覧を受けて直近 16 枚を置き換える作りなので、時刻の一覧の出どころを替えれば使える。12/11 MTG の「変えるのはプロンプトとフレーム選択だけ」の範囲に入る。

**決定（林、2026-12-17）**

- 目的: OneStreamer に組み込んだ最終の形の点数を出す（AI は「OneStreamer-4B が選んだフレームで数えられるか」を確かめる実験として置く案を出した）
- 判定: x4（`outputs/2026-12-14_17-10-09_x4_all/`、機械的に選んで 155/170）
- フレーム: no → yes の秒の 1 枚（差し込み 1 回につき 1 枚）。16 枚には揃えず、候補の数だけ入れる（多い問で 15 枚）
- 対象: 映画の差し込みの 170 問だけ。ほかの Counting 23 問は OneStreamer 本来のまま
- 候補が 0 枚の 56 問: 画像なしで OneStreamer に答えさせる（VLM で選ぶ形では機械的に 0 を選んだが、ここでは変える）
- 文章の記録（memory_text）も入れる（v2 と同じ）
- 比べる相手: 本来の OneStreamer だけ（記録＋直近 16 枚、Real-Time 86.28、映画の差し込み 170 問で 92/170）
- 答えるときのプロンプト: これから考える（未決）

**答えるときのプロンプト**（決めること: 1. system、2. `<RECENT_VISUAL_CONTEXT>` の最初の説明の文、3. 各フレームの前の時刻 `<12.000s>` を残すか、4. 画像なしの 56 問での書き方、5. 質問と選択肢の部分を変えるか）

- **1. system の決定（林、2026-12-17。AI の案のまま）**: v2 の `KEY_FRAME_QA_SYSTEM` の形（証拠が 2 つあると説明する OneStreamer の書き方）を土台にして、中身を替える
  - フレームの説明: 「映像が別の素材に切り替わった秒に 1 枚ずつ残した候補で、1 枚が 1 回の差し込みにあたる」
  - 数え方: s4 と同じく、既定は全部数え、映画ではないと確信したときだけ外す。映画の定義の 2 段落も s4（x4 の本文）と同じ文
  - 記録との関係: 回数はフレームで数え、記録は細部の確認にだけ使う（元の「食い違ったらフレームを優先」のままだと、記録の書き方に回数が引っ張られるおそれ）
  - AI の懸念: 素の 4B に同じくフレームを渡した s1 は、5 枚以上で必ず少なく選んだ。OneStreamer-4B も 4B が元なので、プロンプトでどこまで変わるかは回さないと分からない
  - 文面は 2〜5 を決めたあと、全体を組み上げて見せる
- **2. 説明の文の決定（林、2026-12-17。AI の案のまま）**: 1 文目（`The following frames are ordered from oldest to newest.`）を s4 の user にあった事実の説明に置き換え、画素の説明の文は OneStreamer のまま残す。system はどう数えるかと映画の定義、説明の文は目の前のフレームが何かという事実だけ、と分け、同じことを 2 か所に書かない

  ```text
  The following frames are candidates for movie clips inserted into this person's explanation, from the beginning of the video to the question time, ordered from oldest to newest. Each frame was taken at a moment when the video switched from the lecture to something else, so the number of frames is the largest possible number of insertions. They retain their decoded source pixels; only minimal border padding may be added to align them to the model patch grid.
  ```

  （訳: 以下のフレームは、この人の解説の途中に差し込まれた映画のクリップの候補で、動画の最初から質問の時刻までのものを古い順に並べている。どのフレームも、映像が講義から別のものに切り替わった瞬間に取ったもので、フレームの枚数は差し込みの回数としてありうる最大の数。これらのフレームはデコードした元の画素のままで、モデルのパッチの格子に合わせるため縁に少し余白を足すことがある）
- **3. 時刻の決定（林、2026-12-17。AI の案 A のまま）**: 各フレームの前の時刻 `<12.000s>` は OneStreamer のまま残す（ほかの案は、番号だけ（s4 と同じ）の B、何も付けない C）
  - AI の理由: 目的が OneStreamer に組み込んだ最終の形の点数なので、OneStreamer-4B が学習で慣れた形を崩さない。記録も時刻つきなので突き合わせられる。まとめる方への引っ張り（s1 のときに林が B を選んだ理由）には、system に入れる s4 の「1 枚ずつ見て、同じ映画でも数える」で対抗する
  - まとめる方へ引っ張られたら、B の版と比べる
- **4. 画像なしの 56 問の決定（林、2026-12-17）**: C。2 の説明の文のまま、フレームを 1 枚も続けずに渡す（`<RECENT_VISUAL_CONTEXT>` の枠も残す）
  - 林の理由: 説明の文に「フレームの枚数は差し込みの回数としてありうる最大の数」とあるので、モデルが「入力されたフレームがないから最大は 0 枚」と判断することを期待する
  - AI が出した案は A（説明の文を「候補は 0 枚、ありうる最大は 0」に替える）で、ほかに B（枠ごと外す）。AI は A を推したが、A は実質 0 を教える形で機械的に選ぶのとほとんど変わらない、とも書いた。C の方が「OneStreamer 自身に判断させる」という意図に合う
  - 実装の注意 [コード]（AI、2026-12-17）: `engine.py` の `generate_chat` は画像が空でも processor には `None` を渡すが、記録用の `inputs["image_grid_thw"]` は画像がないと項目がなく、そこで止まりそう。0 枚の問を通すには、ここを直す必要がある
- **5. 質問と選択肢の部分の決定（林、2026-12-17。AI の案 A のまま）**: `build_question_text` の形（`Question:` 〜 `Answer with ONLY the single uppercase letter of the correct option.` 〜 `Best option:(`）をそのまま使う。数え方の 1 文を質問の直前に足す案（B）は取らない
  - AI の理由: 数え方と一番近い選択肢を選ぶことは system に入れたので、ここにも書くと 2 か所に書くことになる。採点と本来の OneStreamer との条件にも関わる
  - AI の懸念: system の指示は長い記録とフレームの後ろの質問から遠い。効いていないようなら B を試す
- **画像の大きさ（林、2026-12-17）**: 答える段階は元の画素のまま（170 問のうち 119 問は 1920×1080。会話で「1280×720」と言ったのは AI の誤り）。林が「フレーム選択も元の画素でやった方がいいのでは」と問い、AI は今回は判定を変えない案を出した（本来の OneStreamer も毎秒の記録は 1 枚 100,352 画素が上限、間違いは大きさのせいに見えない、判定を変えると置き換えの効果と分けられない、トークンが約 20 倍）。林「後でやるか」
- **いずれ目指す形（林、2026-12-17）**: 一本でできること。OneStreamer に足した機能はモジュールにし、モードを変えるだけで今の実験とすぐ切り替えられる。フレーム選択も同じ一本の経路でできる。1 回の実行でフレーム選択と推論を両方回すか、どちらか片方を回すかを変えられる。今回の実験ではやらず、いずれそうする
- **spec へ（2026-12-17）**: 上の決定と、林が承認した組み上げたプロンプトを [spec（draft）](../../../lab/projects/agentic-streaming-videoqa/specs/2026-12-17-onestreamer-x4-frames-counting-spec.md) にまとめた
- **最初の版 p1 の結果（2026-12-17）**: 92/170 で本来と同じ。候補 5 枚以上は 18 → 36 問に増え、候補 0 枚の 15 問は 0 を避けて 0 の次に小さい選択肢を選び、候補 1〜4 枚の 26/43 問は候補の数を超えた（[記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-17-onestreamer-x4-frames-counting.md)）
- **何を直すか（林の問い、2026-12-17）**: AI は「フレームを数えて一番近い選択肢を選ぶ」指示が守られていないのを先に直す、として、5 番で決めておいた B（質問の直前に数え方の 1 文）を推した。0 枚で外した問は記録が 1〜3 行しかない動画の最初の問が多く、記録より 0 と答えない癖に見えること、1〜4 枚で候補を超えた答えは記録の映画らしい行の数（粗い数え方）と 5/26 しか一致しないことから。記録を外してフレームだけで答えさせる案は、最終の形から記録を外すので B の後
- **決定（林、2026-12-17）**: B を「フレームがなければ 0」を書かない版（p2）で回す（spec 追記 1）
- **p2 の結果 [データ]**: 107/170（p1・本来 92）。候補 0 枚は 56/56 に戻った（0 を書かなくても 0 を選べた）。候補 1〜4 枚で候補の数を超える癖（27/43、+2 が多い）と、5 枚以上で少なく答える癖（28/71）は残った（[記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-17-onestreamer-x4-frames-counting-p2.md)）
- **候補 1〜4 枚で多く答える原因（林の依頼、2026-12-17）**: 出力を読み直すと、フレームが入ると一番大きい選択肢を選ぶ問が増え、候補 1〜3 枚では枚数によらず答えの中央値が 3。確かめとして候補の枚数を数字で答えさせると（spec 追記 2、林が承認）、1〜4 枚は 33/43 問で枚数が合い、そのうち 18 問は p2 で候補の数と違う選択肢を選んでいた。5 枚以上は 34/71 問で、7 枚あたりから少なく数える（[記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-17-onestreamer-x4-frames-count-check.md)）
  - AI の読み: 1〜4 枚は主に数えた数を選択肢に結び付けるところ、5 枚以上は数えること自体が原因。次に何を直すかは未決

### x4 の置き換えで正答率が低い原因を絞る（林、2026-12-17）

**林**: この、正答率が低い結果になる原因を絞って、原因について分析していきたい。

**失点の内訳 [データ]**（AI、GPU なし。p2・確かめ（count）・機械的の出力を問ごとに突き合わせた）: 候補 1 枚以上の 114 問のうち p2 が外した 63 問

| 原因の分類 | 1〜4 枚 | 5 枚以上 | 計 |
|---|---|---|---|
| A. 数えられたのに違う選択肢（確かめでは枚数が合った） | 17 | 9 | 26 |
| B. 数え違い（確かめで枚数が合わない） | 10 | 15 | 25 |
| C. 判定でも外す（機械的に選んでも不正解） | 2 | 10 | 12 |

- 機械的との差 48 問 = A と B の 51 問 − p2 だけが正解した 3 問。C は判定の段階の問題で、OneStreamer の答え方の問題ではない
- A の 26 問: 19 問は一番大きい選択肢を選んだ。答え − 候補は +1〜+5 が 23 問。選んだ記号（C 12・D 7・B 5・A 2）は一番大きい選択肢の記号の分布（C 13・D 7・B 6）とほぼ同じで、記号の位置ではなく数の大きさに寄っている。13 問は本来の OneStreamer と同じ答え
- 注意: B の「数え違い」は確かめの実行での数え方で、p2 の中で同じように数えているとは限らない

**原因の仮説（AI、候補。未決）**

- A. 数えた数を選択肢に結び付けるところ
  - A1. 大きい数の選択肢へ寄る癖（OneStreamer の学習データの傾向かもしれない）
  - A2. 記録の文章が大きい方へ引っ張る
  - A3. s4 の「迷ったら数える」「同じ映画でも数える」が多めに答える方へ働く
  - A4. 記号だけを答えさせるので、数を経由せずに選んでいる
- B. 数えること
  - B1. 枚数が多いと数えきれない（7 枚以上で少なく数える）
  - B2. 1 枚のときに 2 枚以上と言う（記録や時刻の表示に引っ張られる？）
  - B3. 1920×1080 は 1 枚 約 2,000 トークンで、入力が長く数えにくい
- 確かめ方の候補: A4 は数を先に書かせてから記号、A2 は記録を外す、A1 は選択肢の並び・中身を入れ替える
- **決定（林、2026-12-17）**: 選ぶところ（A）から分析する
- **A の仮説の絞り込み [AI の読み]**: 確かめ（count）と p2 の違いは `</RECENT_VISUAL_CONTEXT>` より後ろだけ（system・記録・フレームは同じ）。A の 26 問は確かめでは枚数が合っているので、記録（A2）と s4 の数え方の文（A3）は少なくとも数えるところは狂わせていない。ずれは選択肢から記号を選ぶ段階で生まれている。本命は A1（大きい数へ寄る）と A4（数を経由せずに記号を選ぶ）。A2・A3 は「選択肢があるときだけ効く」形でなら残る
- **AI の案（未決）**: 最初に A4 を確かめる。p2 の質問の部分の最後を「数えた数を先に書き、次に一番近い選択肢の記号」に替え、候補 1 枚以上の 114 問で回す。読み方: 数も記号も合う → A4（答え方で直る）／数は合うが記号が大きい方へずれる → A1／数がずれる → 選択肢を見て数え方が引っ張られる（A2・A3 がここで効く可能性）
- **決定（林、2026-12-17）**: 「一旦分析としてやってみて」→ spec 追記 3（版 a4）で回した
- **a4 の結果 [データ]**（[記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-17-onestreamer-x4-frames-a4-check.md)）: 記号は書いた数に一番近い選択肢と 113/114 問で一致。記号の正答は 114 問で p2 の 51 → 63（1〜4 枚 14 → 25）。選ぶところで外した 26 問のうち 12 問は候補どおりの数を書いて正解、14 問は書いた数そのものがずれた（11 問は多い方、10 問は p2 の答えと同じ数）
- **AI の読み**: A1（結び付けのずれ）は数を書かせた形では起きない。A4 は 26 問のうち 12 問を説明する。残る 14 問は「選択肢つきの問いでは数える段階で多めに見積もる」。count と a4 の違い（聞いている数がフレームの枚数か差し込みの回数か、選択肢があるか、p2 の足した 1 文があるか）はまだ分けていない。多めに見積もる原因の候補は、記録の文章・選択肢の数（アンカー）・system の数え方の文。次にどれを分けるかは未決
- **林（2026-12-17）**: 普通にフレームの数よりも多い答えを選ぶのが問題な気がする
- **上限を超える答え [データ]**（AI、GPU なし。p2・count・a4 の出力を読み直した。候補 1 枚以上の 114 問）
  - p2 が外した 63 問のうち 41 問は答えが候補の枚数を超えた（1〜4 枚 27、5 枚以上 14）。41 問とも機械的は正解
  - p2 の答えを候補の枚数で頭打ちにすると（超えた問は候補の数に一番近い選択肢）51 → 92 問（機械的 99）
  - 残る失点は、候補より少ない 15 問（主に 5 枚以上）と、候補どおりなのに不正解の 7 問（判定のずれ）
  - 候補を超えた問の数: p2 は 1〜4 枚 27/43・5 枚以上 14/71、a4 の書いた数は 16/43・17/71、count の枚数は 10/43・12/71。フレームの枚数そのものを聞いても上限を超える（候補 1 枚の 7 問のうち 4 問は 2 枚以上）
- **AI の読み**: 「選ぶところ」「数えるところ」に分けるより、「答えが候補の枚数（ありうる最大の数）を超える」を中心の問題に置く方が失点をまとめて説明できる。説明の文に上限を書いても、モデルは入れたフレームの数を上限として扱えていない
- **上限を超える原因の候補（AI、未決）**: 記録の文章に書かれた場面まで数える／1 枚のフレームの中に 2 つ以上の場面を見る／選択肢や s4 の「同じ映画でも数える」「迷ったら数える」で多い方へ引っ張られる。この方向で分析するかは未決
- **決定（林、2026-12-17）**: その方向で上限を超える原因を分析する。林の考え: プロンプトでどうにか抑えられると思っている
- **候補 1 枚なのに多く答えた問 [データ]**: 1 回の差し込みの中で次々に映る別々の作品が、記録では 1 行ずつ書かれている。sample_83 の 58 秒（正解 1）は記録に作品の行が 8 行で count は 7、sample_95 の 89 秒は 6 行で count 7、sample_99 の 56 秒は 9 行で p2 4
- **記録の作品の行と上限を超える答え [データ]**（AI、GPU なし。作品の行 = clip・film・movie・scene from・footage を含む行（「Film Teacher」の行は除く）をざっくり数えたもの。114 問のうち 78 問で作品の行 > 候補）
  - 作品の行 > 候補 の問で答えが候補を超えた: p2 33/78、a4 27/78、count 18/78。作品の行 ≤ 候補 の問では p2 8/36、a4 6/36、count 4/36。どの実行でもおよそ 2 倍
  - 答え = 作品の行の数はほとんどない（p2 で超えた 41 問のうち 2 問）。27 問は候補 < 答え ≤ 作品の行
  - 注意: 作品の行が多い問は動画の後ろの方で候補も多いなど、ほかの違いもある。関連であって原因とまでは言えない
- **AI の読み**: 記録の数を写すのではなく、記録に引っ張られて上にずれている。作品の行が多くない 36 問でも p2 は 8 問超えるので、記録のほかの原因（選択肢、s4 の「迷ったら数える」など）もある
- **AI の案（未決）**: プロンプトの文を考える前に、記録を外して p2 を回す確かめ（候補 1 枚以上の 114 問、原因を確かめるためだけ）を挟む。大きく減れば記録が中心で、「記録には 1 回の差し込みの中の作品や場面が 1 行ずつ書かれているので、記録の行は数えない」と書く。減らなければ選択肢や数え方の文を直す。今の system にも「フレームから数える」、説明の文にも「枚数が最大」があるのに超えているので、狙いを外した文では効かないおそれ
- **決定（林、2026-12-17）**: 記録を外した確かめを回す（spec 追記 4、版 p2-nomem）
- **p2-nomem の結果 [データ]**（[記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-17-onestreamer-x4-frames-nomem-check.md)）: 候補 1 枚以上の 114 問で、候補を超えた問は p2 の 41 → 10、記号の正答は 51 → 86（1〜4 枚 14 → 39、5 枚以上 37 → 47）。1〜4 枚は 43 問中 42 問が候補の数ちょうど。作品の行 > 候補 の 78 問で超えた問は 33 → 4。残る失点は主に 5 枚以上で少なく数える方（27/71）
- **AI の読み**: 上限を超える原因の中心は記録。system の「記録からではなくフレームから数える」と説明の文の「枚数が最大」は、記録があると守られない。次は、林の考えどおりプロンプトで記録の引っ張りを抑えられるか（最終の形は記録を入れる、と決めている）。何を書くかは未決

### 記録を入れた条件で正答率を上げる方法（林、2026-12-17）

**林**: 記録を入れた条件で正答率が上がる方法を考えてみよう。

**前提**: 最終の形は記録を入れる（林）。変えるのはプロンプトとフレーム選択だけ（12/11 MTG）。原因は、記録の行に引っ張られて上限を超える（主に候補 1〜4 枚）ことと、5 枚以上で少なく数える（記録と関係なく残る）こと。

**案（AI、発散。どれも未決）**

- P1. 記録が何かを説明し、上限を質問の近くで言い直す: 質問の直前（p2 の足した 1 文のところ）に「記録は 1 回の差し込みの中の作品や場面を 1 行ずつ書いているので、記録の行の数は差し込みの回数ではない」「答えは候補のフレームの枚数を超えない」を書く。今は上限は説明の文、「記録から数えない」は system にしかなく、質問から遠い
- P2. 数を先に書かせる形（a4）と P1 を組み合わせる。出力の形が変わるので、最終の形の答え方を別に決める必要がある
- M1. 記録の行を候補のフレームごとにまとめて並べる（フレームの時刻から次のフレームまでの行をそのフレームの下に置く）。記録は全部入れたまま並べ方だけ変える
- M2. 記録を質問の後ろなど別の位置に置く（効くか読みにくく、OneStreamer の形から離れる）
- N1. 5 枚以上の方: 各フレームに「Frame 3 of 9」のような番号を付ける（時刻は残す）。答えをほとんど教えることになり、機械的に近づく
- 参考 O1: 答えを候補の枚数で頭打ちにするコードの規則。p2 に当てはめると 114 問で 51 → 92（計算だけ）。モデルに選ばせる意味が薄れるので、上限の目安として挙げる

**評価軸**: 原因（記録の引っ張り）に直接当たるか／記録を入れる・プロンプトだけを変える決まりの中か／評価セットの中身に寄せすぎないか／1 回で効いたかを判断できるか

**AI の案（未決）**: P1 から試す。原因に直接当たり、足すのは文だけ。数える問い一般で言える書き方にできる。効かなければ記録の見せ方の問題と分かり、次に M1。N1 は答えを教えることに近いので扱いを話し合う

**林の決定（2026-12-18）**: 全部の案を試してから分析する。全部の案は spec 追記 5 にまとめた

**結果（2026-12-18、[記録](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-18-onestreamer-x4-frames-memory-variants.md)）**: 170 問の正答は、p2 の 107 に対して次のとおり。

| 版 | 案 | 170 問 | 候補を超えた問（p2 は 41） |
|---|---|---|---|
| mem-note | P1 | 105 | 45 |
| mem-note-a4 | P2 | 108 | 34 |
| interleave | M1 | 98 | 48 |
| mem-last | M2 | 92 | 47 |
| frame-index | N1 | 146 | 8 |

- 文での説明（P1）も、記録の並べ方（M1・M2）も、記録の引っ張りには効かなかった
- N1 だけが効いた。その答えは機械的な答えと 105/114 問で一致したので、番号の n を読んで答えている

**次に話し合うこと（未決）**: frame-index（N1）を最終の形の点数として扱ってよいか。

- 候補の枚数はシステム自身の判定の出力なので、評価セットの答えを漏らしてはいない
- ただし、答える段階の VLM がしていることは機械的な答えとほぼ同じになる

**林の決定（2026-12-18）**: frame-index は最終の形にせず、参考の値（146）として残す。

- 林: 「入力するフレームの扱いが違うなら必然的にプロンプトも変えないといけない」ので、プロンプトの本文を変えることには正当性がある
- 林: 発表で「フレームのインデックスを追加しました」と答えるのは正当性がない
- 線引き: 変えてよいのは入力の説明まで。入力に答えの手がかり（選んだ枚数）を足すのは対象外。spec 追記 5 の「frame-index の扱い」に記録した

## 未解決

- 判定は 4B で十分か（判定を 8B で回して確かめる。回答のプロンプトの改善の後）
- 「映画」の定義（TV 番組・ミュージックビデオ・連続写真・展示作品・撮影の舞台裏をどう扱うか）と、プロンプトの問いをどう書くか
- チートありで最強を目指す根拠（先輩に確認中。林の推測は上の「オラクルな結果を知る」だが未定）
- チートありの分析から得た知見をクリーンな設計に持ち込むと、評価セットの中身が間接的に設計に入る（12/11 で教授が避けるべきとしたこと）。どこまでなら許されるか・どう書くか
- 12/11 のプロンプト案（質問文から数えるものを特定させる）は、選ぶときに質問を使う。クリーンな条件（質問は最初は知らない）とどう合わせるか
- v2 が多く答えた理由の確かめ方

## 次アクション候補（TODO には未追加）

- [ ] v2 が多く答えた理由を確かめる
- [ ] 残りの 23 本に差し込みの注釈を付ける（手が空いたとき）
- [ ] チートありの手法を相談して決める

## 関連

- [spec: OneStreamer の直近 16 枚を x4 の no → yes のフレームに置き換える（draft、2026-12-17）](../../../lab/projects/agentic-streaming-videoqa/specs/2026-12-17-onestreamer-x4-frames-counting-spec.md)
- [spec: 答える段階で、VLM に選択肢を選ばせる（implemented、2026-12-15）](../../../lab/projects/agentic-streaming-videoqa/specs/2026-12-15-streamingbench-counting-vlm-choice-spec.md)
- [実験の記録: VLM で選ぶ形 s1 を x4 の 170 問で（104/170）](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-15-streamingbench-counting-vlm-choice-s1-x4.md)
- [実験の記録: VLM で選ぶ形 s1 を 8B で（126/170）](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-15-streamingbench-counting-vlm-choice-s1-x4-8b.md)
- [実験の記録: 同じ作品をまとめないよう 1 文足した s2 を 8B で（133/170）](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-15-streamingbench-counting-vlm-choice-s2-x4-8b.md)
- [実験の記録: 厳選の文を「1 枚ずつ見て、同じ映画でも数える」に置き換えた s3 を 8B で（147/170）](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-15-streamingbench-counting-vlm-choice-s3-x4-8b.md)
- [実験の記録: 既定は全部数え、映画ではないと確信できるときだけ外す s4 を 8B で（151/170）](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-15-streamingbench-counting-vlm-choice-s4-x4-8b.md)
- [実験の記録: 案 4 を 10 本で確かめた（43/50）](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-13-streamingbench-counting-caption-prompt-c4-annot10.md)
- [実験の記録: M1〜M4 を 10 本で比べた（m4 46/50）](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-13-streamingbench-counting-movie-prompts-m1-m4-annot10.md)
- [実験の記録: 短さ・最後の問い・動画の説明を分けた 6 版](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-13-streamingbench-counting-prompt-factors-x1-x6-annot10.md)
- [実験の記録: m4 で 170 問（149/170）](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-13-streamingbench-counting-movie-m4-170q.md)
- [実験の記録: 動画の説明のない 4 版で 170 問（x4 155/170）、33 本の注釈](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-14-streamingbench-counting-no-intro-prompts-170q.md)
- [実験の記録: 10 本で確かめた（45/50）](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-13-streamingbench-counting-movie-yesno-annot10.md)
- [spec: チートありの Counting、1 秒 1 枚の yes / no（draft、2026-12-13）](../../../lab/projects/agentic-streaming-videoqa/specs/2026-12-13-streamingbench-counting-movie-yesno-spec.md)
- [2026-12-11 MTG 議事録](../../../lab/projects/agentic-streaming-videoqa/meetings/2026-12-11-mtg.md)
- [Counting のフレームのキューの壁打ち（12/02〜05）](2026-12-02-counting-frame-queue-plan.md)
- [OneStreamer v2 の結果のまとめ](../../../lab/projects/agentic-streaming-videoqa/experiments/2026-12-11-onestreamer-v2-results-summary.md)
