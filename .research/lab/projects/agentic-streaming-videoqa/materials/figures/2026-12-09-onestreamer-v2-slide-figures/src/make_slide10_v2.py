"""10 枚目の 2 版（2026-12-09、林が作り直した 10 枚目をもとに描き直す）。

林の版（スクリーンショットから位置を測った）に、次を足す。桃色の枠は、下の列の 14 枚目（質問の時刻をまたぐ）が
はみ出さないように右へ 38 px 広げた（上の VLM の帯も同じだけ広げた）。VLM の文字は矢印と重ならないよう 7・8 本目の矢印のあいだに置いた:
- 入力動画の各フレーム（質問より前の 14 枚）から下への矢印と、その下のフレームの列。
  残すフレームはそのままの画像、捨てるフレームは「捨てるマーク」をかぶせる。林が自分でマークをかぶせるので、
  ここでは左から 1 枚目だけにマークを付け、ほかはそのままの画像にする
- 下の VLM に質問を入れ、回答を出す形

座標は make_figs.py の 10 枚目と同じ（幅 1600 px の図、1 px = 0.020625 cm）。
フィルムは前の版と同じ位置なので、pptx の図形をコピーして林のスライドに貼ると位置が合う。

python3 make_slide10_v2.py svg <frames_dir> <out_dir>
uvx --with python-pptx python make_slide10_v2.py pptx <発表スライド.pptx> <frames_dir> <out.pptx>
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_figs as mf  # noqa: E402
from make_figs import DARK, GRAY, GREEN, GREEN_BG, MAG, MAG_BG, RED, BLUEGRAY  # noqa: E402

X0, X1, TMAX = 150, 1420, 300        # フィルム（make_figs の overview と同じ）
SX = (X1 - X0) / TMAX
FILM_Y = 46
THUMB_W, THUMB_H = 20 * SX - 3, 74
N_FRAMES = 14                        # 質問（271 秒）より前のフレーム（t = 0, 20, …, 260 の区間）
OUT_Y = 266                          # 下のフレームの列の上端
DISCARD = {0}                        # 捨てるマークを付けるフレーム（左から 0 始まり）


def thumb_x(i):
    return X0 + i * 20 * SX + 1.5


def discard_mark(f, x, y, w, h):
    """捨てるマーク: 白く薄めて赤い × を重ねる（コピーしてほかのフレームにかぶせられるように 1 つのグループ）"""
    with f.group("捨てるマーク"):
        f.r(x, y, w, h, fill="#ffffff", rx=0, op=0.6)
        m = 14
        f.l(x + m, y + m, x + w - m, y + h - m, RED, 6)
        f.l(x + w - m, y + m, x + m, y + h - m, RED, 6)


def slide10_v2(make=mf.Fig):
    W, H = 1600, 800
    f = make(W, H)
    # ---- 林の版にあるもの（位置はスクリーンショットから測った）----
    f.r(139, 25, 1206, 378, fill=MAG_BG, stroke=MAG, sw=2.4, rx=26)
    f.t(51, 100, "入力動画", 21, DARK, "bold")
    with f.group("入力動画のフィルム"):
        mf.filmstrip(f, X0, FILM_Y, X1, TMAX)
    f.l(149, 161, 1430, 161, GRAY, 1.6, arrow=True)
    f.t(1442, 165, "時間", 15, GRAY)
    f.t(1297, 22, "質問", 15, RED, "bold", "middle")
    f.r(155.5, 175, 1174, 60, fill=GREEN_BG, stroke=GREEN, sw=2.4, rx=10)
    f.t(742.5, 215, "VLM", 29, GREEN, "bold", "middle")   # 7・8 本目の矢印のあいだ
    f.t(742, 381, "【提案手法】タスク別フレーム選択", 22, MAG, "bold", "middle")

    # ---- 足すもの: 各フレームからの矢印と、下のフレームの列 ----
    with f.group("フレームごとの矢印"):
        for i in range(N_FRAMES):
            cx = thumb_x(i) + THUMB_W / 2
            f.l(cx, FILM_Y + THUMB_H + 30, cx, OUT_Y - 4, MAG, 2.4, arrow=True)
    with f.group("選んだあとのフレーム"):
        for i in range(N_FRAMES):
            x = thumb_x(i)
            f.img(x, OUT_Y, THUMB_W, THUMB_H, mf.FR / "strip" / f"{i*20+10:03d}.jpg")
    for i in sorted(DISCARD):
        discard_mark(f, thumb_x(i), OUT_Y, THUMB_W, THUMB_H)

    # ---- 下: 画像列・テキストメモリ・質問を VLM に入れ、回答を出す ----
    vx, vy, vw, vh = 693, 461, 114, 65
    f.p(f"M748.4,403.3 V{vy-3}", MAG, 3, arrow=True)
    f.t(765, 449, "画像列", 18, MAG, "bold")
    with f.group("テキストメモリ"):
        f.r(318, 461, 296, 65, fill="#ffffff", stroke=BLUEGRAY, sw=2.4, rx=10)
        f.ic_doc(338, 472, 42, GREEN)
        f.t(389, 503, "テキストメモリ", 27, DARK, "bold")
    f.l(614, 493.5, vx - 3, 493.5, MAG, 3, arrow=True)
    f.r(vx, vy, vw, vh, fill=GREEN_BG, stroke=GREEN, sw=2.6, rx=10)
    f.t(vx + vw / 2, 505, "VLM", 29, GREEN, "bold", "middle")
    # 質問（右から）
    qx, qy, qw, qh = 900, 438, 400, 112
    with f.group("質問"):
        f.r(qx, qy, qw, qh, fill="#ffffff", stroke=RED, sw=2.4, rx=12)
        f.t(qx + 18, qy + 28, "質問（271 秒）", 16, RED, "bold")
        f.t(qx + 18, qy + 56, "この人の解説中に、映画の場面は", 17)
        f.t(qx + 18, qy + 80, "これまでに何回差し込まれた？", 17)
        f.t(qx + 18, qy + 102, "A. 4　B. 5　C. 3　D. 2", 14, GRAY)
    f.l(qx, 493.5, vx + vw + 3, 493.5, RED, 3, arrow=True)
    # 回答（下へ）
    ax, ay, aw, ah = 640, 600, 220, 70
    f.l(vx + vw / 2, vy + vh, vx + vw / 2, ay - 3, DARK, 3, arrow=True)
    with f.group("回答"):
        f.r(ax, ay, aw, ah, fill="#ffffff", stroke=DARK, sw=2.4, rx=12)
        f.t(ax + 16, ay + 26, "回答", 15, GRAY, "bold")
        f.t(ax + 16, ay + 56, "B. 5 回です！", 22, DARK, "bold")
    f.save("slide10_v2.svg")


def main():
    mode = sys.argv[1]
    if mode == "svg":
        mf.FR, mf.OUT = Path(sys.argv[2]), Path(sys.argv[3])
        mf.OUT.mkdir(parents=True, exist_ok=True)
        slide10_v2()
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
        slide10_v2(lambda W, H: mp.PptxFig(slide, ox, mp.TOP[10], k))
        prs.save(str(out))
        print("saved", out)
    else:
        raise SystemExit("svg か pptx")


if __name__ == "__main__":
    main()
