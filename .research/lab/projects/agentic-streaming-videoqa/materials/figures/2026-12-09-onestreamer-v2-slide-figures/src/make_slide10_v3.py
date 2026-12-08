"""10 枚目の 3 版（2026-12-09）。林が 2 版をもとに直した 10 枚目の、下（答える段階）の配置を整える。

上半分は林の版（スクリーンショットから測った）のまま:
- 桃色の枠・上の VLM の帯・フィルム・下のフレームの列は 2 版と同じ位置
- 捨てるマークは林のゴミ箱のマーク（左から 1・2・5・6・7・8・14 枚目）
- 質問の赤い破線は x = 1334（下の列の 14 枚目の右端）、枠の上から

下（答える段階）を、桃色の枠の中心（x = 742）を軸に左右対称に並べ直した:
- 画像列は枠の下の中心からまっすぐ VLM へ
- テキストメモリ（左）と質問（右）を同じ大きさの箱にし、VLM からの距離をそろえる
- 質問の破線は、質問の時刻から下りて右から質問の箱へ入る
- 回答は VLM の真下。上下の矢印の長さをそろえる

python3 make_slide10_v3.py svg <frames_dir> <out_dir>
uvx --with python-pptx python make_slide10_v3.py pptx <発表スライド.pptx> <frames_dir> <out.pptx> [位置の一覧.md]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_figs as mf  # noqa: E402
from make_figs import DARK, GRAY, GREEN, GREEN_BG, MAG, MAG_BG, RED, BLUEGRAY  # noqa: E402
from make_slide10_v2 import X0, X1, TMAX, FILM_Y, THUMB_W, THUMB_H, N_FRAMES, OUT_Y, thumb_x  # noqa: E402

TRASH = {0, 1, 4, 5, 6, 7, 13}   # 林の版でゴミ箱のマークを付けたフレーム（左から 0 始まり）
WASH = 0.6                        # 捨てるフレームにかぶせる白い四角の不透明度（PowerPoint の透過性 40%）
CX = 742                          # 桃色の枠（139〜1345）の中心
Q_X = 1334                        # 質問の破線

# 下の配置（図の px）。位置の一覧にも使う
BOX_W, BOX_H, GAP = 268, 66, 84
ROW_Y = 474
VLM_W = 116
ANS_W, ANS_H = 220, 66
ARROW = ROW_Y - 403               # 枠の下端 → VLM と、VLM → 回答の矢印の長さ

LAYOUT = {
    "VLM（答える）": (CX - VLM_W / 2, ROW_Y, VLM_W, BOX_H),
    "テキストメモリの箱": (CX - VLM_W / 2 - GAP - BOX_W, ROW_Y, BOX_W, BOX_H),
    "質問の箱": (CX + VLM_W / 2 + GAP, ROW_Y, BOX_W, BOX_H),
    "回答の箱": (CX - ANS_W / 2, ROW_Y + BOX_H + ARROW, ANS_W, ANS_H),
}


def trash(f, x, y, w, h):
    """捨てるマーク: 白い四角（不透明度 WASH）で画像を薄くし、その上に黒いゴミ箱。
    林のスライドではゴミ箱にアイコンを使っているので、ここでは近い形を図形で描く"""
    with f.group("捨てるマーク"):
        f.r(x, y, w, h, fill="#ffffff", rx=0, op=WASH)                                      # 白い四角で画像を薄くする
        cx = x + w / 2
        f.r(cx - w * 0.09, y + h * 0.10, w * 0.18, h * 0.10, stroke=DARK, sw=3.2, rx=2)       # 取っ手
        f.r(cx - w * 0.30, y + h * 0.19, w * 0.60, h * 0.09, fill=DARK, rx=2)                  # ふた
        f.r(cx - w * 0.23, y + h * 0.32, w * 0.46, h * 0.58, fill=DARK, rx=3)                  # 本体
        for i in (-1, 0, 1):
            sx = cx + i * w * 0.115
            f.r(sx - w * 0.025, y + h * 0.40, w * 0.05, h * 0.42, fill="#ffffff", rx=1)       # 本体の縦の溝


def ic_question(f, x, y, s):
    """? の丸（黒）"""
    with f.group("アイコン 質問"):
        f.circle(x + s / 2, y + s / 2, s / 2, DARK)
        f.t(x + s / 2, y + s * 0.80, "?", s * 0.82, "#ffffff", "bold", "middle")


def slide10_v3(make=mf.Fig):
    W, H = 1600, 800
    f = make(W, H)
    # ---- 上半分（林の版のまま）----
    f.r(139, 25, 1206, 378, fill=MAG_BG, stroke=MAG, sw=2.4, rx=26)
    f.t(12, 101, "入力動画", 28, DARK, "bold")
    with f.group("入力動画のフィルム"):
        mf.filmstrip(f, X0, FILM_Y, X1, TMAX)
    f.l(149, 161, 1430, 161, GRAY, 1.6, arrow=True)
    f.t(1442, 165, "時間", 15, GRAY)
    f.r(155.5, 175, 1174, 60, fill=GREEN_BG, stroke=GREEN, sw=2.4, rx=10)
    f.t(742.5, 215, "VLM", 29, GREEN, "bold", "middle")
    with f.group("フレームごとの矢印"):
        for i in range(N_FRAMES):
            cx = thumb_x(i) + THUMB_W / 2
            f.l(cx, FILM_Y + THUMB_H + 30, cx, OUT_Y - 4, MAG, 2.4, arrow=True)
    with f.group("選んだあとのフレーム"):
        for i in range(N_FRAMES):
            f.img(thumb_x(i), OUT_Y, THUMB_W, THUMB_H, mf.FR / "strip" / f"{i*20+10:03d}.jpg")
    for i in sorted(TRASH):
        trash(f, thumb_x(i), OUT_Y, THUMB_W, THUMB_H)
    f.t(CX, 384, "【提案手法】タスク別フレーム選択", 29, MAG, "bold", "middle")

    # ---- 下（答える段階）: 枠の中心を軸に左右対称 ----
    vx, vy, vw, vh = LAYOUT["VLM（答える）"]
    tx, ty, tw, th = LAYOUT["テキストメモリの箱"]
    qx, qy, qw, qh = LAYOUT["質問の箱"]
    ax, ay, aw, ah = LAYOUT["回答の箱"]
    mid = vy + vh / 2
    # 画像列
    f.l(CX, 403, CX, vy - 3, MAG, 3, arrow=True)
    f.t(CX + 14, 403 + ARROW / 2 + 9, "画像列", 24, MAG, "bold")
    # テキストメモリ
    with f.group("テキストメモリ"):
        f.r(tx, ty, tw, th, fill="#ffffff", stroke=BLUEGRAY, sw=2.4, rx=10)
        f.ic_doc(tx + 22, ty + 13, 40, DARK)
        f.t(tx + 72, mid + 9, "テキストメモリ", 25, DARK, "bold")
    f.l(tx + tw, mid, vx - 3, mid, MAG, 3, arrow=True)
    # VLM
    f.r(vx, vy, vw, vh, fill=GREEN_BG, stroke=GREEN, sw=2.6, rx=10)
    f.t(vx + vw / 2, mid + 10, "VLM", 29, GREEN, "bold", "middle")
    # 質問（中身は箱の中で中央に）
    with f.group("質問"):
        f.r(qx, qy, qw, qh, fill="#ffffff", stroke=RED, sw=2.4, rx=10)
        ic_question(f, qx + qw / 2 - 58, qy + 13, 40)
        f.t(qx + qw / 2 - 8, mid + 9, "質問", 25, DARK, "bold")
    f.l(qx, mid, vx + vw + 3, mid, RED, 3, arrow=True)
    # 質問の時刻から下りる破線（右から質問の箱へ）
    f.p(f"M{Q_X},37 V{mid} H{qx + qw + 3}", RED, 2.4, arrow=True, dash="7,5")
    # 回答
    f.l(CX, vy + vh, CX, ay - 3, DARK, 3, arrow=True)
    f.r(ax, ay, aw, ah, fill="#ffffff", stroke=DARK, sw=2.4, rx=12)
    f.t(CX, ay + ah / 2 + 10, "回答", 27, DARK, "bold", "middle")
    f.save("slide10_v3.svg")


def layout_table(ox_cm, top_cm, k_cm):
    rows = ["| 図形 | 左（cm） | 上（cm） | 幅（cm） | 高さ（cm） |", "|---|---|---|---|---|"]
    for name, (x, y, w, h) in LAYOUT.items():
        rows.append(f"| {name} | {ox_cm + x * k_cm:.2f} | {top_cm + y * k_cm:.2f} | {w * k_cm:.2f} | {h * k_cm:.2f} |")
    return "\n".join(rows)


def main():
    mode = sys.argv[1]
    if mode == "svg":
        mf.FR, mf.OUT = Path(sys.argv[2]), Path(sys.argv[3])
        mf.OUT.mkdir(parents=True, exist_ok=True)
        slide10_v3()
    elif mode == "pptx":
        import make_pptx as mp
        from pptx import Presentation
        deck, frames, out = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
        mf.FR = frames
        prs = Presentation(str(deck))
        mp.keep_only(prs, {10})
        k = mp.FIG_WIDTH / 1600
        ox = (prs.slide_width - mp.FIG_WIDTH) / 2
        slide = prs.slides[0]
        mp.clear_but_title(slide)
        slide10_v3(lambda W, H: mp.PptxFig(slide, ox, mp.TOP[10], k))
        prs.save(str(out))
        print("saved", out)
        if len(sys.argv) > 5:
            Path(sys.argv[5]).write_text(layout_table(ox / 360000, mp.TOP[10] / 360000, k / 360000) + "\n", encoding="utf-8")
    else:
        raise SystemExit("svg か pptx")


if __name__ == "__main__":
    main()
