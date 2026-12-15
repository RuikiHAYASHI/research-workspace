"""s3（8B）で機械的に選ぶ形に負けた問の、VLM に渡したフレームを動画ごとに 1 枚の画像に並べる（GPU なし）。

使い方:
  python make_sheets.py --repo /mnt/HDD18TB/hayashi/2026_12_hayashi_streamingbench_counting \
      --rows outputs/2026-12-15_19-26-50_x4_vlm_s3_8b_analysis/rows.json \
      --answers outputs/2026-12-15_19-19-59_x4_vlm_s3_8b/answers.jsonl \
      --events-dir outputs/2026-12-15_18-02-26_x4_vlm_s1_analysis --out outputs/<日時>_x4_vlm_s3_8b_losses
出力: <out>/<video>.jpg（動画ごと）と index.txt（問ごとに、何枚目までを渡したか）
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
for a in ("--repo", "--rows", "--answers", "--events-dir", "--out"):
    ap.add_argument(a, required=True)
args = ap.parse_args()
repo = Path(args.repo)
sys.path.insert(0, str(repo))
sys.path.insert(0, str(repo / "scripts"))
from common import load_paths, movie_questions  # noqa: E402
from sbcount.frames import iter_frames  # noqa: E402
from sbcount.questions import video_path  # noqa: E402

E = repo / args.events_dir
events = json.load(open(E / "rising_events.json"))["x4"]
titles = [line.rstrip("\n").split(" ", 1)[1] for line in open(E / "titles.txt")]
info = {(e["video"], e["k"]): dict(e, title=titles[i]) for i, e in enumerate(events)}
answers = {a["sample_id"]: a for a in map(json.loads, open(repo / args.answers))}
rows = json.load(open(repo / args.rows))
losses = [r for r in rows if r["mech_hit"] and not r["vlm_hit"]]
out = repo / args.out
out.mkdir(parents=True)
paths = load_paths()
video_dir = paths.get("video_dir")
qrow = {q["sample_id"]: q for qs in movie_questions(paths).values() for q in qs}
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
W, H, C = 640, 360, 3

index = []
by_video: dict[str, list[dict]] = {}
for r in losses:
    by_video.setdefault(r["video"], []).append(r)
for video, rs in sorted(by_video.items()):
    secs = sorted({k for r in rs for k in answers[r["sample_id"]]["frame_seconds"]})
    for r in rs:
        a = answers[r["sample_id"]]
        index.append(f"{r['sample_id']} {video} t={a['question_time']} 渡した枚数={len(a['frame_seconds'])}（F1〜F{len(a['frame_seconds'])}）"
                     f" 正解={r['gt']} VLM={r['vlm']} 作品の数={r['distinct']} 選択肢={sorted(int(v.rstrip('.')) for v in r['options'].values())}")
    imgs = [img for _, _, img in iter_frames(video_path(qrow[rs[0]["sample_id"]], video_dir), secs)]
    rows_n = (len(imgs) + C - 1) // C
    sheet = Image.new("RGB", (W * C, (H + 34) * rows_n), "white")
    d = ImageDraw.Draw(sheet)
    for i, (k, img) in enumerate(zip(secs, imgs)):
        x, y = (i % C) * W, (i // C) * (H + 34)
        sheet.paste(img.convert("RGB").resize((W, H)), (x, y + 34))
        e = info[(video, k)]
        far = " NOT-IN-ANN" if e["cls"] == "far" else (" 2nd-in-seg" if e["cls"] == "late" and (e["off"] or 0) > 1.5 else "")
        d.text((x + 6, y + 5), f"F{i + 1}  {k}s  {e['title']}{far}", fill="black", font=font)
    sheet.save(out / f"{video}.jpg", quality=85)
(out / "index.txt").write_text("\n".join(index) + "\n")
print("\n".join(index))
