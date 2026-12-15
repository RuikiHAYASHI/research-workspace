"""VLM で選ぶ形（s1）を x4 の 114 問で分析する（GPU なし）。

入力（--analysis-dir の下）:
  titles.txt         no → yes 230 回のフレームの字幕の作品名（AI が caption_sheets/ を見て書き起こした。字幕なしは "-"）
  rising_events.json no → yes 230 回の分類（注釈の始まりと比べた start / late / early / far。late の off > 1.5 は区間の中での 2 回目）
使い方:
  python analyze.py --repo /mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting \
      --answers outputs/2026-12-15_17-18-55_x4_vlm_s1/answers.jsonl --analysis-dir outputs/<日時>_x4_vlm_s1_analysis
出力: <analysis-dir>/rows.json（問ごと）と summary.txt
"""
from __future__ import annotations

import argparse
import collections
import json
import statistics
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--repo", type=Path, required=True)
ap.add_argument("--answers", required=True)
ap.add_argument("--analysis-dir", required=True)
ap.add_argument("--annotations", default="/mnt/HDD18TB/hayashi/data/_annotations/streamingbench_movie_insertions")
args = ap.parse_args()
sys.path.insert(0, str(args.repo))
from sbcount.answer import choose  # noqa: E402

D = args.repo / args.analysis_dir
events = json.load(open(D / "rising_events.json"))["x4"]
titles = [line.rstrip("\n").split(" ", 1)[1] for line in open(D / "titles.txt")]
assert len(events) == len(titles) == 230
info = {(e["video"], e["k"]): dict(e, title=titles[i], idx=i) for i, e in enumerate(events)}
answers = [json.loads(line) for line in open(args.repo / args.answers)]
called = [a for a in answers if a["vlm_called"]]


def ann_count(video, t):
    d = json.load(open(Path(args.annotations) / f"{video}.json"))
    return sum(1 for s in d["segments"] if s["start"] < t)


def nums(a):
    return sorted(int(v.rstrip(".")) for v in a["options"].values())


rows = []
for a in called:
    fr = [info[(a["video"], k)] for k in a["frame_seconds"]]
    names = [f["title"] if f["title"] != "-" else f"-{f['idx']}" for f in fr]  # 字幕なしは 1 枚ずつ別の作品として数える
    rows.append(dict(
        sample_id=a["sample_id"], video=a["video"], t=a["question_time"], answer=a["answer"], gt=a["gt_number"],
        vlm=a["chosen_number"], vlm_hit=a["hit"], mech_hit=a["mechanical_hit"],
        mech_same=int(a["mechanical_prediction"] == a["prediction"]),
        n=len(fr), distinct=len(set(names)), dup=len(fr) - len(set(names)), captioned=sum(f["title"] != "-" for f in fr),
        far=sum(f["cls"] == "far" for f in fr), inseg=sum(f["cls"] == "late" and (f["off"] or 0) > 1.5 for f in fr),
        ann=ann_count(a["video"], a["question_time"]), gt_rank=nums(a).index(a["gt_number"]) + 1,
        vlm_rank=nums(a).index(a["chosen_number"]) + 1, max_option=max(nums(a)),
        titles=names, options=a["options"],
    ))
json.dump(rows, open(D / "rows.json", "w"), ensure_ascii=False, indent=1)

out = []
p = out.append


def tab(name, L):
    p(f"{name}: 問 {len(L)}、VLM 正解 {sum(r['vlm_hit'] for r in L)}、機械的に正解 {sum(r['mech_hit'] for r in L)}")


def hit_by(count_fn):
    return sum(choose(count_fn(r), r["options"])["letter"] == r["answer"] for r in rows)


p(f"VLM を呼んだ問 {len(rows)}")
p("\n[1] VLM の選んだ選択肢と、いろいろな数え方に一番近い選択肢が一致した問の数")
for name, fn in [("no → yes の回数", lambda r: r["n"]), ("字幕の作品の数", lambda r: r["distinct"]),
                 ("回数 − 1", lambda r: max(0, r["n"] - 1))]:
    agree = sum(choose(fn(r), r["options"])["letter"] == choose(r["vlm"], r["options"])["letter"] for r in rows)
    p(f"  {name}: {agree}")
p(f"  VLM − 作品の数: {sorted(collections.Counter(r['vlm'] - r['distinct'] for r in rows).items())}")
p(f"  正解 − 作品の数: {sorted(collections.Counter(r['gt'] - r['distinct'] for r in rows).items())}")

p("\n[2] 同じ作品の重なりと枚数で分けた正答")
for lo, hi in [(1, 4), (5, 6), (7, 99)]:
    tab(f"  重なりなし・{lo}〜{hi} 枚", [r for r in rows if r["dup"] == 0 and lo <= r["n"] <= hi])
    tab(f"  重なりあり・{lo}〜{hi} 枚", [r for r in rows if r["dup"] > 0 and lo <= r["n"] <= hi])
clean = lambda r: r["dup"] == 0 and r["far"] == 0 and r["inseg"] == 0 and r["captioned"] == r["n"]  # noqa: E731
for name, L in [("きれいな問・4 枚まで", [r for r in rows if clean(r) and r["n"] <= 4]),
                ("きれいな問・5 枚以上", [r for r in rows if clean(r) and r["n"] >= 5])]:
    tab("  " + name, L)
    p(f"    回数 − VLM の平均 {statistics.mean(r['n'] - r['vlm'] for r in L):.2f}")

p("\n[3] 正解の選択肢の位置（小さい順に 1〜4）")
for k in range(1, 5):
    tab(f"  正解が {k} 番目", [r for r in rows if r["gt_rank"] == k])
p(f"  VLM が 4 番目を選んだ問 {sum(r['vlm_rank'] == 4 for r in rows)}")
for lo, hi in [(1, 4), (5, 99)]:
    for rel, f in [("回数 < 最大の選択肢", lambda r: r["n"] < r["max_option"]),
                   ("回数 = 最大の選択肢", lambda r: r["n"] == r["max_option"]),
                   ("回数 > 最大の選択肢", lambda r: r["n"] > r["max_option"])]:
        L = [r for r in rows if lo <= r["n"] <= hi and f(r)]
        if L:
            tab(f"  {lo}〜{hi} 枚・{rel}", L)

p("\n[4] 映画ではない差し込み・区間の中での 2 回目")
tab("  回数 = 正解", [r for r in rows if r["n"] == r["gt"]])
tab("  回数 > 正解", [r for r in rows if r["n"] > r["gt"]])
tab("  注釈の外の no → yes を含む", [r for r in rows if r["far"]])
tab("  区間の中での 2 回目を含む", [r for r in rows if r["inseg"]])
p(f"  回数 < 正解の問 {sum(r['n'] < r['gt'] for r in rows)}")

p("\n[5] 余計な no → yes を取り除けたとしたときの正答（114 問、機械的に一番近い選択肢）")
for name, fn in [("回数（今）", lambda r: r["n"]), ("回数 − 注釈の外", lambda r: r["n"] - r["far"]),
                 ("回数 − 区間の中の 2 回目", lambda r: r["n"] - r["inseg"]),
                 ("回数 − 両方", lambda r: r["n"] - r["far"] - r["inseg"]), ("注釈の回数", lambda r: r["ann"]),
                 ("字幕の作品の数", lambda r: r["distinct"])]:
    p(f"  {name}: {hit_by(fn)}")

(D / "summary.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
