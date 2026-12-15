"""Figures for the report, generated from the raw CSVs and the frozen v3 detector.

Usage (from the Project folder):
  uv run --project ../UpdatedInClassData python proj_report_figures.py
Writes PNGs to report_figures/. Uses the frozen v3 detector; changes nothing in it.
"""
import contextlib
import io
import runpy
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import matplotlib.patches
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
OUT = HERE / "report_figures"
OUT.mkdir(exist_ok=True)
DETECTOR = HERE / "proj_stop_detection_v3_FROZEN_2026-11-26.py"

BLUE, ORANGE, GRAY, INK, LIGHT, RED = "#2a78d6", "#eb6834", "#8a8984", "#52514e", "#e4e3df", "#c4314b"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK,
                     "ytick.color": INK, "font.size": 10, "axes.titlesize": 10,
                     "axes.titlelocation": "left"})


def load(name):
    df = pd.read_csv(HERE / name, comment="#")
    df.columns = ["real_time", "ms", "dist_cm"]
    df["t"] = df["ms"] / 1000.0
    return df


def detect(name):
    """Run the frozen detector on one file; return its globals (results, dt, ...)."""
    sys.argv = [str(DETECTOR), str(HERE / name)]
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            return runpy.run_path(str(DETECTOR), run_name="__main__")
        except SystemExit:
            return None   # no passes
    plt.close("all")


def save(fig, name):
    fig.savefig(OUT / name, dpi=170, bbox_inches="tight")
    plt.close(fig)
    print("saved", OUT / name)


# ---------- Fig 1: what the detector sees (test file, real riders) ----------
def fig_examples():
    df = load("road trial 4 sidewalk.csv")
    g = detect("road trial 4 sidewalk.csv")
    plt.close("all")
    (ev1, runs1, stop1, *_), (ev2, *_) = g["results"][0], g["results"][1]
    d2 = load("11-19 trial 2.csv")

    fig, axs = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True,
                            gridspec_kw={"width_ratios": [5.2, 2.2, 2.2]})
    panels = [
        (axs[0], df, 16.4, 22.6, "Bike that stopped: verified stop",
         f"in view 4.6 s; flat within 1.5 cm for {stop1[1] - stop1[0]:.1f} s (shaded)"),
        (axs[1], df, 46.4, 48.1, "Bike that didn't stop", "in view 0.6 s; never flat"),
        (axs[2], d2, 89.1, 90.8, "Bike the sensor missed", "one echo only: ignored as a stray"),
    ]
    for ax, d, a, b, title, sub in panels:
        w = d[d["t"].between(a, b)]
        hit = w[w["dist_cm"] < 380]
        ax.plot(hit["t"], hit["dist_cm"], "o", ms=3.5, color=BLUE)
        ax.set_xlim(a, b)
        ax.set_title(f"{title}\n", fontsize=10, color="#0b0b0b")
        ax.text(0, 1.0, sub, transform=ax.transAxes, fontsize=8.5, color=INK, va="bottom")
        ax.grid(axis="y", color=LIGHT, lw=0.8)
    for r in runs1:
        axs[0].axvspan(*r, color=ORANGE, alpha=0.2, lw=0)
    axs[0].axvspan(ev1["t"].iloc[0], ev1["t"].iloc[-1], color=GRAY, alpha=0.07, lw=0)
    axs[0].set_ylabel("distance from sensor (cm)")
    axs[0].set_ylim(0, 170)
    fig.supxlabel("time since logger start (s)", color=INK, fontsize=10, y=-0.02)
    fig.suptitle("Figure 1. Raw sensor readings for three test bikes (road trial 4; 11-19 trial 2)",
                 x=0.01, ha="left", color="#0b0b0b", y=1.04)
    fig.tight_layout()
    save(fig, "fig1_example_passes.png")


# ---------- Fig 2: threshold choice on development data ----------
def fig_threshold():
    with contextlib.redirect_stdout(io.StringIO()):
        s = runpy.run_path(str(HERE / "proj_threshold_sweep.py"))
    plt.close("all")
    rows = s["rows"]   # includes 4 unlabelled development passes, assumed correct (team decision)
    iqr_max = s["IQR_MAX"]
    grid = np.round(np.arange(0.5, 12.01, 0.05), 2)   # same rule as the sweep, wider range

    def errs(T, checks):
        return sum(((r["verified"] or (r["in_view"] >= T and r["iqr"] <= iqr_max)) if checks
                    else r["in_view"] >= T) != (r["truth"] == "stop") for r in rows)
    det = np.array([errs(T, True) for T in grid])
    base = np.array([errs(T, False) for T in grid])
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 5.8), sharex=True,
                                 gridspec_kw={"height_ratios": [1.1, 1]})
    rng = np.random.default_rng(1)
    for truth, y, c in [("stop", 1, ORANGE), ("no stop", 0, BLUE)]:
        rs = [r for r in rows if r["truth"] == truth]
        x = [r["in_view"] for r in rs]
        jitter = y + rng.uniform(-0.12, 0.12, len(rs))
        filled = [r["verified"] for r in rs]
        a1.scatter([xi for xi, f in zip(x, filled) if f], [j for j, f in zip(jitter, filled) if f],
                   s=36, color=c, zorder=3)
        a1.scatter([xi for xi, f in zip(x, filled) if not f], [j for j, f in zip(jitter, filled) if not f],
                   s=36, facecolor="white", edgecolor=c, lw=1.5, zorder=3)
    a1.set_yticks([0, 1], ["didn't stop\n(video)", "stopped\n(video)"])
    a1.set_ylim(-0.5, 1.6)
    a1.scatter([], [], s=36, color=INK, label="flat within 1.5 cm (verified stop rule)")
    a1.scatter([], [], s=36, facecolor="white", edgecolor=INK, lw=1.5, label="never flat")
    a1.legend(loc="center right", frameon=False, fontsize=8.5)
    a1.set_title(f"Time each of the {len(rows)} labelled development bikes was in view", color="#0b0b0b")

    a2.step(grid, det, where="mid", color=ORANGE, lw=2, label="detector")
    a2.step(grid, base, where="mid", color=BLUE, lw=2, ls="--", label="baseline (time only)")
    a2.set_ylabel(f"errors (of {len(rows)} bikes)")
    a2.set_title("Errors on those bikes for each possible threshold", color="#0b0b0b")
    a2.legend(loc="upper right", frameon=False, fontsize=8.5)
    a2.set_ylim(-0.3, max(det.max(), base.max()) + 0.8)
    for ax in (a1, a2):
        ax.grid(axis="x", color=LIGHT, lw=0.8)
        for T, c, lab in [(2.5, ORANGE, "detector 2.5 s"), (3.6, BLUE, "baseline 3.6 s")]:
            ax.axvline(T, color=c, lw=1.2, alpha=0.8)
        for T in (1.5, 3.3):
            ax.axvline(T, color=GRAY, lw=1, ls=":")
    a1.text(2.5, 1.5, " detector\n 2.5 s", color=ORANGE, fontsize=8, va="top")
    a1.text(3.6, 1.5, " baseline\n 3.6 s", color=BLUE, fontsize=8, va="top")
    a1.text(3.3, -0.45, "sensitivity checks\n1.5 s and 3.3 s (dotted)", color=GRAY, fontsize=7.5,
            ha="center", va="bottom")
    a2.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    a2.set_xlim(0, 12)
    a2.set_xlabel("time in view (s)")
    fig.suptitle("Figure 2. Choosing the stop thresholds from development data only",
                 x=0.01, ha="left", color="#0b0b0b")
    fig.tight_layout()
    save(fig, "fig2_threshold_choice.png")


# ---------- Fig 3: manual check of a stop (perpendicular stop trial) ----------
def fig_manual():
    df = load("perpendicular stop(in).csv")
    w = df[df["t"].between(8.5, 16.5) & (df["dist_cm"] < 380)]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.6), gridspec_kw={"width_ratios": [1.6, 1]})
    a1.plot(w["t"], w["dist_cm"], "o-", ms=3, lw=0.6, color=BLUE)
    a1.axvspan(10.15, 13.2, color=ORANGE, alpha=0.18, lw=0)
    a1.text(11.7, 72, "bike stopped", ha="center", color=INK, fontsize=9)
    a1.set_ylim(0, 80)
    a1.set_ylabel("distance from sensor (cm)")
    a1.set_xlabel("time since logger start (s)")
    a1.set_title("Whole pass", color="#0b0b0b")
    a1.grid(axis="y", color=LIGHT, lw=0.8)
    z = w[w["t"].between(9.9, 13.6)]
    a2.plot(z["t"], z["dist_cm"], "o", ms=3.5, color=BLUE)
    a2.axhspan(43.1, 43.5, color=ORANGE, alpha=0.25, lw=0)
    a2.axvspan(10.15, 13.2, color=ORANGE, alpha=0.08, lw=0)
    a2.set_ylim(40, 54)
    a2.set_xlabel("time since logger start (s)")
    a2.set_title("Zoom: 43.1–43.5 cm while stopped (band)", color="#0b0b0b")
    a2.grid(axis="y", color=LIGHT, lw=0.8)
    fig.suptitle("Figure 3. Reading a stop by hand (perpendicular stop trial, staged by the team)",
                 x=0.01, ha="left", color="#0b0b0b")
    fig.tight_layout()
    save(fig, "fig3_manual_check.png")


# ---------- Fig 4: empty-road control ----------
def fig_empty():
    df = load("11-16 trial 2.csv")
    hit = df[df["dist_cm"] < 380]
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.axhspan(0, 15, color=GRAY, alpha=0.12, lw=0)
    ax.axhspan(150, 210, color=GRAY, alpha=0.12, lw=0)
    ax.text(298, 7.5, "at the sensor face (< 15 cm): ignored", ha="right", va="center", fontsize=8, color=INK)
    ax.text(298, 195, "beyond the bike lane (> 150 cm): ignored", ha="right", va="center", fontsize=8, color=INK)
    ax.plot(hit["t"], hit["dist_cm"], "o", ms=4, color=RED)
    ax.annotate("team's sync hand wave", (5.4, 16), (30, 70), fontsize=8.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=GRAY))
    ax.annotate("faint echoes ~1.9 m away,\nfewer than 5 in a row", (212, 186), (150, 110),
                fontsize=8.5, color=INK, arrowprops=dict(arrowstyle="-", color=GRAY))
    ax.set_xlim(0, 300)
    ax.set_ylim(0, 210)
    ax.set_xlabel("time since logger start (s)")
    ax.set_ylabel("distance (cm)")
    ax.set_title(f"{len(hit)} echoes in 5 minutes with nothing in the bike lane; "
                 "the detector reports 0 passes", color="#0b0b0b")
    fig.suptitle("Figure 4. Empty-road control (11-16 trial 2)", x=0.01, ha="left",
                 color="#0b0b0b", y=1.02)
    fig.tight_layout()
    save(fig, "fig4_empty_road_control.png")


# ---------- Fig 5: fixed object (road trial 5) ----------
def fig_fixed():
    df = load("road trial 5 stop sign.csv")
    g = detect("road trial 5 stop sign.csv")
    plt.close("all")
    hit = df[df["dist_cm"] < 380]
    det = hit[hit["dist_cm"] <= 160]
    fig, ax = plt.subplots(figsize=(10, 3.4))
    ax.axhspan(57, 65, color=GRAY, alpha=0.15, lw=0)
    ev, ev2 = g["results"][0][0], g["results"][1][0]
    bg = det[~det.index.isin(ev.index) & ~det.index.isin(ev2.index)]
    ax.plot(bg["t"], bg["dist_cm"], "o", ms=3, color=GRAY, label="removed as fixed background (v2 onward)")
    ax.plot(ev["t"], ev["dist_cm"], "o", ms=3, color=ORANGE, label="the real bike stop (kept, verified stop)")
    ax.plot(ev2["t"], ev2["dist_cm"], "o", ms=3, color=BLUE, label="short pass, called no stop (unlabelled)")
    for a, b in [(38.20, 44.30), (49.00, 59.85)]:
        ax.annotate("", (a, 50), (b, 50), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.2))
        ax.text((a + b) / 2, 46, "v1 false stop", ha="center", va="top", color=RED, fontsize=8.5)
    ax.set_ylim(35, 160)
    ax.set_xlim(0, 60)
    ax.set_xlabel("time since logger start (s)")
    ax.set_ylabel("distance (cm)")
    ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.set_title("An object ~61 cm from the sensor echoed on and off all minute", color="#0b0b0b")
    fig.suptitle("Figure 5. Fixed object behind version 1's false stops (road trial 5)",
                 x=0.01, ha="left", color="#0b0b0b", y=1.02)
    fig.tight_layout()
    save(fig, "fig5_fixed_object.png")


# ---------- Fig 5: echoes per test bike ----------
# (file, sensor-time window, stopped?, detector pass number or None) from proj_test_results_v3.md
TEST_BIKES = [
    ("11-19 trial 1.csv", 16.3, 17.2, False, None),
    ("11-19 trial 1.csv", 35.6, 38.0, False, 1),
    ("11-19 trial 2.csv", 16.0, 18.0, False, None),
    ("11-19 trial 2.csv", 52.5, 53.8, False, None),
    ("11-19 trial 2.csv", 66.8, 68.8, False, 1),
    ("11-19 trial 2.csv", 89.5, 90.5, False, None),
    ("11-19 trial 2.csv", 118.8, 120.0, False, None),
    ("11-19 trial 2.csv", 165.7, 166.7, False, None),
    ("11-19 trial 2.csv", 195.0, 196.0, False, 3),
    ("11-19 trial 2.csv", 196.0, 197.4, False, "joined"),   # right behind: merged into pass 3
    ("11-19 trial 3.csv", 144.9, 145.5, False, None),
    ("road trial 4 sidewalk.csv", 17.3, 21.8, True, 1),
    ("road trial 4 sidewalk.csv", 47.0, 47.5, False, 2),
]


def fig_echoes():
    passes = {}
    rows = []
    for f, a, b, stopped, k in TEST_BIKES:
        name = f.replace(".csv", "").replace(" sidewalk", "")
        if isinstance(k, int):
            if f not in passes:
                passes[f] = detect(f)["results"]
                plt.close("all")
            n, kind = len(passes[f][k - 1][0]), "detected"
        elif k == "joined":
            n, kind = 0, "joined"
        else:
            d = load(f)
            n = int((d["t"].between(a - 0.5, b + 0.5) & (d["dist_cm"] < 380)).sum())
            kind = "missed"
        rows.append((f"{name} @ {a:.0f} s", n, stopped, kind))
    rows.append(("road trial 7 (behind fixed object)", 0, False, "missed"))
    order = {"detected": 0, "joined": 1, "missed": 1}
    rows.sort(key=lambda r: (order[r[3]], -r[1]), reverse=True)
    fig, ax = plt.subplots(figsize=(9, 4.8))
    for i, (lab, n, stopped, kind) in enumerate(rows):
        c = BLUE if kind == "detected" else GRAY
        ax.barh(i, max(n, 0.3), color=c, height=0.65)
        txt = (f"{n}" if kind != "joined" else "merged into the rider ahead's pass") + \
              ("   stopped" if stopped else "")
        ax.text(max(n, 0.3) + 1, i, txt, va="center", fontsize=8.5,
                color=ORANGE if stopped else INK, fontweight="bold" if stopped else None)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=8.5)
    ax.set_xscale("symlog", linthresh=10)
    ax.set_xlim(0, 200)
    ax.set_xticks([0, 1, 2, 5, 10, 20, 50, 100], ["0", "1", "2", "5", "10", "20", "50", "100"])
    ax.axvline(5, color=RED, lw=1, ls="--")
    ax.text(5.3, -0.9, "5 in a row needed for a pass", color=RED, fontsize=8, va="bottom")
    ax.legend(handles=[matplotlib.patches.Patch(color=BLUE, label="detected (5 of 14)"),
                       matplotlib.patches.Patch(color=GRAY, label="missed (9 of 14)")],
              loc="lower right", frameon=False, fontsize=8.5)
    ax.set_xlabel("echoes the sensor recorded from the bike (log scale above 10)")
    ax.set_title("Missed bikes gave 0–3 echoes; all 9 were riders who didn't stop", color="#0b0b0b")
    ax.grid(axis="x", color=LIGHT, lw=0.8)
    fig.suptitle("Figure 6. Echoes from each of the 14 test bikes", x=0.01, ha="left",
                 color="#0b0b0b", y=1.0)
    fig.tight_layout()
    save(fig, "fig6_echoes_per_test_bike.png")
    for r in rows:
        print("  ", r)


if __name__ == "__main__":
    fig_examples()
    fig_threshold()
    fig_manual()
    fig_empty()
    fig_echoes()
    fig_fixed()
