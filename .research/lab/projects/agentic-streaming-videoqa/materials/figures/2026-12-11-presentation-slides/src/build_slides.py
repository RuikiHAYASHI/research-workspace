"""12/19 発表スライドの 8・9・10・12・13 枚目を埋め、13 枚目のあとに 1 枚足す。

元の発表スライドは変えず、別のファイルに書き出す。図・グラフは PowerPoint の図形・グラフ（ネイティブ）で作るので、
PowerPoint でそのまま文字や色を直せる。

使い方:
  python build_slides.py <元の発表スライド.pptx> <frames_dir> <answer_points.json> <out.pptx>

frames_dir は sample_75 から取り出したフレーム（step/<秒>.jpg、幅 480 px）。answer_points.json は
fsel-p1-all の v2 の回答から、問ごとの入力トークン数・GPU メモリの最大・状態を抜き出したもの。
数値の出典は experiments/2026-12-08-onestreamer-v2-frame-select.md（55 本・193 問、fsel-p1-all）。
"""
import copy
import json
import sys

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION, XL_MARKER_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Cm, Pt

SRC, FRAMES, POINTS, OUT = sys.argv[1:5]

# スライドの色（10・11 枚目の図にそろえる）
PINK = "A02A93"       # 提案で足した部分
PINK_BG = "FBEEF9"
GREEN = "116D63"      # OneStreamer（既存）
GREEN_BG = "E1F3EC"
GRAY = "AAB9C4"       # 記録なし
GRAY_BG = "F1F3F5"
DARK = "252525"
SUB = "4B5563"
RED = "C0392B"
YELLOW = "F2C14E"

prs = Presentation(SRC)
SLIDES = list(prs.slides)


def rgb(c):
    return RGBColor.from_string(c)


def drop_style(shape):
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


def box(slide, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.RECTANGLE, radius=None, dash=False, name=None):
    s = slide.shapes.add_shape(shape, Cm(x), Cm(y), Cm(w), Cm(h))
    drop_style(s)
    if fill:
        s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line); s.line.width = Pt(lw)
        if dash:
            from pptx.enum.dml import MSO_LINE_DASH_STYLE
            s.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    else:
        s.line.fill.background()
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    if name:
        s.name = name
    return s


def text(slide, x, y, w, h, paras, size=16, color=DARK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, margin=0.0, name=None, line_spacing=None, space_after=None):
    """paras: 文字列、または [(文字, {size,color,bold}) ...] のリスト（段落ごと）。
    段落の頭に "• " と書くと箇条書き（文字としての黒丸ではなく PowerPoint の箇条書き）にする"""
    tb = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Cm(margin))
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if line_spacing:
            p.line_spacing = line_spacing
        if space_after is not None:
            p.space_after = Pt(space_after)
        runs = [(para, {})] if isinstance(para, str) else para
        bullet = indent = False
        if runs and isinstance(runs[0][0], str) and runs[0][0].startswith("• "):
            bullet = True
            runs = [(runs[0][0][2:], runs[0][1])] + list(runs[1:])
        elif runs and isinstance(runs[0][0], str) and runs[0][0].startswith("> "):
            indent = True
            runs = [(runs[0][0][2:], runs[0][1])] + list(runs[1:])
        for t, opt in runs:
            r = p.add_run()
            r.text = t
            f = r.font
            f.size = Pt(opt.get("size", size))
            f.bold = opt.get("bold", bold)
            f.color.rgb = rgb(opt.get("color", color))
        if bullet:
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", str(int(Cm(0.55))))
            pPr.set("indent", str(int(-Cm(0.55))))
            bu = etree.SubElement(pPr, qn("a:buFont")); bu.set("typeface", "Arial")
            bc = etree.SubElement(pPr, qn("a:buChar")); bc.set("char", "•")
        elif indent:
            p._p.get_or_add_pPr().set("marL", str(int(Cm(0.55))))
    if name:
        tb.name = name
    return tb


def arrow(slide, x1, y1, x2, y2, color=SUB, w=1.5, dash=False, head=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Cm(x1), Cm(y1), Cm(x2), Cm(y2))
    drop_style(c)
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(w)
    if dash:
        from pptx.enum.dml import MSO_LINE_DASH_STYLE
        c.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if head:
        ln = c.line._get_or_add_ln()
        te = etree.SubElement(ln, qn("a:tailEnd")); te.set("type", "triangle"); te.set("w", "med"); te.set("len", "med")
    return c


def pic(slide, path, x, y, w, h, border=None, bw=2.0):
    p = slide.shapes.add_picture(path, Cm(x), Cm(y), Cm(w), Cm(h))
    if border:
        p.line.color.rgb = rgb(border); p.line.width = Pt(bw)
    return p


def remove(shape):
    shape._element.getparent().remove(shape._element)


def body_placeholder(slide):
    for sh in slide.placeholders:
        if sh.placeholder_format.idx != 0:
            return sh
    return None


def set_notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


def group(slide, shapes, name):
    """作った図形を 1 つのグループにまとめる（PowerPoint で一緒に動かせるように）"""
    grp = slide.shapes.add_group_shape()
    for s in shapes:
        grp._element.append(s._element)
    grp.name = name
    # グループの位置・大きさを中身に合わせる
    xs = [s.left for s in grp.shapes]; ys = [s.top for s in grp.shapes]
    xe = [s.left + s.width for s in grp.shapes]; ye = [s.top + s.height for s in grp.shapes]
    off = grp._element.grpSpPr.get_or_add_xfrm()
    x0, y0, x1, y1 = min(xs), min(ys), max(xe), max(ye)
    xfrm = grp._element.grpSpPr.find(qn("a:xfrm"))
    for tag, a, b in (("a:off", x0, y0), ("a:ext", x1 - x0, y1 - y0), ("a:chOff", x0, y0), ("a:chExt", x1 - x0, y1 - y0)):
        el = xfrm.find(qn(tag))
        if el is None:
            el = etree.SubElement(xfrm, qn(tag))
        if tag in ("a:off", "a:chOff"):
            el.set("x", str(int(a))); el.set("y", str(int(b)))
        else:
            el.set("cx", str(int(a))); el.set("cy", str(int(b)))
    return grp


# ---------------------------------------------------------------- 8 枚目: 研究の概要
s8 = SLIDES[7]
remove(body_placeholder(s8))

text(s8, 0.92, 2.75, 32.0, 1.3,
     [[("目的　", {"bold": True, "color": PINK}),
       ("「これまでに何回？」を聞く Counting に答えるため，質問が来る前に過去の映像を残しておく", {})]],
     size=19, anchor=MSO_ANCHOR.MIDDLE, name="目的")

CARD_Y, CARD_H, CARD_W, GAP = 4.6, 13.6, 10.15, 0.78
cards = [
    ("課題", "数えるための過去の映像がない", DARK, GRAY_BG, [
        "• OneStreamer [Zeng+, arXiv2026] は観測内容を文章で記録し，回答時は文章と直近16秒の映像を見る",
        "• Countingは正答率が低く（54.92%，他は79〜96%），文章の記録を外すとさらに下がる（45.08%）",
        "• 直近16秒より前の場面は文章でしか残らない",
    ]),
    ("提案", "Counting用のフレーム選択", PINK, PINK_BG, [
        "• 記録時（質問前）：VLMが1秒ごとに場面の切り替わりを判定し，切り替わったフレームを時刻つきで残す",
        "• 回答時：Countingの質問なら，直近16枚の代わりに残したフレームすべてを回答のVLMへ渡す",
        "• 追加の学習なし（Qwen3-VL-4B，OneStreamer-4B をそのまま使う）",
    ]),
    ("結果", "StreamingBench Counting 193問", GREEN, GREEN_BG, None),
]
for i, (head, sub, hc, bg, items) in enumerate(cards):
    x = 0.92 + i * (CARD_W + GAP)
    shp = [box(s8, x, CARD_Y, CARD_W, CARD_H, fill=bg, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)]
    shp.append(text(s8, x + 0.6, CARD_Y + 0.5, CARD_W - 1.2, 1.2, head, size=24, bold=True, color=hc))
    shp.append(text(s8, x + 0.6, CARD_Y + 1.7, CARD_W - 1.2, 1.0, sub, size=16, bold=True, color=DARK))
    if items:
        shp.append(text(s8, x + 0.6, CARD_Y + 3.0, CARD_W - 1.2, CARD_H - 3.4, items, size=15, color=DARK,
                        space_after=8))
    else:
        # 結果は数字で見せる
        y = CARD_Y + 3.0
        for label, before, after, note in [
            ("映画の差し込みを数える問", "57.24", "59.87", "既存 → 提案，GPUメモリ不足を除く152問"),
            ("Counting全体（193問）", "54.92", "49.74", "既存 → 提案，メモリ不足の23問は不正解"),
        ]:
            shp.append(text(s8, x + 0.6, y, CARD_W - 1.2, 0.9, label, size=16, bold=True))
            shp.append(text(s8, x + 0.6, y + 0.85, CARD_W - 1.2, 1.5,
                            [[(f"{before} → ", {"size": 24, "color": SUB}),
                              (f"{after}%", {"size": 32, "bold": True, "color": PINK})]], size=24))
            shp.append(text(s8, x + 0.6, y + 2.35, CARD_W - 1.2, 0.8, note, size=12, color=SUB))
            y += 3.6
        shp.append(text(s8, x + 0.6, y - 0.1, CARD_W - 1.2, 2.6,
                        ["• 残しすぎてメモリ不足になる問がある",
                         "• 「今見えている数」の問で下がる"], size=14, color=DARK, space_after=4))
    group(s8, shp, f"概要 {head}")
    if i < 2:
        a = box(s8, x + CARD_W + 0.08, CARD_Y + CARD_H / 2 - 0.45, GAP - 0.16, 0.9, fill="C9CED6",
                shape=MSO_SHAPE.CHEVRON)
        a.name = f"概要 矢印 {i + 1}"

set_notes(s8, "本研究は StreamingBench の Counting に絞る。OneStreamer は文章の記録と直近16秒の映像で答えるが、"
              "Counting だけは記録を外すと大きく下がり、もともとの正答率も低い。そこで質問が来る前に、場面の切り替わりの"
              "フレームを残しておき、Counting の質問ではそれを見て答えさせる。映画の差し込みを数える問のうち、メモリ不足に"
              "ならなかった152問では既存より上がったが、Counting 全体ではメモリ不足と『今見えている数』の問のために下がった。\n\n"
              "出典: experiments/2026-12-08-onestreamer-v2-frame-select.md（fsel-p1-all、55本・193問）")


# ---------------------------------------------------------------- 9 枚目: 提案手法の全体像（図はそのまま、説明を足す）
s9 = SLIDES[8]
text(s9, 0.92, 2.65, 32.0, 2.3, [
    [("記録時（質問前）", {"bold": True, "color": PINK}),
     ("：文章の記録と並行して，VLMが1秒ごとに場面の切り替わりを判定し，切り替わったフレームだけを残す", {})],
    [("回答時（質問後）", {"bold": True, "color": GREEN}),
     ("：Countingの質問なら，直近16枚の代わりに残したフレームすべてを，文章の記録・質問とともにVLMへ", {})],
], size=15, space_after=4, name="全体像 説明")
text(s9, 25.6, 16.6, 7.6, 1.6, ["Counting以外の質問は", "直近16枚のまま（既存と同じ）"], size=13, color=SUB,
     name="全体像 補足")
set_notes(s9, "提案手法は2つの段階からなる。記録時（まだ質問を知らない）には、OneStreamer がこれまでどおり文章の記録を"
              "書くのと並行して、VLM（Qwen3-VL-4B）が1秒ごとに場面が切り替わったかを判定し、切り替わったフレームだけを"
              "時刻つきで残す（図の中段：ゴミ箱は捨てたフレーム）。回答時、回数を聞く Counting の質問なら、直近16枚の"
              "代わりに残したフレームをすべて、文章の記録と質問と一緒に OneStreamer の VLM に入れて答える。それ以外の質問は"
              "直近16枚のまま。図のゴミ箱の位置は説明用で、実際の選択の結果ではない。")


# ---------------------------------------------------------------- 10 枚目: Counting に対するフレーム選択
s10 = SLIDES[9]
for sh in list(s10.shapes):
    if sh.shape_type == 6 or (sh.is_placeholder and sh.placeholder_format.idx != 0) or \
            (sh.has_text_frame and sh.text_frame.text.startswith("/mnt/")):
        remove(sh)

# 左: 説明
text(s10, 0.92, 2.75, 11.2, 1.0, "記録時（質問はまだ来ていない）", size=20, bold=True, color=PINK, name="説明 見出し")
text(s10, 0.92, 3.95, 11.2, 7.2, [
    "• 1秒ごとに，新しく届いた1秒（4枚）を入力",
    "• 直近32秒の映像と自分の判定も履歴に入れる",
    [("• 切り替わったかを ", {}), ("CHANGE", {"bold": True, "color": PINK}),
     (" / ", {}), ("NONE", {"bold": True, "color": SUB}), (" で答える", {})],
    "• 同じショットの中の動きや字幕の変化は数えない",
    "• CHANGE なら，その1秒の最後の1枚を時刻つきで残す",
], size=15, space_after=6, name="説明 本文")

# 右上: 判定の 1 回分（sample_75 の 21 秒目、講師 → 映画に切り替わる）
TW, TH, TG = 2.1, 1.18, 0.14
hx0, hy = 12.75, 3.65
hist = [("018.75", "18s"), ("019.75", "19s"), ("020.75", "20s")]
newest = [("021.00", "21.00"), ("021.25", "21.25"), ("021.50", "21.50"), ("021.75", "21.75")]
g = []
hist_w = 0.9 + len(hist) * (TW + TG) + 0.2
g.append(box(s10, hx0, hy - 0.95, hist_w, TH + 2.35, fill=GRAY_BG, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08))
g.append(text(s10, hx0 + 0.2, hy - 0.85, hist_w - 0.4, 0.7, "履歴：直近32秒の映像と判定", size=13, bold=True, color=SUB))
g.append(text(s10, hx0 + 0.15, hy + 0.2, 0.7, 0.8, "…", size=16, color=SUB, align=PP_ALIGN.CENTER))
for k, (f, lab) in enumerate(hist):
    x = hx0 + 0.9 + k * (TW + TG)
    g.append(pic(s10, f"{FRAMES}/step/{f}.jpg", x, hy, TW, TH))
    g.append(text(s10, x, hy + TH + 0.05, TW, 0.6,
                  [[(f"{lab}  ", {"color": SUB}), ("NONE", {"bold": True, "color": SUB})]], size=11, align=PP_ALIGN.CENTER))
nx0 = hx0 + hist_w + 0.35
new_w = 0.3 + len(newest) * (TW + TG) + 0.16
g.append(box(s10, nx0, hy - 0.95, new_w, TH + 2.35, fill=PINK_BG, line=PINK, lw=2.0,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08))
g.append(text(s10, nx0 + 0.2, hy - 0.85, new_w - 0.4, 0.7, "新しく届いた1秒（4枚）", size=13, bold=True, color=PINK))
for k, (f, lab) in enumerate(newest):
    x = nx0 + 0.3 + k * (TW + TG)
    g.append(pic(s10, f"{FRAMES}/step/{f}.jpg", x, hy, TW, TH))
    g.append(text(s10, x, hy + TH + 0.05, TW, 0.6, f"{lab}s", size=11, color=SUB, align=PP_ALIGN.CENTER))
group(s10, g, "判定の入力")

# VLM → CHANGE → 残す
vy = 7.55
mid_in = (hx0 + nx0 + new_w) / 2
vx, vw, vh = mid_in - 3.6, 7.2, 1.75
arrow(s10, hx0 + hist_w / 2, hy + TH + 1.4, vx + 1.6, vy)
arrow(s10, nx0 + new_w / 2, hy + TH + 1.4, vx + vw - 1.6, vy)
v = box(s10, vx, vy, vw, vh, fill="FFFFFF", line=GREEN, lw=2.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
text(s10, vx, vy, vw, vh, [[("VLM", {"bold": True, "size": 18, "color": GREEN}),
                            ("（Qwen3-VL-4B）", {"size": 13, "color": SUB})],
                           [("ショットが切り替わった？", {"size": 13, "color": DARK})]],
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
cx = vx + vw + 0.9
arrow(s10, vx + vw, vy + vh / 2, cx, vy + vh / 2)
ch = box(s10, cx, vy + 0.25, 2.9, 1.05, fill=PINK, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
text(s10, cx, vy + 0.25, 2.9, 1.05, "CHANGE", size=16, bold=True, color="FFFFFF", align=PP_ALIGN.CENTER,
     anchor=MSO_ANCHOR.MIDDLE)
kx = cx + 2.9 + 0.9
arrow(s10, cx + 2.9, vy + vh / 2, kx, vy + vh / 2)
pic(s10, f"{FRAMES}/step/021.75.jpg", kx, vy - 0.15, 2.65, 1.49, border=PINK, bw=2.5)
text(s10, kx - 0.4, vy + 1.42, 3.5, 0.7, "21.75秒を残す", size=12, bold=True, color=PINK, align=PP_ALIGN.CENTER)
text(s10, vx - 1.5, vy + vh + 0.15, vw + 3.0, 0.7, "同じショットなら NONE（何も残さない）", size=12, color=SUB,
     align=PP_ALIGN.CENTER)

# 下: 実例の時間軸（sample_75、271 秒の質問まで）
TY = 11.35
box(s10, 0.92, TY, 32.0, 7.35, fill="FFFFFF", line="D5DAE0", lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
    radius=0.04, name="実例の枠")
text(s10, 1.45, TY + 0.3, 20, 0.9,
     [[("実例：", {"bold": True}), ("sample_75（講師の解説の途中に映画の場面が差し込まれる）", {})]],
     size=15, name="実例 見出し")
AX0, AX1, T_END = 2.0, 29.2, 271.0
X = lambda t: AX0 + (AX1 - AX0) * t / T_END
ay = TY + 3.9
tl = []
ins = [(21, 27), (50, 55), (169, 199), (209, 214), (230, 243)]
for k, (a, b) in enumerate(ins):
    tl.append(box(s10, X(a), ay - 0.55, X(b) - X(a), 1.1, fill=YELLOW))
    tl.append(text(s10, X(a) - 0.5, ay - 0.5, X(b) - X(a) + 1.0, 1.0, str(k + 1), size=13, bold=True,
                   align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE))
line = arrow(s10, AX0, ay + 0.55, AX1 + 0.4, ay + 0.55, color=SUB, w=1.25)
tl.append(line)
for t in (0, 60, 120, 180, 240):
    tl.append(text(s10, X(t) - 1.0, ay + 0.65, 2.0, 0.6, f"{t}秒", size=11, color=SUB, align=PP_ALIGN.CENTER))
kept = [0.75, 21.75, 23.75, 26.75, 28.75, 50.75, 52.75, 53.75, 56.75, 169.75, 173.75, 178.75, 183.75, 186.75,
        189.75, 190.75, 193.75, 196.75, 198.75, 200.75, 209.75, 211.75, 214.75, 230.75, 232.75, 234.75, 236.75,
        239.75, 241.75, 244.75]
for t in kept:
    tl.append(box(s10, X(t) - 0.045, ay - 1.55, 0.09, 0.85, fill=PINK))
group(s10, tl, "実例の時間軸")
# 質問
qx = X(271)
arrow(s10, qx, TY + 1.7, qx, ay + 0.55, color=RED, w=1.75, dash=True, head=False)
text(s10, qx + 0.2, ay - 1.7, 3.4, 1.3, ["質問", "（271秒）"], size=12, bold=True, color=RED)
# 凡例
lg = [box(s10, 21.3, TY + 0.48, 0.09, 0.55, fill=PINK),
      text(s10, 21.6, TY + 0.35, 5.0, 0.8, "残したフレーム（30枚）", size=12, color=DARK, anchor=MSO_ANCHOR.MIDDLE),
      box(s10, 26.7, TY + 0.48, 0.55, 0.55, fill=YELLOW),
      text(s10, 27.4, TY + 0.35, 5.3, 0.8, "映画の差し込み（人手）", size=12, color=DARK, anchor=MSO_ANCHOR.MIDDLE)]
group(s10, lg, "実例 凡例")
text(s10, 1.45, TY + 5.25, 31.0, 1.9, [
    [("• 271秒のうち30枚（11%）を残し，5回の差し込みの始まりはすべて残っている", {})],
    [("• 人手で区間を付けた10本：差し込み70回の始まりと終わりをすべて残した（±1.5秒）", {})],
], size=14, space_after=2, name="実例 まとめ")

set_notes(s10, "記録の段階（まだ質問を知らない）で、OneStreamer の文章の記録と並行して、Qwen3-VL-4B が1秒ごとに"
               "『新しく届いた1秒の中でショットが切り替わったか』を CHANGE / NONE で答える。入力は新しい1秒の4枚と、"
               "直近32秒ぶんの映像と自分の判定（OneStreamer の記録と同じ形）。CHANGE ならその1秒の最後の1枚を時刻つきで残す。\n"
               "例は sample_75 の21秒目で、20秒台は講師、21秒目から映画（Scary Movie）に切り替わるので CHANGE と答え、21.75秒の"
               "フレームを残した。271秒の質問までに30枚を残した。人手で差し込みの区間を付けた10本では、70回の差し込みの"
               "始まり・終わりをすべて±1.5秒以内で残した。ただし sample_73 では講師の同じショットでも CHANGE を出し続けた。\n\n"
               "出典: fsel-p1-all の select/sample_75_real.json、林の注釈 streamingbench_movie_insertions/sample_75_real.json、"
               "experiments/2026-12-08-onestreamer-v2-frame-select.md")


# ---------------------------------------------------------------- 12 枚目: 実験設定
s12 = SLIDES[11]
remove(body_placeholder(s12))
LX, LW = 0.92, 15.2
y = 2.75
text(s12, LX, y, LW, 0.9, "データ", size=20, bold=True, color=GREEN)
text(s12, LX, y + 1.0, LW, 4.6, [
    "• StreamingBench Real-Time [Lin+, IEEE2026] の Counting 193問（動画55本）",
    "• これまでの回数を聞く問 172問（うち映画の差し込みの回数 170問・33本）",
    "• 今見えている数を聞く問 21問",
], size=15, space_after=4)
y = 8.6
text(s12, LX, y, LW, 0.9, "モデル（追加の学習なし）", size=20, bold=True, color=GREEN)
text(s12, LX, y + 1.0, LW, 8.0, [
    [("• フレーム選択：", {"bold": True, "color": PINK}), ("Qwen3-VL-4B-Instruct", {})],
    "> 1秒ごと（4fps），履歴は直近32秒",
    "> 出力は CHANGE / NONE の1語",
    [("• 回答：", {"bold": True, "color": GREEN}), ("OneStreamer-4B", {})],
    "> 文章の記録は既存（窓32秒）をそのまま使う",
    "> フレームは元の解像度，枚数の上限なし",
], size=15, space_after=4)

# 右: 比べる方法の表
RX, RW = 17.0, 15.9
text(s12, RX, 2.75, RW, 0.9, "比べる方法（Countingの問だけ入力を変える）", size=20, bold=True, color=GREEN)
rows = [("方法", "文章の記録", "回答時の映像"),
        ("記録なし", "なし", "直近16枚（1fps）"),
        ("OneStreamer（既存）", "窓32秒", "直近16枚（1fps）"),
        ("提案", "窓32秒", "残したフレームすべて\n（0秒〜質問の時刻）")]
tbl = s12.shapes.add_table(len(rows), 3, Cm(RX), Cm(3.9), Cm(RW), Cm(6.6)).table
for j, wcm in enumerate((6.3, 3.4, 6.2)):
    tbl.columns[j].width = Cm(wcm)
for i, r in enumerate(rows):
    tbl.rows[i].height = Cm(1.35 if i == 0 else (2.0 if i == 3 else 1.6))
    for j, val in enumerate(r):
        c = tbl.cell(i, j)
        c.text = ""
        tf = c.text_frame
        lines = val.split("\n")
        for li, ln in enumerate(lines):
            p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
            run = p.add_run(); run.text = ln
            run.font.size = Pt(15 if li == 0 else 13)
            run.font.bold = (i == 0) or (j == 0)
            run.font.color.rgb = rgb("FFFFFF" if i == 0 else (PINK if i == 3 and j != 1 else DARK))
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.margin_left = Cm(0.3)
        c.fill.solid()
        c.fill.fore_color.rgb = rgb(GREEN if i == 0 else (PINK_BG if i == 3 else ("FFFFFF" if i % 2 else GRAY_BG)))
tbl_shape = s12.shapes[-1]
tbl_shape.name = "比べる方法"
# 表のテーマのスタイル（濃い帯）を使わない
tblPr = tbl._tbl.tblPr
tblPr.set("firstRow", "1"); tblPr.set("bandRow", "0")
text(s12, RX, 10.9, RW, 3.0, [
    "• Counting以外の問は既存と同じ入力で答える",
    "• 回答のシステムプロンプトは，残したフレームの説明に合わせて書き換えた",
], size=14, color=SUB, space_after=4)
text(s12, RX, 13.9, RW, 0.9, "評価", size=20, bold=True, color=GREEN)
text(s12, RX, 14.9, RW, 3.8, [
    "• 選択式の正答率（%）",
    "• GPUメモリ不足（OOM）の問は不正解として数える",
    "• 全2,500問は，Countingの193問だけ差し替えて計算",
    "• RTX A6000（48GB）1枚",
], size=15, space_after=4)
set_notes(s12, "データは StreamingBench Real-Time の Counting 193問。172問がこれまでの回数を聞く問で、そのうち170問は"
               "1つの映画講義シリーズ33本で『解説の途中に映画の場面が何回差し込まれたか』を聞く。残り21問は今見えている数。\n"
               "フレーム選択は Qwen3-VL-4B-Instruct をそのまま使い、回答は OneStreamer-4B。文章の記録は既存の窓32秒の記録を"
               "そのまま入れ、提案では直近16枚の代わりに、質問の時刻までに残したフレームをすべて、元の解像度で入れる。"
               "メモリ不足で答えられなかった問は不正解として数える。\n\n出典: specs/2026-12-08-onestreamer-v2-counting-frame-select-spec.md")


# ---------------------------------------------------------------- 13 枚目: 定量的結果（正答率）
s13 = SLIDES[12]
remove(body_placeholder(s13))
cd = CategoryChartData()
cd.categories = ["Counting全体\n（193問）", "映画の差し込み\n（170問）", "今見えている数\n（21問）"]
cd.add_series("記録なし（直近16枚）", (45.08, 43.53, 61.90))
cd.add_series("OneStreamer（既存）", (54.92, 54.12, 61.90))
cd.add_series("提案", (49.74, 53.53, 23.81))
gf = s13.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Cm(0.92), Cm(2.8), Cm(19.4), Cm(15.0), cd)
gf.name = "正答率のグラフ"
ch = gf.chart
ch.font.size = Pt(14)
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.TOP
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(14)
ch.has_title = True
ch.chart_title.text_frame.text = "正答率（%）"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = False
va = ch.value_axis
va.maximum_scale = 80; va.minimum_scale = 0; va.major_unit = 20
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = rgb("E3E6EA")
va.format.line.fill.background()
va.tick_labels.font.size = Pt(12); va.tick_labels.font.color.rgb = rgb(SUB)
ca = ch.category_axis
ca.tick_labels.font.size = Pt(14)
ca.format.line.color.rgb = rgb("BFC5CC")
plot = ch.plots[0]
plot.gap_width = 70; plot.overlap = -5
for ser, col in zip(plot.series, (GRAY, GREEN, PINK)):
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = rgb(col)
    ser.format.line.fill.background()
plot.has_data_labels = True
dl = plot.data_labels
dl.number_format = "0.00"; dl.number_format_is_linked = False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size = Pt(11); dl.font.color.rgb = rgb(DARK)

RX, RW = 21.0, 11.9
cy = 2.95
for big, small, head, body, col in [
    ("59.87%", "（既存 57.24%）", "映画の差し込み：メモリ不足を除く152問",
     "提案だけ正解 16問，既存だけ正解 12問", PINK),
    ("23問", "", "GPUメモリ不足（OOM）",
     "残した枚数が多い問（最大668枚）。既存ではこのうち10問が正解", RED),
    ("23.81%", "（既存 61.90%）", "今見えている数（21問）",
     "直近の映像の代わりに残したフレームだけを見るので，今の様子が入らない可能性（未確認）", SUB),
]:
    h = 4.55
    box(s13, RX, cy, RW, h, fill=GRAY_BG, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    text(s13, RX + 0.5, cy + 0.3, RW - 1.0, 1.4,
         [[(big, {"size": 32, "bold": True, "color": col}), (small, {"size": 14, "color": SUB})]], size=32)
    text(s13, RX + 0.5, cy + 1.75, RW - 1.0, 0.8, head, size=15, bold=True)
    text(s13, RX + 0.5, cy + 2.55, RW - 1.0, 1.9, body, size=13, color=SUB)
    cy += h + 0.3
text(s13, 0.92, 17.95, 32.0, 0.7,
     "全2,500問：既存 86.28% → Countingだけ提案に差し替え 85.88%　　OOMの問は不正解として数えた",
     size=12, color=SUB, name="結果 注")
set_notes(s13, "Counting 全体では既存 54.92 に対し提案 49.74 で下がった。映画の差し込みの170問ではほぼ同じ（54.12 → 53.53）で、"
               "メモリ不足にならなかった152問に限ると 87 → 91問正解（57.24 → 59.87）。メモリ不足の23問は、残した枚数が"
               "多くて入力が約12万トークンを超えた問で、既存ではこのうち10問が正解だった。今見えている数の21問は 61.90 → 23.81"
               "と大きく下がった。直近16枚の代わりに残したフレームだけを見るので、ショットが変わらないあいだの今の様子を"
               "見ていない可能性があるが、確かめていない。\n\n出典: fsel-p1-all の analysis/summary.md、answer/v2/shard-0-of-1.jsonl")


# ---------------------------------------------------------------- 13 枚目のあとに 1 枚: 計算量と GPU メモリ
layout = s13.slide_layout
s_new = prs.slides.add_slide(layout)
s_new.shapes.title.text = "定量的結果：残した枚数とGPUメモリ"
s_new.shapes.title.text_frame.paragraphs[0].runs[0].font.size = Pt(36)
ph = body_placeholder(s_new)
if ph is not None:
    remove(ph)
pts = json.load(open(POINTS))
xy = XyChartData()
s_ok = xy.add_series("答えられた問（170問）")
for p in pts:
    if p["st"] == "ok":
        s_ok.add_data_point(p["tok"] / 10000, p["mem"] / 1024)
s_oom = xy.add_series("メモリ不足（23問，48GBの位置に表示）")
for p in pts:
    if p["st"] != "ok":
        s_oom.add_data_point(min(p["tok"], 650000) / 10000, 48.0)
gf2 = s_new.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER, Cm(0.92), Cm(2.8), Cm(19.4), Cm(15.6), xy)
gf2.name = "GPUメモリのグラフ"
c2 = gf2.chart
c2.font.size = Pt(12)
c2.has_legend = True; c2.legend.position = XL_LEGEND_POSITION.TOP; c2.legend.include_in_layout = False
c2.legend.font.size = Pt(13)
for ser, col, mk in zip(c2.plots[0].series, (PINK, RED), (XL_MARKER_STYLE.CIRCLE, XL_MARKER_STYLE.X)):
    ser.format.line.fill.background()
    ser.marker.style = mk; ser.marker.size = 7
    ser.marker.format.fill.solid(); ser.marker.format.fill.fore_color.rgb = rgb(col)
    ser.marker.format.line.color.rgb = rgb(col)
va = c2.value_axis
va.minimum_scale = 0; va.maximum_scale = 50; va.major_unit = 10
va.has_major_gridlines = True; va.major_gridlines.format.line.color.rgb = rgb("E3E6EA")
va.has_title = True; va.axis_title.text_frame.text = "GPUメモリの最大（GB = 1,024 MiB）"
va.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(13)
va.axis_title.text_frame.paragraphs[0].runs[0].font.bold = False
va.tick_labels.font.color.rgb = rgb(SUB)
ha = c2.category_axis
ha.minimum_scale = 0; ha.maximum_scale = 65; ha.major_unit = 10
ha.has_title = True; ha.axis_title.text_frame.text = "回答時の入力トークン数（万）"
ha.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(13)
ha.axis_title.text_frame.paragraphs[0].runs[0].font.bold = False
ha.tick_labels.font.color.rgb = rgb(SUB)
ha.has_major_gridlines = False

RX, RW = 21.0, 11.9
text(s_new, RX, 2.95, RW, 0.9, "回答時（Counting 193問）", size=18, bold=True, color=PINK)
text(s_new, RX, 3.95, RW, 6.0, [
    "• 残したフレーム：中央値24枚，最大668枚",
    "• 入力トークン：中央値2.6万（直近16枚では3.3万）",
    "• GPUメモリの最大：中央値14.5GB，最大37.1GB（直近16枚では最大17.3GB）",
    "• 約12万トークンを超えるとメモリ不足（23問）",
], size=15, space_after=6)
text(s_new, RX, 10.6, RW, 0.9, "フレーム選択（55本・16,593秒）", size=18, bold=True, color=PINK)
text(s_new, RX, 11.6, RW, 6.5, [
    "• 動画1秒あたり1.31秒（文章の記録は1.57秒）",
    "• GPUメモリの最大 10.2GB",
    "• 2本でCHANGEが止まらなくなった（sample_73：741秒中668枚，sample_95：340秒中290枚）",
], size=15, space_after=6)
set_notes(s_new, "答える段階の GPU メモリは、入力トークン数が多いほど増える。残した枚数は中央値24枚で、直近16枚より"
                 "少ない問も多いので、入力トークンの中央値は直近16枚より小さい。ただし CHANGE が止まらなくなった動画などで"
                 "枚数が増え、約12万トークンを超えると A6000（48GB）に収まらずメモリ不足になった（23問）。フレーム選択は"
                 "動画1秒あたり1.31秒で、文章の記録（1.57秒）とは別に測った値（同時に動かしたときの測定はしていない）。\n\n"
                 "出典: fsel-p1-all の analysis/summary.md、answer/v2/shard-0-of-1.jsonl、"
                 "experiments/2026-12-08-onestreamer-v2-frame-select.md（記録の時間は 10 本の節）")

# 足したスライドを 13 枚目の直後へ動かし、セクションにも入れる
sldIdLst = prs.part._element.find(qn("p:sldIdLst"))
ids = list(sldIdLst)
new_id = ids[-1]
sldIdLst.remove(new_id)
sldIdLst.insert(13, new_id)
P14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"
s13_id = ids[12].get("id")
for el in prs.part._element.iter(f"{{{P14}}}sldId"):
    if el.get("id") == s13_id:
        ne = copy.deepcopy(el); ne.set("id", new_id.get("id"))
        el.addnext(ne)
        break

prs.save(OUT)
print("saved", OUT)
