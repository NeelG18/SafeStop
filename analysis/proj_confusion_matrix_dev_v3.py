"""Confusion matrices for the frozen v3 detector and the time-only baseline on DEVELOPMENT data.

Every labelled road user in the 9 valid development files (the data the rules and thresholds were
tuned on), with its video/trial label and what frozen v3 says. Because v3 was tuned on these files,
this shows fit, not accuracy on new data (see proj_confusion_matrix_v3.png for the test). "Rolling stop" counts as
no stop. "No pass" = the sensor produced no pass for it (missed, ignored as stray, or outside
the bike lane).
Unlabelled passes (road trial 5 pass 2; road trial 10 passes 1-3) are assumed to be bikes and the
method's verdict is assumed correct (team decision). Not tabulated: the empty-road control (11-16
trial 2), which has no road users and gave 0 passes.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "proj_confusion_matrix_dev_v3.png"

# (file, label #, truth, v3 detector, baseline)
S, N, X = "Stop", "No stop", "No pass"
BIKE_STOP, BIKE_NO, NOT_BIKE = "Bike: stopped", "Bike: didn't stop", "Not a bike"
rows = [
    ("perpendicular stop", 1, BIKE_STOP, S, S),          # verified, 7.7 s
    ("perpendicular go", 1, BIKE_NO, N, N),
    ("perpendicular go", 2, BIKE_NO, N, N),
    ("perpendicular go", 3, BIKE_NO, N, N),              # 2.1 s, distance drifting
    ("perpendicular go", 4, BIKE_NO, N, N),
    ("perpendicular go", 5, BIKE_NO, N, N),
    ("perpendicular go return stop", 1, BIKE_NO, N, N),
    ("perpendicular go return stop", 2, BIKE_NO, N, N),
    ("perpendicular go return stop", 3, BIKE_STOP, S, S),  # verified, 11.2 s
    ("road trial 5", 1, BIKE_STOP, S, S),                # verified, in front of fixed object
    ("road trial 5", 2, BIKE_NO, N, N),                  # unlabelled: assumed correct (0.8 s)
    ("road trial 6", 1, NOT_BIKE, X, X),                 # car turning right, beyond bike lane
    ("road trial 6", 2, BIKE_STOP, X, X),                # stopped and left there: removed as background
    ("road trial 9", 1, BIKE_NO, N, N),                  # rolling stop, 2.0 s
    ("road trial 9", 2, BIKE_NO, N, N),
    ("road trial 10", 1, BIKE_STOP, S, S),               # unlabelled: assumed correct (verified, 4.95 s)
    ("road trial 10", 2, BIKE_NO, N, N),                 # unlabelled: assumed correct (0.7 s)
    ("road trial 10", 3, BIKE_NO, N, N),                 # unlabelled: assumed correct (1.1 s)
    ("11-16 trial 1", 1, NOT_BIKE, X, X),                # e-scooter
    ("11-16 trial 1", 2, BIKE_NO, X, X),                 # slow, no echoes
    ("11-16 trial 1", 3, BIKE_NO, N, N),                 # slow, pass 1
    ("11-16 trial 1", 4, BIKE_STOP, S, S),               # probable, 11.6 s
    ("11-16 trial 1", 5, BIKE_STOP, X, X),               # 2 readings
    ("11-16 trial 1", 6, BIKE_STOP, X, X),               # stopped in front of sensor, 2 readings
    ("11-16 trial 1", 7, BIKE_STOP, S, S),               # probable, 5.15 s
    ("11-16 trial 1", 8, NOT_BIKE, X, X),                # foliage falling
    ("11-16 trial 1", 9, NOT_BIKE, N, N),                # person walking, 0.35 s
    ("11-16 trial 1", 10, NOT_BIKE, X, X),               # leaf dropped in front of sensor
    ("11-16 trial 1", 11, NOT_BIKE, S, N),               # person standing 3.2 s: verified still
    ("11-16 trial 1", 12, BIKE_NO, X, X),                # medium, no echoes
]
TRUTH = [BIKE_STOP, BIKE_NO, NOT_BIKE]
PRED = [S, N, X]


def matrix(col):
    m = np.zeros((3, 3), int)
    for r in rows:
        m[TRUTH.index(r[2]), PRED.index(r[col])] += 1
    return m


mats = {"v3 detector (development data)": matrix(3), "Baseline (in view ≥ 3.6 s)": matrix(4)}
for name, m in mats.items():
    det = m[:2, :2]
    pred_stop = m[:, 0].sum()
    print(f"\n{name}")
    print(f"{'':20s}" + "".join(f"{p:>10s}" for p in PRED))
    for t, row in zip(TRUTH, m):
        print(f"{t:20s}" + "".join(f"{v:10d}" for v in row))
    print(f"bikes detected {det.sum()}/{m[:2].sum()}; correct on detected bikes {np.trace(det)}/{det.sum()}; "
          f"stop precision {m[0, 0]}/{pred_stop}; stop recall {m[0, 0]}/{m[0].sum()}")

# ---------- plot ----------
INK, MUTED = "#0b0b0b", "#52514e"
cmap = plt.matplotlib.colors.LinearSegmentedColormap.from_list("blue", ["#f0f5fc", "#2a78d6", "#0d366b"])
fig, axs = plt.subplots(1, 2, figsize=(11, 4.6))
vmax = max(m.max() for m in mats.values())
for ax, (name, m) in zip(axs, mats.items()):
    ax.imshow(m, cmap=cmap, vmin=0, vmax=vmax)
    for i in range(3):
        for j in range(3):
            v = m[i, j]
            ax.text(j, i, str(v), ha="center", va="center", fontsize=14,
                    color="white" if v > vmax * 0.45 else INK)
    ax.set_xticks(range(3), ["Called stop", "Called no stop", "No pass\n(not detected)"])
    ax.set_yticks(range(3), ["Bike stopped", "Bike didn't stop", "Not a bike"])
    ax.set_xlabel("What the method said", color=MUTED)
    ax.set_title(name, loc="left", color=INK, fontsize=11)
    ax.tick_params(length=0, colors=MUTED)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks(np.arange(-.5, 3), minor=True)
    ax.set_yticks(np.arange(-.5, 3), minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
axs[0].set_ylabel("What really happened (video)", color=MUTED)
fig.suptitle(f"v3 on development data (tuned on these): {len(rows)} road users in 8 files",
             x=0.01, ha="left", color=INK)
fig.tight_layout()
fig.savefig(OUT, dpi=150)
print(f"\nsaved {OUT}")
