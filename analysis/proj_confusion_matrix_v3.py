"""Confusion matrices for the frozen v3 detector and the time-only baseline on held-out data.

Every labelled road user from v3's test files (11-19 trials 1-3, road trials 4, 7, 8), with its video
label and what each method said, as scored in proj_test_results_v3.md. "Rolling stop" counts as
no stop. "No pass" = the sensor produced no pass for it (missed, ignored as stray, or outside
the bike lane).
Excluded: the two times the team moved the sensor (11-19 trial 2, ~82-85 s and ~186-192 s);
they are setup handling, not road users.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "proj_confusion_matrix_v3.png"

# (file, label #, truth, v3 detector, baseline)
S, N, X = "Stop", "No stop", "No pass"
BIKE_STOP, BIKE_NO, NOT_BIKE = "Bike: stopped", "Bike: didn't stop", "Not a bike"
rows = [
    ("11-19 trial 1", 1, BIKE_NO, X, X),    # medium; 1 stray echo
    ("11-19 trial 1", 2, BIKE_NO, N, N),    # slow; pass 1
    ("11-19 trial 2", 1, BIKE_NO, X, X),    # medium, turned left away from sensor
    ("11-19 trial 2", 2, NOT_BIKE, X, X),   # person walking, corner of frame
    ("11-19 trial 2", 3, BIKE_NO, X, X),    # medium; 1 stray echo
    ("11-19 trial 2", 4, BIKE_NO, N, N),    # medium; pass 1
    ("11-19 trial 2", 6, BIKE_NO, X, X),    # medium; 1 stray echo
    ("11-19 trial 2", 7, BIKE_NO, X, X),    # medium; 1 stray echo
    ("11-19 trial 2", 8, NOT_BIKE, X, X),   # person walking a scooter
    ("11-19 trial 2", 9, BIKE_NO, X, X),    # fast
    ("11-19 trial 2", 11, BIKE_NO, N, N),   # medium; pass 3 (joined with #12)
    ("11-19 trial 2", 12, BIKE_NO, X, X),   # medium, right behind #11; no pass of its own
    ("11-19 trial 3", 1, BIKE_NO, X, X),    # fast; 1 stray echo
    ("11-19 trial 3", 2, NOT_BIKE, X, X),   # e-scooter
    ("road trial 4 sidewalk", 1, BIKE_STOP, S, S),
    ("road trial 4 sidewalk", 2, BIKE_NO, N, N),
    ("road trial 7", 1, BIKE_NO, X, X),     # hidden behind / removed with the ~60 cm fixed object
    ("road trial 7", 2, NOT_BIKE, X, X),    # e-scooter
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
fig.suptitle("v3 held-out tests: 11-19 trials 1–3, road trials 4, 7, 8 (18 labelled road users)",
             x=0.01, ha="left", color=INK)
fig.tight_layout()
fig.savefig(OUT, dpi=150)
print(f"\nsaved {OUT}")
