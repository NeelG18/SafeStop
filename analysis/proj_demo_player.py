"""Build a presentation demo: a trial video plays while frozen v3's readings and verdicts appear in sync.

Usage (from the Project folder):
    uv run --project ../UpdatedInClassData python proj_demo_player.py "11-19 trial 2.csv"
    uv run --project ../UpdatedInClassData python proj_demo_player.py "11-16 trial 1.csv" \
        --video "Videos/11-16 trial 1.MOV" --offset 7.9
With --video the page loads that video automatically (by relative path, so keep the folders
together) and starts with the given offset (sensor time - video time, in seconds).

Writes demo/<trial>_demo.html. Open it in a browser, choose the trial's video file, and line up the
sync wave. All predictions come from the CSV through the frozen v3 detector (run unchanged); the
video is only played alongside and never analysed or uploaded anywhere.
"""
import argparse
import contextlib
import hashlib
import os
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
FROZEN = HERE / "proj_stop_detection_v3_FROZEN_2026-11-26.py"
OUT_DIR = HERE / "demo"
# official v3 split (proj_frozen_settings_v3.md)
DEV = {"perpendicular stop(in).csv", "perpendicular go(in).csv", "perpendicular go return stop(in).csv",
       "road trial 5 stop sign.csv", "road trial 6 stop sign.csv", "road trial 9 stop sign.csv",
       "road trial 10 stop sign.csv", "11-16 trial 1.csv", "11-16 trial 2.csv"}
TEST = {"11-19 trial 1.csv", "11-19 trial 2.csv", "11-19 trial 3.csv", "road trial 4 sidewalk.csv",
        "road trial 7 stop sign.csv", "road trial 8 stop sign.csv"}

ap = argparse.ArgumentParser()
ap.add_argument("csv")
ap.add_argument("--video", help="video file to load automatically")
ap.add_argument("--offset", type=float, help="sensor time - video time (s)")
args = ap.parse_args()
csv = Path(args.csv)
if not csv.is_absolute():
    csv = HERE / csv

# run the frozen detector exactly as-is; exec keeps its variables even when it exits early
g = {"__name__": "__main__", "__file__": str(FROZEN)}
sys.argv = [str(FROZEN), str(csv)]
with contextlib.redirect_stdout(io.StringIO()):
    try:
        exec(compile(FROZEN.read_text(), str(FROZEN), "exec"), g)
    except SystemExit:
        pass

df, dt = g["df"], g["dt"]
det0 = df[df["dist_cm"] < g["NO_ECHO_CM"]]
kept = g["det_all"].index
readings = [[round(t, 3), round(d, 1), 0 if i in kept else 1]
            for i, t, d in zip(det0.index, det0["t"], det0["dist_cm"])]

passes = []
for ev, runs, stop, zone, total_still, noise, probable, tm, vm in g.get("results", []):
    in_view = ev["t"].iloc[-1] - ev["t"].iloc[0] + dt
    if noise:
        verdict = "STATIONARY OBJECT"
    elif stop:
        verdict = "STOPPED"
    elif probable:
        verdict = "PROBABLE STOP"
    else:
        verdict = "NO STOP"
    passes.append(dict(
        start=round(ev["t"].iloc[0], 3), end=round(ev["t"].iloc[-1] + dt, 3),
        median=round(float(ev["dist_cm"].median()), 1), in_view=round(in_view, 2),
        still=round(stop[1] - stop[0], 2) if stop else 0,
        runs=[[round(a, 3), round(b + dt, 3)] for a, b in runs] if (stop or noise) else [],
        verdict=verdict,
        baseline="STOP" if in_view >= g["BASELINE_DWELL_S"] else "NO STOP"))

ignored = []
for kind, groups in [("stray echo", g.get("strays", [])), ("at sensor", g.get("too_close", [])),
                     ("outside bike lane", g.get("too_far", []))]:
    for grp in groups:
        ignored.append(dict(kind=kind, start=round(grp["t"].iloc[0], 3),
                            median=round(float(grp["dist_cm"].median()), 1)))

# sync wave: earliest group read right at the sensor (median closer than the at-sensor limit)
waves = [i["start"] for i in ignored if i["median"] < g["MIN_PASS_CM"]]

recorded = next((line.split(":", 1)[1].strip().rstrip(",") for line in csv.read_text().splitlines()
                 if line.startswith("# recorded_at")), "")
data = dict(
    file=csv.name, recorded=recorded,
    role=("Test data: never used for tuning" if csv.name in TEST else
          "Development data: the detector was tuned on this file" if csv.name in DEV else
          "Not part of the v3 development/test split"), duration=round(float(df["t"].iloc[-1]), 2),
    readings=readings, passes=passes, ignored=ignored,
    sync_sensor=min(waves) if waves else None,
    frozen=hashlib.sha256(FROZEN.read_bytes()).hexdigest()[:8],
    dwell=g["DWELL_STOP_S"], baseline=g["BASELINE_DWELL_S"],
    lane=[g["MIN_PASS_CM"], g["MAX_PASS_CM"]],
    video=None, offset=args.offset,
)
if args.video:
    video = Path(args.video) if Path(args.video).is_absolute() else HERE / args.video
    if not video.exists():
        sys.exit(f"video not found: {video}")
    data["video"] = Path(os.path.relpath(video, OUT_DIR)).as_posix()

OUT_DIR.mkdir(exist_ok=True)
out = OUT_DIR / f"{csv.stem.replace(' ', '_')}_demo.html"
template = (HERE / "proj_demo_template.html").read_text()
out.write_text(template.replace("__DATA__", json.dumps(data)))
sync = f"sync wave at {data['sync_sensor']:.2f} s" if waves else "no sync wave (set the offset by hand)"
print(f"{csv.name}: {len(passes)} pass(es), {sync} -> {out}")
