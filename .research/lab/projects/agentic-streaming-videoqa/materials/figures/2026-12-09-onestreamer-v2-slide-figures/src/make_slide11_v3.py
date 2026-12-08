"""11 枚目の 3 版（2026-12-09）。10 枚目の 3 版と同じ部品（フィルム・VLM の帯・フレームごとの矢印・
下のフレームの列・捨てるマーク・質問の破線）で、Counting とそれ以外の違いを上下 2 段で並べる。

- 上（桃色）: 回数を聞く質問（Counting）。10 枚目と同じく、VLM が 1 秒ごとに選び、捨てるフレームにマーク
  （10 枚目と同じ左から 1・2・5・6・7・8・14 枚目。説明用で、実際の選択の結果ではない）
- 下（灰色）: それ以外の質問。VLM は使わず、質問の直前 16 秒だけを残す（OneStreamer と同じ）。
  フィルムの 1 枚は 20 秒ぶんなので、直前 16 秒は最後の 1 枚（14 枚目）で表し、ほかはすべて捨てる。模式図

python3 make_slide11_v3.py svg <frames_dir> <out_dir>
uvx --with python-pptx python make_slide11_v3.py pptx <発表スライド.pptx> <frames_dir> <out.pptx>
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_figs as mf  # noqa: E402
from make_figs import DARK, GRAY, GREEN, GREEN_BG, MAG, MAG_BG, RED, BLUEGRAY  # noqa: E402
from make_slide10_v2 import X0, X1, TMAX, THUMB_W, THUMB_H, N_FRAMES, thumb_x  # noqa: E402
from make_slide10_v3 import TRASH, Q_X, trash  # noqa: E402

PANEL_X, PANEL_W, PANEL_H = 8, 1488, 376
GRAY_BG, GRAY_BAR = "#f5f6f8", "#eceff3"
RECENT_KEEP = {N_FRAMES - 1}      # それ以外の質問で残すフレーム（直前 16 秒 → 最後の 1 枚）


def panel(f, top, *, title, title_color, fill, stroke, bar_text, bar_fill, bar_stroke, bar_color, discard, bottom,
          bottom_color, group):
    """1 段ぶん。top は段の上端"""
    film_y = top + 50
    bar_y = film_y + 122
    out_y = film_y + 200
    f.r(PANEL_X, top, PANEL_W, PANEL_H, fill=fill, stroke=stroke, sw=2.4, rx=22)
    f.t(PANEL_X + 22, top + 32, title, 22, title_color, "bold")
    f.t(30, film_y + 60, "入力動画", 19, DARK, "bold")
    with f.group(f"{group} 入力動画のフィルム"):
        mf.filmstrip(f, X0, film_y, X1, TMAX)
    f.l(149, film_y + 115, 1430, film_y + 115, GRAY, 1.6, arrow=True)
    f.t(1442, film_y + 119, "時間", 15, GRAY)
    # 質問の時刻（10 枚目と同じ x）
    f.l(Q_X, film_y - 6, Q_X, out_y + THUMB_H + 8, RED, 2.4, dash="7,5")
    f.t(Q_X, film_y - 12, "質問", 16, RED, "bold", "middle")
    # フレームごとの矢印は真ん中の帯の下をくぐらせる（帯の文字と重ねない）
    with f.group(f"{group} フレームごとの矢印"):
        for i in range(N_FRAMES):
            cx = thumb_x(i) + THUMB_W / 2
            f.l(cx, film_y + 104, cx, out_y - 4, MAG if group == "Counting" else GRAY, 2.4, arrow=True)
    f.r(155.5, bar_y, 1174, 50, fill=bar_fill, stroke=bar_stroke, sw=2.4, rx=10)
    f.t(742.5, bar_y + 35, bar_text, 24, bar_color, "bold", "middle")
    with f.group(f"{group} 選んだあとのフレーム"):
        for i in range(N_FRAMES):
            f.img(thumb_x(i), out_y, THUMB_W, THUMB_H, mf.FR / "strip" / f"{i*20+10:03d}.jpg")
    for i in sorted(discard):
        trash(f, thumb_x(i), out_y, THUMB_W, THUMB_H)
    f.t(742, top + PANEL_H - 16, bottom, 22, bottom_color, "bold", "middle")


def slide11_v3(make=mf.Fig):
    W, H = 1600, 790
    f = make(W, H)
    panel(f, 6, title="回数を聞く質問（Counting）のとき", title_color=MAG, fill=MAG_BG, stroke=MAG,
          bar_text="VLM（場面が切り替わったフレームを残す）", bar_fill=GREEN_BG, bar_stroke=GREEN, bar_color=GREEN,
          discard=TRASH, bottom="【提案手法】残ったフレームをすべて回答の VLM へ", bottom_color=MAG, group="Counting")
    panel(f, 398, title="それ以外の質問のとき", title_color=DARK, fill=GRAY_BG, stroke=BLUEGRAY,
          bar_text="VLM は使わず、質問の直前 16 秒だけを残す", bar_fill=GRAY_BAR, bar_stroke=BLUEGRAY, bar_color=DARK,
          discard=set(range(N_FRAMES)) - RECENT_KEEP, bottom="直前 16 枚を回答の VLM へ（OneStreamer と同じ）",
          bottom_color=DARK, group="それ以外")
    f.save("slide11_v3.svg")


def main():
    mode = sys.argv[1]
    if mode == "svg":
        mf.FR, mf.OUT = Path(sys.argv[2]), Path(sys.argv[3])
        mf.OUT.mkdir(parents=True, exist_ok=True)
        slide11_v3()
    elif mode == "pptx":
        import make_pptx as mp
        from pptx import Presentation
        deck, frames, out = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
        mf.FR = frames
        prs = Presentation(str(deck))
        mp.keep_only(prs, {11})
        k = mp.FIG_WIDTH / 1600
        ox = (prs.slide_width - mp.FIG_WIDTH) / 2
        slide = prs.slides[0]
        mp.clear_but_title(slide)
        slide11_v3(lambda W, H: mp.PptxFig(slide, ox, mp.TOP[11], k))
        prs.save(str(out))
        print("saved", out)
    else:
        raise SystemExit("svg か pptx")


if __name__ == "__main__":
    main()
