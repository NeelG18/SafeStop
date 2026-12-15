"""Would a different development/test split of the files change the results?

Pools every labelled, detected bike pass from all valid files (development + v3 test), then
re-splits the files many ways. For each split, the probable-stop threshold (detector) and the
time threshold (baseline) are re-chosen from the training files only, as the midpoint of the
range with the fewest training errors (the rule used for v3), and scored on the held-out files.
Undetected bikes are left out: no threshold affects them. Secondary analysis: the reported test
result is the frozen v3 one.
"""
import contextlib
import io
import itertools
import random
import runpy
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
DETECTOR = HERE / "proj_stop_detection_v3_FROZEN_2026-11-26.py"

# (file, pass number, truth) for labelled bike passes; from the tuning log and v3 test results
LABELS = {
    "perpendicular stop(in).csv": [(1, "stop")],
    "perpendicular go(in).csv": [(k, "no stop") for k in range(1, 6)],
    "perpendicular go return stop(in).csv": [(1, "no stop"), (2, "no stop"), (3, "stop")],
    "road trial 5 stop sign.csv": [(1, "stop"), (2, "no stop")],  # pass 2 unlabelled: assumed correct
    "road trial 10 stop sign.csv": [(1, "stop"), (2, "no stop"), (3, "no stop")],  # unlabelled: assumed correct
    "road trial 9 stop sign.csv": [(1, "no stop"), (2, "no stop")],
    "11-16 trial 1.csv": [(1, "no stop"), (2, "stop"), (3, "stop")],
    "11-19 trial 1.csv": [(1, "no stop")],
    "11-19 trial 2.csv": [(1, "no stop"), (3, "no stop")],
    "road trial 4 sidewalk.csv": [(1, "stop"), (2, "no stop")],
}
TEST_V3 = {"11-19 trial 1.csv", "11-19 trial 2.csv", "road trial 4 sidewalk.csv"}

rows = []
for f, labels in LABELS.items():
    sys.argv = [str(DETECTOR), str(HERE / f)]
    with contextlib.redirect_stdout(io.StringIO()):
        g = runpy.run_path(str(DETECTOR), run_name="__main__")
    for k, truth in labels:
        ev, stop = g["results"][k - 1][0], g["results"][k - 1][2]
        d = ev["dist_cm"]
        rows.append(dict(file=f, stop=truth == "stop", verified=bool(stop),
                         in_view=ev["t"].iloc[-1] - ev["t"].iloc[0] + g["dt"],
                         iqr=d.quantile(.75) - d.quantile(.25)))
IQR_MAX = g["DWELL_IQR_CM"]
GRID = np.round(np.arange(0.5, 8.01, 0.05), 2)


def says(r, T, detector):
    if detector:
        return r["verified"] or (r["in_view"] >= T and r["iqr"] <= IQR_MAX)
    return r["in_view"] >= T


def errors(rs, T, detector):
    return sum(says(r, T, detector) != r["stop"] for r in rs)


def choose(rs, detector):
    e = np.array([errors(rs, T, detector) for T in GRID])
    ok = GRID[e == e.min()]
    return (ok.min() + ok.max()) / 2


def run(train_files):
    tr = [r for r in rows if r["file"] in train_files]
    te = [r for r in rows if r["file"] not in train_files]
    out = {}
    for name, det in [("detector", True), ("baseline", False)]:
        T = choose(tr, det)
        out[name] = (T, errors(te, T, det), len(te))
    return out


files = sorted(LABELS)
print(f"{len(rows)} labelled bike passes in {len(files)} files "
      f"({sum(r['stop'] for r in rows)} stops)\n")

print("Actual v3 split (test = 11-19 trials 1-2, road trial 4):")
r = run(set(files) - TEST_V3)
for name, (T, e, n) in r.items():
    print(f"  {name:8s}: threshold chosen {T:.2f} s, held-out errors {e}/{n}")

print("\nLeave one file out:")
tot = {"detector": [0, 0], "baseline": [0, 0]}
for f in files:
    r = run(set(files) - {f})
    line = []
    for name, (T, e, n) in r.items():
        tot[name][0] += e
        tot[name][1] += n
        line.append(f"{name} T={T:.2f} s err {e}/{n}")
    print(f"  {f:38s} " + "; ".join(line))
for name, (e, n) in tot.items():
    print(f"  total {name}: {e}/{n} held-out errors")

print("\nEvery split with 3 files held out (84 splits):")
res = {"detector": [], "baseline": []}
Ts = {"detector": [], "baseline": []}
for test in itertools.combinations(files, 3):
    r = run(set(files) - set(test))
    for name, (T, e, n) in r.items():
        res[name].append(e / n if n else 0)
        Ts[name].append(T)
for name in res:
    a = np.array(res[name])
    print(f"  {name:8s}: held-out accuracy mean {1 - a.mean():.1%}, "
          f"splits with any error {np.mean(a > 0):.0%}, worst split {1 - a.max():.0%}; "
          f"threshold chosen {min(Ts[name]):.2f}-{max(Ts[name]):.2f} s")

print("\nBaseline's failing 3-file splits:")
for test in itertools.combinations(files, 3):
    T, e, n = run(set(files) - set(test))["baseline"]
    if e:
        bad = [r for r in rows if r["file"] in test and says(r, T, False) != r["stop"]]
        print(f"  held out {list(test)}: T={T:.2f} s; wrong: "
              + ", ".join(f"{b['file']} ({'stop' if b['stop'] else 'no stop'}, {b['in_view']:.2f} s)" for b in bad))
