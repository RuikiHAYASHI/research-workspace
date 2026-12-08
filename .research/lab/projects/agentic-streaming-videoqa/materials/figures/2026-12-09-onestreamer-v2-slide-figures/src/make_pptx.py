"""10・11 枚目の図を、PowerPoint の図形（文字・四角・線・画像）で組んだ pptx に書き出す。

図の配置は make_figs.py の overview() / detail() をそのまま使い、描く先だけを PowerPoint に替える。
発表スライドを型（スライドの大きさ・テーマ・レイアウト）として読み、10・11 枚目のタイトルだけを残して図を描く。

uvx --with python-pptx python make_pptx.py <発表スライド.pptx> <frames_dir> <out.pptx>
"""
import re
import sys
from contextlib import contextmanager
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Cm, Emu, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_figs as mf  # noqa: E402

FIG_WIDTH = Cm(33.0)       # 図の幅 1600 px をスライドの幅（33.87 cm）の中に収める
TOP = {10: Cm(2.55), 11: Cm(2.6)}   # タイトル（下端 2.5 cm）の下から描く
ASCENT = 1.16              # Noto Sans JP の文字の上端から基準線まで（文字の大きさに対する比）
MONO_FONT = "Consolas"


def rgb(c):
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return RGBColor.from_string(c)


def drop_style(shape):
    """テーマの既定の線・塗り・影を使わず、ここで決めた見た目だけにする"""
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


def set_line(shape, color, width_emu, dash=None, arrow=False, op=1):
    ln = shape.line
    if color in (None, "none"):
        ln.fill.background()
        return
    ln.color.rgb = rgb(color)
    ln.width = Emu(int(width_emu))
    if dash:
        ln.dash_style = MSO_LINE_DASH_STYLE.DASH
    lnx = shape._element.spPr.find(qn("a:ln"))
    if op != 1:
        clr = lnx.find(qn("a:solidFill")).find(qn("a:srgbClr"))
        etree.SubElement(clr, qn("a:alpha")).set("val", str(int(op * 100000)))
    if arrow:
        te = etree.SubElement(lnx, qn("a:tailEnd"))
        te.set("type", "triangle"); te.set("w", "med"); te.set("len", "med")


def parse_path(d):
    """M / L / H / V / l / h / v / z だけの SVG のパスを、点の列（部分ごと）にする"""
    toks = re.findall(r"[MLHVZmlhvz]|-?\d*\.?\d+(?:e-?\d+)?", d)
    subs, cur, x, y, i = [], None, 0.0, 0.0, 0
    while i < len(toks):
        c = toks[i]; i += 1
        if c in "Mm":
            nx, ny = float(toks[i]), float(toks[i + 1]); i += 2
            x, y = (nx, ny) if c == "M" else (x + nx, y + ny)
            cur = {"pts": [(x, y)], "closed": False}; subs.append(cur)
        elif c in "Ll":
            nx, ny = float(toks[i]), float(toks[i + 1]); i += 2
            x, y = (nx, ny) if c == "L" else (x + nx, y + ny); cur["pts"].append((x, y))
        elif c in "Hh":
            v = float(toks[i]); i += 1
            x = v if c == "H" else x + v; cur["pts"].append((x, y))
        elif c in "Vv":
            v = float(toks[i]); i += 1
            y = v if c == "V" else y + v; cur["pts"].append((x, y))
        elif c in "Zz":
            cur["closed"] = True
        else:
            raise ValueError(f"未対応のパス: {c} in {d}")
    return subs


class PptxFig(mf.Fig):
    """make_figs.Fig と同じ呼び方で、PowerPoint の図形を置く"""

    def __init__(self, slide, ox, oy, k):
        self.slide, self.ox, self.oy, self.k = slide, ox, oy, k
        self.shapes = slide.shapes

    def X(self, x): return Emu(int(self.ox + x * self.k))
    def Y(self, y): return Emu(int(self.oy + y * self.k))
    def L(self, v): return Emu(int(v * self.k))

    def add(self, s):
        raise RuntimeError("SVG の文字列は PowerPoint に置けない")

    def save(self, name):
        pass

    # ---- 文字 ----
    def t(self, x, y, s, size=18, c=mf.DARK, w="normal", a="start", f=mf.JP, st="normal"):
        s = s.replace("&amp;", "&")
        width = len(s) * size * 1.1 + 40
        h = size * 1.6
        left = {"start": x, "middle": x - width / 2, "end": x - width}[a]
        tb = self.shapes.add_textbox(self.X(left), self.Y(y - ASCENT * size), self.L(width), self.L(h))
        tf = tb.text_frame
        tf.word_wrap = False
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.TOP
        p = tf.paragraphs[0]
        p.alignment = {"start": PP_ALIGN.LEFT, "middle": PP_ALIGN.CENTER, "end": PP_ALIGN.RIGHT}[a]
        r = p.add_run(); r.text = s
        r.font.size = Pt(size * self.k / 12700)
        r.font.bold = (w == "bold")
        r.font.italic = (st == "italic")
        r.font.color.rgb = rgb(c)
        if f == mf.MONO:
            r.font.name = MONO_FONT
        tb.name = f"文字 {s[:20]}"
        return tb

    # ---- 四角 ----
    def r(self, x, y, w, h, fill="none", stroke="none", sw=2, rx=8, dash=None, op=1):
        kind = MSO_SHAPE.ROUNDED_RECTANGLE if rx > 0 else MSO_SHAPE.RECTANGLE
        sh = self.shapes.add_shape(kind, self.X(x), self.Y(y), self.L(w), self.L(h))
        drop_style(sh)
        if rx > 0:
            sh.adjustments[0] = min(rx / max(min(w, h), 1e-6), 0.5)
        if fill in (None, "none"):
            sh.fill.background()
        else:
            sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
            if op != 1:
                clr = sh._element.spPr.find(qn("a:solidFill")).find(qn("a:srgbClr"))
                etree.SubElement(clr, qn("a:alpha")).set("val", str(int(op * 100000)))
        set_line(sh, stroke, sw * self.k, dash=dash)
        return sh

    def circle(self, cx, cy, r, fill):
        sh = self.shapes.add_shape(MSO_SHAPE.OVAL, self.X(cx - r), self.Y(cy - r), self.L(2 * r), self.L(2 * r))
        drop_style(sh)
        sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
        sh.line.fill.background()

    # ---- 線 ----
    def l(self, x1, y1, x2, y2, c=mf.DARK, sw=2, arrow=False, dash=None, op=1):
        cn = self.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, self.X(x1), self.Y(y1), self.X(x2), self.Y(y2))
        drop_style(cn)
        set_line(cn, c, sw * self.k, dash=dash, arrow=arrow, op=op)
        return cn

    def p(self, d, c=mf.DARK, sw=2, fill="none", arrow=False, op=1, dash=None):
        subs = parse_path(d)
        for j, sub in enumerate(subs):
            pts, last = sub["pts"], (j == len(subs) - 1)
            if len(pts) == 2 and not sub["closed"]:
                self.l(*pts[0], *pts[1], c=c, sw=sw, arrow=arrow and last, op=op, dash=dash)
                continue
            fb = self.shapes.build_freeform(self.X(pts[0][0]), self.Y(pts[0][1]), scale=1.0)
            fb.add_line_segments([(self.X(px), self.Y(py)) for px, py in pts[1:]], close=sub["closed"])
            sh = fb.convert_to_shape()
            drop_style(sh)
            if fill in (None, "none"):
                sh.fill.background()
            else:
                sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
            set_line(sh, c, sw * self.k, dash=dash, arrow=arrow and last, op=op)

    # ---- 画像（枠いっぱいに切り抜く）----
    def img(self, x, y, w, h, path, op=1, border=None):
        pic = self.shapes.add_picture(str(path), self.X(x), self.Y(y), self.L(w), self.L(h))
        iw, ih = Image.open(path).size
        ia, ba = iw / ih, w / h
        if ia > ba + 1e-6:
            cut = (1 - ba / ia) / 2; pic.crop_left = pic.crop_right = cut
        elif ia < ba - 1e-6:
            cut = (1 - ia / ba) / 2; pic.crop_top = pic.crop_bottom = cut
        if border:
            pic.line.color.rgb = rgb(border); pic.line.width = Emu(int(2 * self.k))
        pic.name = f"フレーム {Path(path).stem}"
        return pic

    # ---- 吹き出し（角丸の吹き出しの図形）----
    def bubble(self, x, y, w, h, c, fill, tail="bl"):
        sh = self.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGULAR_CALLOUT, self.X(x), self.Y(y), self.L(w), self.L(h))
        drop_style(sh)
        tip_x = 28 if tail == "bl" else w - 28
        sh.adjustments[0] = (tip_x - w / 2) / w
        sh.adjustments[1] = (h / 2 + 16) / h
        sh.adjustments[2] = 12 / min(w, h)
        sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
        set_line(sh, c, 2.4 * self.k)

    # ---- ひとまとまり（グループ）----
    @contextmanager
    def group(self, name):
        outer = self.shapes
        grp = outer.add_group_shape()
        grp.name = name
        self.shapes = grp.shapes
        try:
            yield grp
        finally:
            self.shapes = outer

    def _grouped(self, name, fn, *a):
        with self.group(name):
            fn(self, *a)

    def ic_doc(self, *a): self._grouped("アイコン 文書", mf.Fig.ic_doc, *a)
    def ic_frames(self, *a): self._grouped("アイコン フレーム", mf.Fig.ic_frames, *a)
    def ic_chip(self, *a): self._grouped("アイコン VLM", mf.Fig.ic_chip, *a)


def keep_only(prs, keep):
    """keep（1 始まりの番号）以外のスライドを外す"""
    lst = prs.slides._sldIdLst
    kept_ids = set()
    for i, sld in enumerate(list(lst), 1):
        if i in keep:
            kept_ids.add(sld.get("id"))
        else:
            prs.part.drop_rel(sld.rId)
            lst.remove(sld)
    # セクションの一覧（p14:sectionLst）からも外す。残すと PowerPoint が修復を求める
    P14 = "{http://schemas.microsoft.com/office/powerpoint/2010/main}"
    for el in list(prs.part._element.iter(P14 + "sldId")):
        if el.get("id") not in kept_ids:
            el.getparent().remove(el)


def clear_but_title(slide):
    for sh in list(slide.shapes):
        if sh.is_placeholder and sh.placeholder_format.type in (PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE):
            continue
        sh._element.getparent().remove(sh._element)
    # 使われなくなった画像の参照を外す
    xml = etree.tostring(slide._element).decode()
    for rId, rel in list(slide.part.rels.items()):
        if rel.reltype.endswith("/image") and f'"{rId}"' not in xml:
            slide.part.drop_rel(rId)


def main():
    deck, frames, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    mf.FR = frames
    prs = Presentation(str(deck))
    keep_only(prs, {10, 11})
    k = FIG_WIDTH / 1600
    ox = (prs.slide_width - FIG_WIDTH) / 2
    for slide, no, draw in zip(prs.slides, (10, 11), (mf.overview, mf.detail)):
        clear_but_title(slide)
        draw(lambda W, H, s=slide, n=no: PptxFig(s, ox, TOP[n], k))
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    print("saved", out)


if __name__ == "__main__":
    main()
