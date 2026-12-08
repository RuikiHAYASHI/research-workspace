"""10・11 枚目の図のたたき台（sample_75、271 秒の Counting の問の実例）を SVG で描く。
フレームは extract_frames.sh で取り出しておく。
python3 make_figs.py <frames_dir> <out_dir>   → slide10_overview.svg, slide11_detail.svg
"""
import base64, sys
from contextlib import nullcontext
from pathlib import Path

FR = OUT = None  # main（または make_pptx.py）で決める
JP = "Noto Sans CJK JP, Noto Sans JP, sans-serif"
MONO = "DejaVu Sans Mono, monospace"
DARK, GRAY, LGRAY = "#252525", "#6b7280", "#d7dde3"
GREEN, GREEN_BG = "#155B50", "#E1F3EC"
MAG, MAG_BG = "#A02A93", "#FBEEF9"
AMBER = "#E0A21B"
RED = "#C0392B"
BLUEGRAY = "#A9BAC7"

TQ = 271
KEPT = [0.75, 21.75, 23.75, 26.75, 28.75, 50.75, 52.75, 53.75, 56.75, 169.75, 173.75, 178.75, 183.75, 186.75,
        189.75, 190.75, 193.75, 196.75, 198.75, 200.75, 209.75, 211.75, 214.75, 230.75, 232.75, 234.75, 236.75,
        239.75, 241.75, 244.75]
# 目で確かめた中身（0 = 講師、1〜5 = 何回目の差し込みか）
LAB = [0, 1, 1, 1, 0, 2, 2, 2, 0] + [3] * 10 + [0, 4, 4, 0] + [5] * 6 + [0]
SEGS = [(21, 27, "Scary Movie"), (50, 55, "Hamlet"), (169, 199, "続・夕陽のガンマン"), (209, 214, "同"),
        (230, 243, "Inside Llewyn Davis")]
assert len(KEPT) == len(LAB) == 30


def b64(p):
    return "data:image/jpeg;base64," + base64.b64encode(Path(p).read_bytes()).decode()


class Fig:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                  f'width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>']
        for c in (DARK, GRAY, MAG, GREEN, RED, BLUEGRAY):
            self.o.append(f'<marker id="a{c[1:]}" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto" '
                          f'markerUnits="userSpaceOnUse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>')
        self.o.append(f'</defs><rect width="{w}" height="{h}" fill="#fff"/>')

    def add(self, s): self.o.append(s)

    def t(self, x, y, s, size=18, c=DARK, w="normal", a="start", f=JP, st="normal"):
        self.add(f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" fill="{c}" font-weight="{w}" '
                 f'font-style="{st}" text-anchor="{a}">{s}</text>')

    def r(self, x, y, w, h, fill="none", stroke="none", sw=2, rx=8, dash=None, op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}" opacity="{op}"{d}/>')

    def l(self, x1, y1, x2, y2, c=DARK, sw=2, arrow=False, dash=None, op=1):
        m = f' marker-end="url(#a{c[1:]})"' if arrow else ""
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}" opacity="{op}"{m}{d}/>')

    def p(self, d, c=DARK, sw=2, fill="none", arrow=False, op=1, dash=None):
        m = f' marker-end="url(#a{c[1:]})"' if arrow else ""
        o = f' opacity="{op}"' if op != 1 else ""
        o += f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{sw}"{o}{m}/>')

    def group(self, name):
        """PowerPoint ではひとまとまり（グループ）にする。SVG では何もしない"""
        return nullcontext()

    def circle(self, cx, cy, r, fill):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>')

    def img(self, x, y, w, h, path, op=1, border=None):
        self.add(f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" '
                 f'opacity="{op}" xlink:href="{b64(path)}"/>')
        if border:
            self.r(x, y, w, h, stroke=border, sw=2, rx=0)

    # ---- アイコン（線画、1 色）----
    def ic_doc(self, x, y, s, c):
        k = s / 40
        self.p(f"M{x+6*k},{y+2*k} h{20*k} l{10*k},{10*k} v{26*k} h{-30*k} z", c, 2.4)
        self.p(f"M{x+26*k},{y+2*k} v{10*k} h{10*k}", c, 2.4)
        for i in range(3):
            self.l(x + 12 * k, y + (19 + 6 * i) * k, x + 30 * k, y + (19 + 6 * i) * k, c, 2.2)

    def ic_frames(self, x, y, s, c):
        k = s / 40
        self.r(x + 10 * k, y + 2 * k, 28 * k, 20 * k, fill="#fff", stroke=c, sw=2.2, rx=2)
        self.r(x + 2 * k, y + 12 * k, 28 * k, 22 * k, fill="#fff", stroke=c, sw=2.4, rx=2)
        self.p(f"M{x+5*k},{y+31*k} l{8*k},{-9*k} l{6*k},{6*k} l{4*k},{-4*k} l{5*k},{7*k}", c, 2)
        self.circle(x + 23 * k, y + 18 * k, 2.4 * k, c)

    def ic_chip(self, x, y, s, c):
        k = s / 40
        self.r(x + 8 * k, y + 8 * k, 24 * k, 24 * k, fill="#fff", stroke=c, sw=2.4, rx=3)
        self.r(x + 14 * k, y + 14 * k, 12 * k, 12 * k, fill=c, rx=1)
        for i in range(3):
            o = (13 + 7 * i) * k
            self.l(x + o, y + 2 * k, x + o, y + 8 * k, c, 2.2); self.l(x + o, y + 32 * k, x + o, y + 38 * k, c, 2.2)
            self.l(x + 2 * k, y + o, x + 8 * k, y + o, c, 2.2); self.l(x + 32 * k, y + o, x + 38 * k, y + o, c, 2.2)

    def bubble(self, x, y, w, h, c, fill, tail="bl"):
        tx = x + 30 if tail == "bl" else x + w - 30
        self.add(f'<path d="M{x+12},{y} h{w-24} a12,12 0 0 1 12,12 v{h-24} a12,12 0 0 1 -12,12 '
                 f'H{tx+12} l-14,16 l2,-16 H{x+12} a12,12 0 0 1 -12,-12 v{-(h-24)} a12,12 0 0 1 12,-12 z" '
                 f'fill="{fill}" stroke="{c}" stroke-width="2.4"/>')

    def save(self, name):
        self.o.append("</svg>")
        (OUT / name).write_text("\n".join(self.o), encoding="utf-8")


def filmstrip(f, x0, y0, x1, tmax, h=74):
    """スライド 2 と同じ黒いフィルム。20 秒ごとの 1 枚、質問より後は「?」"""
    sx = (x1 - x0) / tmax
    f.r(x0 - 6, y0, x1 - x0 + 12, h + 28, fill="#23272f", rx=4)
    for xx in range(int(x0), int(x1), 18):
        f.r(xx, y0 + 4, 10, 6, fill="#fff", rx=1); f.r(xx, y0 + h + 18, 10, 6, fill="#fff", rx=1)
    for t in range(0, tmax, 20):
        x = x0 + t * sx + 1.5; w = 20 * sx - 3
        if t + 10 < TQ:
            f.img(x, y0 + 14, w, h, FR / "strip" / f"{t+10:03d}.jpg")
        else:
            f.r(x, y0 + 14, w, h, fill="#3a404b", rx=0)
            f.t(x + w / 2, y0 + 14 + h / 2 + 9, "?", 26, "#c9ced6", "bold", "middle")
    return sx


def axis_and_segments(f, x0, y, sx, tmax, label=True):
    f.l(x0, y, x0 + tmax * sx + 14, y, GRAY, 1.6, arrow=True)
    f.t(x0 + tmax * sx + 20, y + 6, "時間", 15, GRAY)
    for t in (0, 60, 120, 180, 240):
        f.l(x0 + t * sx, y - 4, x0 + t * sx, y + 4, GRAY, 1.4)
        f.t(x0 + t * sx, y + 22, f"{t} 秒", 13, GRAY, a="middle")
    for i, (a, b, name) in enumerate(SEGS, 1):
        f.r(x0 + a * sx, y - 9, max((b - a) * sx, 6), 9, fill=AMBER, rx=1)
        if label:
            f.t(x0 + (a + b) / 2 * sx, y - 14, f"{i}", 14, "#9a6b00", "bold", "middle")


def qline(f, x, y0, y1, text=True):
    f.l(x, y0, x, y1, RED, 2.2, dash="7,5")
    if text:
        f.t(x, y0 - 8, "質問（271 秒）", 17, RED, "bold", "middle")


# ======================= 10 枚目: 全体像 =======================
def overview(make=Fig):
    W, H = 1600, 800
    f = make(W, H)
    x0, x1, tmax = 150, 1420, 300
    sx = (x1 - x0) / tmax
    xq = x0 + TQ * sx
    f.t(20, 100, "入力動画", 22, DARK, "bold")
    f.t(20, 124, "StreamingBench", 13, GRAY)
    f.t(20, 140, "Counting の実例", 13, GRAY)
    with f.group("入力動画のフィルム"):
        filmstrip(f, x0, 46, x1, tmax)
    with f.group("時間軸と映画の差し込み"):
        axis_and_segments(f, x0, 172, sx, tmax)
    f.t(x0 - 8, 168, "映画の差し込み", 13, "#9a6b00", a="end")
    qline(f, xq, 36, 470)

    # 提案: フレーム選択（質問前）
    bx, by, bw, bh = x0 - 10, 206, xq - x0 - 4, 196
    f.r(bx, by, bw, bh, fill=MAG_BG, stroke=MAG, sw=2.4, rx=16)
    f.t(bx + 18, by + 32, "【提案手法】タスク別フレーム選択", 21, MAG, "bold")
    f.t(bx + 18, by + 56, "質問が来る前に、VLM が 1 秒ごとに「場面が切り替わったか」を判定し、切り替わったフレームだけを残す", 15, DARK)
    # KEEP の目盛り（実際の 30 個の時刻）
    ty = by + 78
    with f.group("残した時刻の目盛り"):
        f.l(x0, ty, xq - 2, ty, LGRAY, 6)
        for t in KEPT:
            f.l(x0 + t * sx, ty - 7, x0 + t * sx, ty + 7, MAG, 2.6)
    # 残したフレーム 30 枚
    with f.group("残したフレーム 30 枚"):
        n = len(KEPT); gap = 2
        tw = (bw - 36 - gap * (n - 1)) / n; th = tw * 9 / 16
        fy = by + 104
        for i, t in enumerate(KEPT):
            fx = bx + 18 + i * (tw + gap)
            f.img(fx, fy, tw, th, FR / "kept" / f"{t:07.2f}.jpg", border=MAG if LAB[i] else None)
            f.p(f"M{x0+t*sx},{ty+8} L{fx+tw/2},{fy-2}", MAG, 0.8)
        # 差し込みごとの括弧
        gy = fy + th + 8
        for k in range(1, 6):
            idx = [i for i, v in enumerate(LAB) if v == k]
            a = bx + 18 + idx[0] * (tw + gap); b = bx + 18 + idx[-1] * (tw + gap) + tw
            f.r(a, gy, b - a, 5, fill=AMBER, rx=1)
            f.t((a + b) / 2, gy + 21, str(k), 14, "#9a6b00", "bold", "middle")
    f.ic_frames(bx + bw - 56, by + 10, 38, MAG)

    # 文章の記録（OneStreamer、既存）
    mx, my, mw, mh = 40, 470, 560, 168
    with f.group("テキストメモリ"):
        f.r(mx, my, mw, mh, fill="#fff", stroke=BLUEGRAY, sw=2.4, rx=14)
        f.ic_doc(mx + 16, my + 14, 40, GREEN)
        f.t(mx + 66, my + 40, "テキストメモリ", 20, DARK, "bold")
        f.t(mx + 210, my + 40, "OneStreamer が質問前に書いた文章", 14, GRAY)
        lines = ["[21s] A clip from 'Scary Movie (2000)' is shown…",
                 "[50s] A clip from 'Hamlet (1990)' is shown…",
                 "[178s] The video cuts to a scene from 'The Good…'",
                 "[239s] … a scene from 'Inside Llewyn Davis' …"]
        for i, s in enumerate(lines):
            f.t(mx + 22, my + 76 + i * 22, s, 13.5, "#3d4650", f=MONO)
    f.p(f"M{x0-40},{190} V{my-4}", GRAY, 1.6, arrow=True)
    f.t(x0 - 32, 445, "OneStreamer（既存）", 13, GRAY)

    # VLM（OneStreamer）
    vx, vy, vw, vh = 660, 676, 300, 96
    f.r(vx, vy, vw, vh, fill=GREEN_BG, stroke=GREEN, sw=2.6, rx=14)
    f.ic_chip(vx + 18, vy + 26, 44, GREEN)
    f.t(vx + 76, vy + 46, "VLM", 26, GREEN, "bold")
    f.t(vx + 76, vy + 74, "（OneStreamer）", 16, GREEN)
    # 画像列
    f.p(f"M{vx+90},{by+bh} V{vy-4}", MAG, 3.2, arrow=True)
    f.t(vx + 104, 452, "画像列", 19, MAG, "bold")
    f.t(vx + 104, 476, "Counting: 残した 30 枚", 14.5, MAG)
    f.t(vx + 104, 497, "それ以外: 直近 16 枚", 14.5, GRAY)
    f.p(f"M{mx+mw},{my+mh/2} H{620} V{vy+vh/2} H{vx-4}", BLUEGRAY, 3, arrow=True)
    # 質問
    qx, qy, qw, qh = 1140, 488, 430, 116
    f.p(f"M{xq},{470} V{qy-2}", RED, 2.4)
    f.bubble(qx, qy, qw, qh, RED, "#fff", tail="bl")
    f.t(qx + 20, qy + 30, "質問（271 秒）", 16, RED, "bold")
    f.t(qx + 20, qy + 58, "この人の解説中に、映画の場面は", 17)
    f.t(qx + 20, qy + 82, "これまでに何回差し込まれた？", 17)
    f.t(qx + 20, qy + 104, "A. 4　B. 5　C. 3　D. 2", 14, GRAY)
    f.p(f"M{qx+30},{qy+qh+18} V{648} H{vx+250} V{vy-4}", RED, 2.4, arrow=True)
    # 回答
    ax, ay, aw, ah = 1050, 690, 250, 70
    f.l(vx + vw, vy + vh / 2, ax - 4, vy + vh / 2, DARK, 2.6, arrow=True)
    f.r(ax, ay, aw, ah, fill="#fff", stroke=DARK, sw=2.4, rx=12)
    f.t(ax + 18, ay + 28, "回答", 15, GRAY, "bold")
    f.t(ax + 18, ay + 56, "B. 5 回です！", 22, DARK, "bold")
    f.save("slide10_overview.svg")


# ======================= 11 枚目: タスク別のフレーム選択 =======================
def detail(make=Fig):
    W, H = 1600, 790
    f = make(W, H)
    # --- 上: Counting ---
    f.r(20, 16, 1560, 490, fill=MAG_BG, stroke=MAG, sw=2.4, rx=16)
    f.t(44, 54, "回数を聞く質問（Counting）のとき", 23, MAG, "bold")
    f.t(44, 80, "質問が来る前から、VLM が 1 秒ごとに「場面が切り替わったか」を判定。切り替わったフレームを残し、質問が来たら全部渡す", 15.5)
    x0, tmax = 250, TQ
    x1 = 1420
    sx = (x1 - x0) / tmax
    # 1 秒ごとの判定（271 マス）
    y = 120
    f.ic_chip(44, y - 2, 40, MAG)
    f.t(92, y + 16, "VLM", 20, MAG, "bold")
    f.t(92, y + 36, "1 秒ごとに判定", 13, GRAY)
    keep = {int(t) for t in KEPT}
    with f.group("1 秒ごとの判定"):
        for s in range(tmax):
            c = MAG if s in keep else "#e6e8ec"
            f.r(x0 + s * sx + 0.3, y, sx - 0.6, 34, fill=c, rx=0)
    f.t(x1 + 12, y + 8, "■ 残す（30 秒）", 13, MAG)
    f.t(x1 + 12, y + 26, "■ 捨てる（241 秒）", 13, "#9aa1ab")
    axis_and_segments(f, x0, y + 62, sx, tmax)
    f.t(x1 + 12, y + 44, "■ 映画の差し込み", 13, "#9a6b00")
    qline(f, x0 + TQ * sx, y - 8, y + 76, text=False)
    f.t(x0 + TQ * sx, y - 14, "質問", 15, RED, "bold", "middle")
    # 残したフレーム（大きめ、2 段 × 15）
    cols, gap = 15, 6
    tw = (x1 - x0 + 150 - gap * (cols - 1)) / cols; th = tw * 9 / 16
    fy0 = y + 128
    pos = []
    for i, t in enumerate(KEPT):
        rr, cc = divmod(i, cols)
        fx = x0 - 100 + cc * (tw + gap); fy = fy0 + rr * (th + 62)
        pos.append((fx, fy))
    with f.group("残した時刻からの線"):
        for i, t in enumerate(KEPT):
            fx, fy = pos[i]
            if i < cols:
                f.p(f"M{x0+t*sx},{y+36} L{fx+tw/2},{fy-2}", MAG, 1, op=0.45)
    with f.group("残したフレーム 30 枚"):
        for i, t in enumerate(KEPT):
            fx, fy = pos[i]
            f.img(fx, fy, tw, th, FR / "kept" / f"{t:07.2f}.jpg", border=MAG if LAB[i] else "#b8bec6")
            f.t(fx + tw / 2, fy + th + 15, f"{int(t)}s", 11.5, GRAY, a="middle")

        # 差し込みごとのまとまり（段ごと）
        for rr in range(2):
            idx = list(range(rr * cols, (rr + 1) * cols))
            i = 0
            while i < len(idx):
                k = LAB[idx[i]]
                j = i
                while j + 1 < len(idx) and LAB[idx[j + 1]] == k:
                    j += 1
                if k:
                    a = pos[idx[i]][0]; b = pos[idx[j]][0] + tw; yy = pos[idx[i]][1] + th + 22
                    f.r(a, yy, b - a, 5, fill=AMBER, rx=1)
                    f.t((a + b) / 2, yy + 20, str(k), 14, "#9a6b00", "bold", "middle")
                i = j + 1
    f.t(44, fy0 + 20, "残した", 16, MAG, "bold")
    f.t(44, fy0 + 40, "フレーム", 16, MAG, "bold")
    f.t(44, fy0 + 62, "30 枚", 16, MAG, "bold")
    f.ic_frames(60, fy0 + 76, 40, MAG)
    # --- 下: それ以外 ---
    yb = 524
    f.r(20, yb, 1560, 252, fill="#f6f7f9", stroke=BLUEGRAY, sw=2.4, rx=16)
    f.t(44, yb + 38, "それ以外の質問のとき", 23, DARK, "bold")
    f.t(44, yb + 64, "質問の直前 16 秒（1 秒に 1 枚）をそのまま渡す（OneStreamer と同じ）", 15.5)
    n = 16; gap = 6
    tw = (1330 - gap * (n - 1)) / n; th = tw * 9 / 16
    fy = yb + 96
    with f.group("直近 16 枚"):
        for i, t in enumerate(range(255, 271)):
            fx = 150 + i * (tw + gap)
            f.img(fx, fy, tw, th, FR / "recent" / f"{t:03d}.jpg", border="#b8bec6")
            f.t(fx + tw / 2, fy + th + 16, f"{t}s", 11.5, GRAY, a="middle")
    f.ic_frames(60, fy + 4, 40, GRAY)
    f.r(150, fy + th + 34, 1330, 50, fill="#fff", stroke=LGRAY, sw=1.5, rx=10)
    f.t(170, fy + th + 66, "参考: 上と同じ質問（271 秒）でも、直近 16 枚には講師しか映らない。既存手法はこの 16 枚と文章の記録から「3 回」と答えた（正解は 5 回）",
        14.5, DARK)
    f.save("slide11_detail.svg")


if __name__ == "__main__":
    FR, OUT = Path(sys.argv[1]), Path(sys.argv[2])
    OUT.mkdir(parents=True, exist_ok=True)
    overview(); detail()
