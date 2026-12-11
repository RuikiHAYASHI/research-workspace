"""OVO-Bench の OneStreamer-4B 再現（記憶あり）のサブタスク別正答率を、
12/19 発表スライド 7 枚目の StreamingBench のグラフと同じ書式で描く。

出力: PowerPoint のグラフ 1 枚のスライド（.pptx）と、確認用の PNG、数値の CSV。

uvx --with python-pptx --with matplotlib python src/build_chart.py <judge_outputs/OneStreamer-4B/ovobench> <出力フォルダ>
"""
import csv
import json
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_TICK_MARK
from pptx.util import Emu, Pt

JUDGE = Path(sys.argv[1])
OUT = Path(sys.argv[2])
RUNS = {  # 区分ごとに別の run で回している（再現ログ §8.1）
    "real_time_visual_perception": "recon-rt-full",
    "backward_tracking": "recon-bwd2-full",
    "forward_active_responding": "recon-fwd-full",
}
PROFILE = "memory"  # 記憶あり（OneStreamer の既定）

# 上から順に並べる。Real-Time → Backward → Forward
ROWS = [
    ("real_time_visual_perception", "OCR", "文字理解"),
    ("real_time_visual_perception", "ACR", "行動認識"),
    ("real_time_visual_perception", "ATR", "属性認識"),
    ("real_time_visual_perception", "STU", "空間理解"),
    ("real_time_visual_perception", "FPD", "将来予測"),
    ("real_time_visual_perception", "OJR", "物体認識"),
    ("backward_tracking", "EPM", "出来事の記憶"),
    ("backward_tracking", "ASI", "動作の順序"),
    ("backward_tracking", "HLD", "幻覚検出"),
    ("forward_active_responding", "REC", "Counting"),
    ("forward_active_responding", "SSR", "手順の認識"),
    ("forward_active_responding", "CRR", "手がかりの出現"),
]
HIGHLIGHT = "REC"

# 7 枚目のグラフ（ppt/charts/chart2.xml）の値
BAR, BAR_HI = "8EBAD3", "2D4F9D"
INK, TICK, AXIS, GRID = "25272A", "4B5360", "B5BFCA", "DFE6EB"


def load():
    acc, n = {}, {}
    for task, run in RUNS.items():
        m = json.loads((JUDGE / run / PROFILE / "ovobench" / "metrics.json").read_text())["metrics"][0]
        acc.update(m["task_subtask_accuracy"][task])
    return [(code, label, round(acc[code] * 100, 2)) for _, code, label in ROWS]


def set_line(el, color):
    ln = el.format.line
    ln.color.rgb = RGBColor.from_string(color)
    ln.width = Emu(9525)


def font(f, size, color, bold=False):
    f.size = Pt(size)
    f.bold = bold
    f.name = "Arial"
    f.color.rgb = RGBColor.from_string(color)


def build_pptx(rows, path):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    rev = rows[::-1]  # 横棒は下から並ぶので逆順で渡す
    cd = CategoryChartData(number_format="0.00")
    cd.categories = [label for _, label, _ in rev]
    cd.add_series("OneStreamer再現（記憶あり）", [v for _, _, v in rev])
    # 7 枚目と同じ横位置・幅。12 本あるので高さだけ伸ばす
    gf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Emu(6121728), Emu(1139825),
                                Emu(5814950), Emu(5300000), cd)
    gf.name = "OVO-Bench タスク別正答率"
    ch = gf.chart
    ch.has_legend = False
    ch.has_title = True
    tf = ch.chart_title.text_frame
    tf.text = "タスク別正答率（%）"
    font(tf.paragraphs[0].runs[0].font, 24, INK, bold=True)

    plot = ch.plots[0]
    plot.gap_width = 70
    ser = plot.series[0]
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = RGBColor.from_string(BAR)
    hi = [i for i, (c, _, _) in enumerate(rev) if c == HIGHLIGHT][0]
    pt = ser.points[hi]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = RGBColor.from_string(BAR_HI)

    va = ch.value_axis
    va.minimum_scale, va.maximum_scale, va.major_unit = 0, 100, 20
    va.has_major_gridlines = True
    set_line(va.major_gridlines, GRID)
    set_line(va, AXIS)
    va.major_tick_mark = va.minor_tick_mark = XL_TICK_MARK.NONE
    va.tick_labels.number_format = "0.00"
    va.tick_labels.number_format_is_linked = False
    font(va.tick_labels.font, 15, TICK)

    ca = ch.category_axis
    set_line(ca, AXIS)
    ca.major_tick_mark = ca.minor_tick_mark = XL_TICK_MARK.NONE
    font(ca.tick_labels.font, 15, INK)

    # 7 枚目と同じく、グラフ全体の背景を白・枠線なしにし、系列の色を点ごとに変えない
    C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
    cs = ch._chartSpace
    rc = etree.Element(C + "roundedCorners", val="0")
    cs.insert(1, rc)  # date1904 の直後
    bar = cs.find(f".//{C}barChart")
    bar.find(C + "grouping").addnext(etree.Element(C + "varyColors", val="0"))
    sp = etree.fromstring(
        '<c:spPr xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:ln><a:noFill/></a:ln></c:spPr>')
    cs.find(C + "chart").addnext(sp)
    prs.save(path)


def build_png(rows, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager as fm

    jp = [f.fname for f in fm.fontManager.ttflist if "Noto Sans CJK JP" in f.name]
    if jp:
        plt.rcParams["font.family"] = fm.FontProperties(fname=jp[0]).get_name()
    fig, ax = plt.subplots(figsize=(6.4, 6.0), dpi=200)
    rev = rows[::-1]
    y = range(len(rev))
    colors = ["#" + (BAR_HI if c == HIGHLIGHT else BAR) for c, _, _ in rev]
    ax.barh(list(y), [v for _, _, v in rev], height=1 / 1.7, color=colors, zorder=2)
    ax.set_yticks(list(y), [l for _, l, _ in rev], fontsize=13, color="#" + INK)
    ax.set_xlim(0, 100)
    ax.set_xticks(range(0, 101, 20), [f"{x:.2f}" for x in range(0, 101, 20)], fontsize=12, color="#" + TICK)
    ax.grid(axis="x", color="#" + GRID, lw=0.8, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#" + AXIS)
    ax.tick_params(length=0)
    ax.set_ylim(-0.6, len(rev) - 0.4)
    ax.set_title("タスク別正答率（%）", fontsize=20, fontweight="bold", color="#" + INK, pad=12)
    fig.tight_layout()
    fig.savefig(path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = load()
    with open(OUT / "ovobench_subtask_accuracy.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["subtask", "label", "accuracy"])
        w.writerows(rows)
    build_pptx(rows, OUT / "ovobench_subtask_accuracy.pptx")
    build_png(rows, OUT / "ovobench_subtask_accuracy.png")
    for r in rows:
        print(*r)


if __name__ == "__main__":
    main()
