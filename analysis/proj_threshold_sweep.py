"""Choose the probable-stop time threshold (DWELL_STOP_S) from valid development data only.

Runs the current detector on each valid file, collects every pass with a video/trial label, and
counts errors for every candidate threshold, for the detector (verified stillness, or in view >= T
with IQR <= DWELL_IQR_CM) and the time-only baseline (in view >= T).
Excluded: 11-17 recordings (winding-road site), unlabelled passes, and non-bikes.
"""
import contextlib
import io
import runpy
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
DETECTOR = HERE / "proj_stop_detection.py"

# (file, pass number as the detector numbers it, truth) -- labels from the tuning log
LABELS = [
    ("perpendicular stop(in).csv", 1, "stop"),
    ("perpendicular go(in).csv", 1, "no stop"),          # "go" trial
    ("perpendicular go(in).csv", 2, "no stop"),
    ("perpendicular go(in).csv", 3, "no stop"),          # confirmed by team
    ("perpendicular go(in).csv", 4, "no stop"),
    ("perpendicular go(in).csv", 5, "no stop"),
    ("perpendicular go return stop(in).csv", 1, "no stop"),
    ("perpendicular go return stop(in).csv", 2, "no stop"),
    ("perpendicular go return stop(in).csv", 3, "stop"),
    ("road trial 5 stop sign.csv", 1, "stop"),
    ("road trial 5 stop sign.csv", 2, "no stop"),        # unlabelled: assumed correct
    ("road trial 10 stop sign.csv", 1, "stop"),          # unlabelled: assumed correct (verified)
    ("road trial 10 stop sign.csv", 2, "no stop"),       # unlabelled: assumed correct
    ("road trial 10 stop sign.csv", 3, "no stop"),       # unlabelled: assumed correct
    ("road trial 9 stop sign.csv", 1, "no stop"),        # rolling stop
    ("road trial 9 stop sign.csv", 2, "no stop"),
    ("11-16 trial 1.csv", 1, "no stop"),                 # bike, slow
    ("11-16 trial 1.csv", 2, "stop"),
    ("11-16 trial 1.csv", 3, "stop"),
]

rows = []
for f in sorted({l[0] for l in LABELS}):
    sys.argv = [str(DETECTOR), str(HERE / f)]
    with contextlib.redirect_stdout(io.StringIO()):
        g = runpy.run_path(str(DETECTOR), run_name="__main__")
    for name, k, truth in LABELS:
        if name != f:
            continue
        ev, runs, stop = g["results"][k - 1][:3]
        d = ev["dist_cm"]
        rows.append(dict(file=f, k=k, truth=truth, verified=bool(stop),
                         in_view=ev["t"].iloc[-1] - ev["t"].iloc[0] + g["dt"],
                         iqr=d.quantile(.75) - d.quantile(.25)))
IQR_MAX = g["DWELL_IQR_CM"]

print(f"{'file':40s} {'pass':>4s} {'truth':>8s} {'verified':>8s} {'in view':>8s} {'IQR':>6s}")
for r in sorted(rows, key=lambda r: (r["truth"], r["in_view"])):
    print(f"{r['file']:40s} {r['k']:4d} {r['truth']:>8s} {str(r['verified']):>8s} "
          f"{r['in_view']:7.2f}s {r['iqr']:5.1f}")


def errors(T, use_checks):
    e = 0
    for r in rows:
        said = (r["verified"] or (r["in_view"] >= T and r["iqr"] <= IQR_MAX)) if use_checks \
            else r["in_view"] >= T
        e += said != (r["truth"] == "stop")
    return e


grid = np.round(np.arange(0.5, 8.01, 0.05), 2)
det = np.array([errors(T, True) for T in grid])
base = np.array([errors(T, False) for T in grid])
for name, errs in [("detector", det), ("baseline", base)]:
    ok = grid[errs == errs.min()]
    print(f"\n{name}: fewest errors {errs.min()}/{len(rows)} for T in {ok.min():.2f}-{ok.max():.2f} s")

no = [r for r in rows if r["truth"] == "no stop"]
st = [r for r in rows if r["truth"] == "stop"]
lo, hi = max(r["in_view"] for r in no), min(r["in_view"] for r in st)
print(f"\nlongest no-stop in view {lo:.2f} s, shortest stop in view {hi:.2f} s, "
      f"midpoint {(lo + hi) / 2:.2f} s")
prob = [r for r in st if not r["verified"]]
print(f"stops that needed the probable rule (not verified): "
      f"{[(r['file'], r['k'], round(r['in_view'], 2)) for r in prob]}")
