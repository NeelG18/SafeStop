"""Confusion matrices for the frozen v3 detector and the time-only baseline on the 11-17 SIDE CHECK.

The 11-17 recordings are excluded from the study (winding road, wider bike lane) and were seen during
development, so this is not a test score. Only road users the team labelled as in the bike lane,
as scored in proj_side_check_11-17_v3.md. "Rolling stop" counts as
no stop. "No pass" = the sensor produced no pass for it (missed, ignored as stray, or outside
the bike lane).
Not scored: a bike after trial 2's recording ended. Trial 4's last bike had no stop label (fast):
counted as didn't stop.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "archive" / "excluded_11-17_winding_road" / "proj_confusion_matrix_side_11-17_v3.png"

# (file, label #, truth, v3 detector, baseline)
S, N, X = "Stop", "No stop", "No pass"
BIKE_STOP, BIKE_NO, NOT_BIKE = "Bike: stopped", "Bike: didn't stop", "Not a bike"
rows = [
    ("11-17 trial 1", 1, BIKE_STOP, N, N),     # seen 1.85 s, under both thresholds
    ("11-17 trial 1", 2, BIKE_NO, X, X),
    ("11-17 trial 2", 1, BIKE_NO, X, X),
    ("11-17 trial 2", 2, BIKE_STOP, S, S),
    ("11-17 trial 2", 3, NOT_BIKE, N, N),      # bus turning into bike lane
    ("11-17 trial 2", 4, NOT_BIKE, X, X),      # person walking diagonally
    ("11-17 trial 2", 5, NOT_BIKE, X, X),      # person near white line
    ("11-17 trial 2", 6, NOT_BIKE, X, X),      # car on bike lane
    ("11-17 trial 2", 7, NOT_BIKE, X, X),      # e-scooter
    ("11-17 trial 2", 8, BIKE_NO, X, X),
    ("11-17 trial 3", 1, NOT_BIKE, X, X),      # car, beyond 150 cm
    ("11-17 trial 3", 2, BIKE_NO, N, N),
    ("11-17 trial 3", 3, NOT_BIKE, S, N),      # slow car in bike lane, 3.35 s
    ("11-17 trial 3", 4, BIKE_NO, N, N),
    ("11-17 trial 3", 5, NOT_BIKE, X, X),      # car joined into the next bike's pass
    ("11-17 trial 3", 6, BIKE_STOP, S, S),
    ("11-17 trial 3", 7, BIKE_NO, N, N),
    ("11-17 trial 3", 8, NOT_BIKE, X, X),      # car, beyond 150 cm
    ("11-17 trial 4", 1, BIKE_NO, N, N),
    ("11-17 trial 4", 2, NOT_BIKE, X, X),      # e-scooter
    ("11-17 trial 4", 3, BIKE_NO, X, X),
    ("11-17 trial 4", 4, BIKE_NO, X, X),       # fast, stop not labelled
]
TRUTH = [BIKE_STOP, BIKE_NO, NOT_BIKE]
PRED = [S, N, X]


def matrix(col):
    m = np.zeros((3, 3), int)
    for r in rows:
        m[TRUTH.index(r[2]), PRED.index(r[col])] += 1
    return m


mats = {"v3 detector": matrix(3), "Baseline (in view ≥ 3.6 s)": matrix(4)}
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
fig.suptitle("Side check, not a test score: frozen v3 on 11-17 (wider lane), 22 in-lane road users",
             x=0.01, ha="left", color=INK)
fig.tight_layout()
fig.savefig(OUT, dpi=150)
print(f"\nsaved {OUT}")
