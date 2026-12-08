"""OneStreamer v2 の手法図を SVG で描く。モデルは付け替えできる VLM、残すフレームは選ぶ基準（プロンプト）で決まる形で描く。

論文の 2 段組の幅（約 7 inch）に縮めても文字が 5〜6 pt 以上になるよう、幅 1400 px で描く。
実行: python3 make_method.py  → ../method.svg
PNG / PDF: ../README（manifest.md）を参照
"""
from pathlib import Path

F = "Liberation Sans, Arial, Helvetica, sans-serif"
MONO = "DejaVu Sans Mono, monospace"
BLUE, BLUE_BG = "#3b55b8", "#f3f5fc"
ORANGE, ORANGE_BG = "#d9730d", "#fff6ec"
RED, RED_BG = "#b83227", "#fdf2f0"
GREEN = "#2f8f63"
GRAY, LIGHT, DARK = "#6b7280", "#d1d5db", "#23272f"

W, H = 1400, 622


class Fig:
    def __init__(self):
        self.out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', "<defs>"]
        for c in (BLUE, ORANGE, RED, GRAY, DARK):
            self.out.append(f'<marker id="ah-{c[1:]}" markerWidth="9" markerHeight="9" refX="7" refY="4.5" '
                            f'orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L9,4.5 L0,9 z" fill="{c}"/></marker>')
        self.out += ["</defs>", f'<rect width="{W}" height="{H}" fill="#ffffff"/>']

    def add(self, s):
        self.out.append(s)

    def text(self, x, y, s, size=17, color=DARK, weight="normal", anchor="start", family=F, style="normal"):
        self.add(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{color}" font-weight="{weight}" '
                 f'font-style="{style}" text-anchor="{anchor}">{s}</text>')

    def rect(self, x, y, w, h, stroke="none", fill="none", r=10, sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def line(self, x1, y1, x2, y2, color, sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{d}/>')

    def arrow(self, d, color, sw=2.5, dash=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{ds} marker-end="url(#ah-{color[1:]})"/>')

    def save(self, path):
        self.out.append("</svg>")
        Path(path).write_text("\n".join(self.out), encoding="utf-8")


def plug(f, x, y, color):
    """付け替えできる部品の印（コンセントのプラグ）。(x, y) は本体の左上"""
    f.add(f'<g stroke="{color}" fill="{color}" stroke-linecap="round">'
          f'<line x1="{x + 5}" y1="{y - 7}" x2="{x + 5}" y2="{y}" stroke-width="2.5"/>'
          f'<line x1="{x + 13}" y1="{y - 7}" x2="{x + 13}" y2="{y}" stroke-width="2.5"/>'
          f'<rect x="{x}" y="{y}" width="18" height="11" rx="3" stroke-width="0"/>'
          f'<path d="M{x + 9},{y + 11} v5 q0,4 -5,4 h-6" fill="none" stroke-width="2"/></g>')


# ---- 説明用のサムネイル（実際の動画の画像は使わない） ----
def thumb(f, x, y, w, h, kind):
    f.add(f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 68 48" preserveAspectRatio="none">')
    if kind == "L":  # 講義: ホワイトボードの前で話す人
        f.add('<rect width="68" height="48" fill="#e7e9ee"/>')
        f.add('<rect x="24" y="6" width="38" height="24" fill="#ffffff" stroke="#9aa1ad" stroke-width="1"/>')
        for i, ln in enumerate((26, 20, 23)):
            f.add(f'<line x1="28" y1="{12 + i * 6}" x2="{28 + ln}" y2="{12 + i * 6}" stroke="#9aa1ad" stroke-width="1.6"/>')
        f.add('<circle cx="14" cy="20" r="6" fill="#5b6475"/>')
        f.add('<path d="M3,48 Q3,28 14,28 Q25,28 25,48 z" fill="#5b6475"/>')
    else:  # 差し込まれた映画の場面（ショットごとに色と形を変える）
        bg, fg = {"M1": ("#34465e", "#e7b46a"), "M2": ("#5a3b2e", "#f0d9a8"), "M3": ("#22463b", "#9fd3b4")}[kind]
        f.add(f'<rect width="68" height="48" fill="{bg}"/>')
        if kind == "M1":
            f.add(f'<circle cx="24" cy="22" r="5" fill="{fg}"/><circle cx="44" cy="22" r="5" fill="{fg}"/>')
            f.add(f'<rect x="18" y="28" width="12" height="12" rx="3" fill="{fg}"/><rect x="38" y="28" width="12" height="12" rx="3" fill="{fg}"/>')
        elif kind == "M2":
            f.add(f'<path d="M0,40 L22,18 L36,30 L48,20 L68,40 z" fill="{fg}" opacity="0.85"/><circle cx="54" cy="12" r="4" fill="#ffffff"/>')
        else:
            f.add(f'<path d="M14,40 L22,14 L30,40 z M36,40 L46,10 L56,40 z" fill="{fg}"/>')
        f.add('<rect width="68" height="5" fill="#000"/><rect y="43" width="68" height="5" fill="#000"/>')
        f.add('<rect x="22" y="36" width="24" height="3" fill="#ffffff" opacity="0.9"/>')  # 作品名の字幕
    f.add("</svg>")


# ---- 説明用の例（動画の流れ。数字は実データではない） ----
SHOTS = ["L", "L", "M1", "M2", "M2", "L", "L", "M3", "L", "L"]
TIMES = [0, 40, 84, 97, 115, 131, 170, 205, 236, 262]
KEEP = [0, 2, 3, 5, 7, 8]  # 0 は最初の 1 秒（判断によらず残す）。ほかはショットが変わった秒

X0, PITCH, TW, TH = 246, 74, 68, 48  # 時間の列


def col(i):
    return X0 + i * PITCH


f = Fig()

# ================= (a) 記録の段階 =================
f.rect(16, 16, 984, H - 32, BLUE, "#ffffff", r=14, sw=2)
f.text(36, 50, "(a) Streaming phase: every second, before the question is known", 22, BLUE, "bold")
plug(f, 812, 36, GRAY)
f.text(840, 50, "interchangeable VLM", 15, GRAY)

# 映像の流れ
SY = 78
f.rect(44, SY, 172, TH, GRAY, "#ffffff", r=8, sw=1.5)
f.text(130, SY + 21, "Video stream", 18, DARK, "bold", "middle")
f.text(130, SY + 40, "1-s clip per step", 15, GRAY, "normal", "middle")
for i, k in enumerate(SHOTS):
    thumb(f, col(i), SY, TW, TH, k)
    if i in KEEP:
        f.rect(col(i) - 2, SY - 2, TW + 4, TH + 4, ORANGE, "none", r=3, sw=3)
AY = SY + TH + 18
f.arrow(f"M{X0},{AY} H{col(9) + TW + 4}", GRAY, 1.6)
f.text(X0, AY + 20, "0 s", 15, GRAY)
tq = col(9) + TW + 10
f.line(tq, SY - 8, tq, AY + 4, RED, 2, "5,4")
f.text(tq - 128, AY + 20, "question time t<tspan dy=\"4\" font-size=\"0.7em\">q</tspan>", 15, RED, "bold")

# 左の縦の線: 映像を 2 つのモデルへ
BUS = 30
f.line(44, SY + TH / 2, BUS, SY + TH / 2, GRAY, 2)
f.line(BUS, SY + TH / 2, BUS, 384, GRAY, 2)
f.arrow(f"M{BUS},240 H42", GRAY, 2)
f.arrow(f"M{BUS},384 H42", GRAY, 2)

# --- 枝 1: 文章の記録（OneStreamer、変えない） ---
f.rect(44, 196, 172, 88, BLUE, BLUE_BG, r=10, sw=2)
f.text(130, 226, "VLM", 20, BLUE, "bold", "middle")
f.text(130, 248, "text-memory writer", 15, DARK, "normal", "middle")
f.text(130, 270, "sliding window", 15, GRAY, "normal", "middle")
plug(f, 190, 210, BLUE)
f.arrow("M216,240 H240", BLUE, 2.5)
MX, MY, MW, MH = 246, 184, 734, 112
f.rect(MX, MY, MW, MH, DARK, DARK, r=10, sw=1)
f.text(MX + 16, MY + 26, "Text memory", 17, "#ffffff", "bold")
f.text(MX + MW - 16, MY + 26, "timestamped sentences, kept to the end", 15, "#aab1c2", "normal", "end")
mem = [("0–83 s", "A lecturer explains a film in front of a whiteboard."),
       ("84–130 s", "A film scene is shown: two people talk, then a landscape."),
       ("131–204 s", "The lecturer continues the explanation. …")]
for j, (t, s) in enumerate(mem):
    yy = MY + 54 + j * 22
    f.text(MX + 16, yy, t, 14.5, "#f2c36b", "bold", family=MONO)
    f.text(MX + 128, yy, s, 15, "#e5e7eb")

# --- 枝 2: フレーム選択（新しく足す部分） ---
f.rect(24, 314, 968, H - 338, ORANGE, ORANGE_BG, r=12, sw=2, dash="7,5")
f.rect(884, 322, 98, 26, ORANGE, ORANGE, r=13, sw=0)
f.text(933, 341, "added", 15, "#ffffff", "bold", "middle")
f.rect(44, 340, 172, 88, ORANGE, "#ffffff", r=10, sw=2)
f.text(130, 370, "VLM", 20, ORANGE, "bold", "middle")
f.text(130, 392, "frame selector", 15, DARK, "normal", "middle")
f.text(130, 414, "zero-shot", 15, GRAY, "normal", "middle")
plug(f, 190, 354, ORANGE)
# 選ぶ基準（プロンプトで与える。ベンチマーク・タスクで変える）
f.rect(44, 452, 172, 126, ORANGE, "#fffaf3", r=10, sw=1.5, dash="5,4")
f.text(56, 476, "Criterion (prompt)", 15.5, ORANGE, "bold")
f.text(56, 500, "• shot changes", 15, DARK)
f.text(66, 519, "(StreamingBench)", 14.5, GRAY)
f.text(56, 543, "• action frames", 15, DARK)
f.text(66, 562, "(other tasks), …", 14.5, GRAY)
f.arrow("M130,452 V432", ORANGE, 2.5)

DY = 362  # 毎秒の判断（1 語）
f.text(X0, DY - 12, "one word per second", 15, GRAY, style="italic")
f.arrow(f"M216,{DY + 16} H240", ORANGE, 2.5)  # 選ぶ VLM → 毎秒の判断
for i in range(len(SHOTS)):
    first = i == 0
    if i in KEEP:
        f.rect(col(i), DY, TW, 32, ORANGE, "#ffffff" if first else ORANGE, r=6, sw=2)
        f.text(col(i) + TW / 2, DY + 21, "start" if first else "KEEP", 14, ORANGE if first else "#ffffff",
               "bold", "middle", F if first else MONO)
    else:
        f.rect(col(i), DY, TW, 32, LIGHT, "#ffffff", r=6, sw=1.5)
        f.text(col(i) + TW / 2, DY + 21, "SKIP", 14, GRAY, "normal", "middle", MONO)

# キーフレームの保管（見出しは下に置き、矢印と重ねない）
BX, BY, BW, BH = 246, 428, 734, 150
f.rect(BX, BY, BW, BH, ORANGE, "#ffffff", r=10, sw=2)
KY = BY + 16
for i in KEEP:
    f.arrow(f"M{col(i) + TW / 2},{DY + 34} V{KY - 4}", ORANGE, 2)
    thumb(f, col(i), KY, TW, TH, SHOTS[i])
    f.rect(col(i), KY, TW, TH, DARK, "none", r=2, sw=1)
    f.text(col(i) + TW / 2, KY + TH + 20, f"{TIMES[i]} s", 15, DARK, "normal", "middle")
f.line(BX + 12, BY + 104, BX + BW - 12, BY + 104, "#f3d3b0", 1.5)
f.text(BX + 16, BY + 132, "Frame bank", 17, ORANGE, "bold")
f.text(BX + BW - 16, BY + 132, "frames that meet the criterion, at source resolution", 15, GRAY, "normal", "end")

# ================= (b) 答える段階 =================
PX = 1016
f.rect(PX, 16, 368, H - 32, RED, "#ffffff", r=14, sw=2)
f.text(PX + 20, 50, "(b) Answering at t<tspan dy=\"4\" font-size=\"0.7em\">q</tspan>", 22, RED, "bold")

IX, IW = PX + 18, 332
f.rect(IX - 6, 68, IW + 12, 346, LIGHT, "#fafafa", r=10, sw=1.5)
f.text(IX + 4, 90, "Input", 16, GRAY, "bold")

# 質問
f.rect(IX, 100, IW, 80, RED, RED_BG, r=8, sw=2)
f.text(IX + 14, 125, "Question", 18, RED, "bold")
f.text(IX + 14, 149, "e.g., “How many film scenes have", 15, DARK, style="italic")
f.text(IX + 14, 168, "been inserted so far?”", 15, DARK, style="italic")

# 文章の記録（左の記録の箱と同じ高さで受ける）
f.rect(IX, 200, IW, 80, BLUE, BLUE_BG, r=8, sw=2)
f.text(IX + 14, 226, "Text memory", 18, BLUE, "bold")
f.text(IX + 14, 249, "all entries up to t<tspan dy=\"4\" font-size=\"0.7em\">q</tspan>", 15, DARK)
f.text(IX + 14, 269, "(unchanged)", 15, GRAY)
f.arrow(f"M{MX + MW},240 H{IX - 2}", BLUE, 2.5)

# キーフレーム
f.rect(IX, 300, IW, 98, ORANGE, ORANGE_BG, r=8, sw=2)
f.text(IX + 14, 327, "Selected frames", 18, ORANGE, "bold")
f.text(IX + 14, 351, "all frames kept up to t<tspan dy=\"4\" font-size=\"0.7em\">q</tspan>", 15, DARK)
f.text(IX + 14, 374, "replace the recent 16 frames", 15, GRAY)
f.arrow(f"M{BX + BW},{BY + 50} H1004 V349 H{IX - 2}", ORANGE, 2.5)
for yy in (196, 296):
    f.text(IX + IW / 2, yy, "+", 18, GRAY, "bold", "middle")

# 答えるモデルと答え
CX = IX + IW / 2
f.arrow(f"M{CX},416 V442", DARK, 2.5)
f.rect(IX + 46, 446, IW - 92, 58, DARK, DARK, r=10, sw=1)
f.text(CX, 473, "VLM", 20, "#ffffff", "bold", "middle")
f.text(CX, 494, "answerer", 15, "#aab1c2", "normal", "middle")
plug(f, IX + IW - 46 - 26, 456, "#ffffff")
f.arrow(f"M{CX},506 V530", DARK, 2.5)
f.rect(IX + 70, 534, IW - 140, 38, GREEN, GREEN, r=19, sw=0)
f.text(CX, 559, "Answer (option)", 17, "#ffffff", "bold", "middle")
f.text(CX, 594, "Other question types: recent 16 frames", 14.5, GRAY, "normal", "middle", style="italic")

f.save(Path(__file__).resolve().parent.parent / "method.svg")
print("wrote method.svg")
