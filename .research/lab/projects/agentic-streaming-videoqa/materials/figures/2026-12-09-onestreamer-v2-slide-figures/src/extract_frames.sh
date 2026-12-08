#!/usr/bin/env bash
# sample_75 から図に使うフレームを取り出す。出力先（git の追跡外に置く）を 1 つ目の引数で渡す。
# 使い方: bash extract_frames.sh <frames_dir> [幅（px、既定 320。フィルムはその 3/4）]
# SVG・PNG の図は既定の幅、pptx は 640 で作った
set -euo pipefail
V=/mnt/HDD18TB/hayashi/data/StreamingBench/videos/sample_75_real.mp4
O=${1:?frames_dir}
KW=${2:-320}
SW=$((KW * 3 / 4))
mkdir -p "$O/kept" "$O/recent" "$O/strip"
# v2（fsel-p1-10）が 271 秒の問までに残した 30 枚の時刻
for t in 0.75 21.75 23.75 26.75 28.75 50.75 52.75 53.75 56.75 169.75 173.75 178.75 183.75 186.75 189.75 190.75 \
         193.75 196.75 198.75 200.75 209.75 211.75 214.75 230.75 232.75 234.75 236.75 239.75 241.75 244.75; do
  ffmpeg -v error -y -ss "$t" -i "$V" -frames:v 1 -vf scale=$KW:-2 "$O/kept/$(printf %07.2f "$t").jpg"
done
# 直近 16 枚（255〜270 秒）
for t in $(seq 255 270); do
  ffmpeg -v error -y -ss "$t" -i "$V" -frames:v 1 -vf scale=$KW:-2 "$O/recent/$(printf %03d "$t").jpg"
done
# 上のフィルム（20 秒ごと、各区間の真ん中）
for t in $(seq 10 20 290); do
  ffmpeg -v error -y -ss "$t" -i "$V" -frames:v 1 -vf scale=$SW:-2 "$O/strip/$(printf %03d "$t").jpg"
done
