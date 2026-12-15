"""Bike stop-sign project: did the cyclist stop?

Usage:  uv run --project ../UpdatedInClassData python proj_stop_detection.py "<trial>.csv"

Sensor: HC-SR04 aimed perpendicular to the road at the stop line, so it reads the
*sideways* distance to whatever part of the bike is in the beam. That reading does
not shrink as the bike approaches, so d(distance)/dt is NOT the cyclist's speed.

What the data can tell us:
  1. Stopped vs moving: a parked bike shows one fixed surface, so the reading stays
     flat (within sensor resolution). A moving bike slides tire, spokes, frame and
     legs through the beam, so the reading jumps around.
  2. Forward speed (estimate only): time the bike spends in the beam plus the
     bike's length. With a stop: constant deceleration into it, constant
     acceleration out of it. Without one: constant speed through the beam.

A file can hold several passes (separate detection events); each is analysed alone.
A pass that sits still for NOISE_STILL_S or longer is classed as a stationary
object (noise) -- e.g. a parked car, bin or person standing -- not a vehicle stop.
Before splitting into passes, any distance that echoes steadily for BG_SPAN_S or longer is
treated as fixed background and dropped, and passes outside the bike lane (median beyond
MAX_PASS_CM) are ignored.
"""
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "perpendicular stop(in).csv"
stem = re.sub(r"\(.*?\)", "", DATA.stem).strip().replace(" ", "_")
OUT = HERE / f"proj_{stem}.png"

NO_ECHO_CM = 380        # logger's own "something detected" cutoff (no echo = 400)
EVENT_GAP_S = 0.6       # detections further apart than this are separate passes
MIN_EVENT_SAMPLES = 5   # fewer = stray echo: a bike at ~6 m/s still gives >= 6 readings (0.3 s)
MIN_PASS_CM = 15        # pass with median reading closer than this = hand/obstruction at sensor
MAX_PASS_CM = 150       # pass with median reading farther than this is outside the bike lane (~1.5 m)
WINDOW_S = 0.5          # rolling window for the stillness test
STILL_RANGE_CM = 1.5    # max spread (max-min) in a window to count as still; see below
MERGE_GAP_S = 3.5       # join fragments up to this far apart if they're at the same distance...
MERGE_DIST_CM = 25      # ...(end of one vs start of next within this): one road user whose echoes drop out
DWELL_STOP_S = 2.5      # in view this long without verified stillness = PROBABLE stop (proj_threshold_sweep.py; team choice)
BASELINE_DWELL_S = 3.6  # simple baseline: stop if in view this long (its own best threshold, same sweep)
DWELL_IQR_CM = 25       # ...but only if it held its distance (IQR); a stopped bike keeps its place
BG_SPAN_S = 15.0        # a distance recurring this long...
BG_COVER = 0.5          # ...with echoes in at least this share of its seconds = fixed background
BG_TOL_CM = 2           # readings within this of a background distance are dropped (while it's there)
NOISE_STILL_S = 15.0    # still this long (stop zone) = stationary object, not a stop

# Bike geometry for the speed estimate -- ASSUMED, replace with the real bike
BIKE_LENGTH_M = 1.75    # front of front tire to back of rear tire
WHEEL_RADIUS_M = 0.34   # 700c / 28" wheel
BEAM_HALF_ANGLE_DEG = 7.5  # HC-SR04 effective beam ~15 deg wide

# ---------- load ----------
df = pd.read_csv(DATA, comment="#")
df.columns = ["real_time", "ms", "dist_cm"]
df["t"] = df["ms"] / 1000.0
det_all = df[df["dist_cm"] < NO_ECHO_CM].copy()

# ---------- fixed background (posts, bins, parked bikes) ----------
# a road user passes or stops for seconds; a fixed object echoes at the same distance for the
# whole time it's there. Drop readings at any distance that recurs >= BG_SPAN_S with echoes in
# >= BG_COVER of those seconds, but only between that distance's first and last reading.
bg_mask = pd.Series(False, index=det_all.index)
backgrounds = []
for c in np.arange(MIN_PASS_CM, NO_ECHO_CM):
    near = (det_all["dist_cm"] - c).abs() <= BG_TOL_CM
    if near.sum() < 20:
        continue
    t = det_all.loc[near, "t"]
    secs = np.floor(t)
    cover = secs.nunique() / (secs.max() - secs.min() + 1)
    if t.max() - t.min() >= BG_SPAN_S and cover >= BG_COVER:
        bg_mask |= near & det_all["t"].between(t.min(), t.max())
        backgrounds.append((c, t.min(), t.max()))
det_all = det_all[~bg_mask]
gaps = np.diff(df["t"])
dt = np.median(gaps[gaps < 0.5])                # 0.05 s (20 Hz while recording; ignore 1 Hz idle rows)
n_win = int(round(WINDOW_S / dt)) + 1           # 11 samples
half = n_win // 2

# ---------- split into passes ----------
det_all["event"] = (det_all["t"].diff() > EVENT_GAP_S).cumsum()
groups, core = [], []    # core = longest unbroken fragment in each group
for _, g in det_all.groupby("event"):
    # far-off road users give sparse echoes; their fragments pick up where the last one left off
    if groups and (g["t"].iloc[0] - groups[-1]["t"].iloc[-1] <= MERGE_GAP_S
                   and abs(g["dist_cm"].iloc[:3].median()
                           - groups[-1]["dist_cm"].iloc[-3:].median()) <= MERGE_DIST_CM):
        groups[-1] = pd.concat([groups[-1], g])
        core[-1] = max(core[-1], len(g))
    else:
        groups.append(g)
        core.append(len(g))
# a pass needs one solid fragment; stray echoes alone never add up to a road user
strays = [g for g, n in zip(groups, core) if n < MIN_EVENT_SAMPLES]
too_close = [g for g, n in zip(groups, core)
             if n >= MIN_EVENT_SAMPLES and g["dist_cm"].median() < MIN_PASS_CM]
too_far = [g for g, n in zip(groups, core)
           if n >= MIN_EVENT_SAMPLES and g["dist_cm"].median() > MAX_PASS_CM]
events = [g.copy() for g, n in zip(groups, core)
          if n >= MIN_EVENT_SAMPLES and MIN_PASS_CM <= g["dist_cm"].median() <= MAX_PASS_CM]


def still_runs(ev):
    """Stillness test on one pass; returns list of (start, end) times."""
    # Rolling spread of the raw readings. In the stop trial the spreads split
    # cleanly into <= 1.2 cm (readings stepping between 43.1/43.5/43.9, i.e. 1-3
    # sensor counts of ~0.4 cm) and >= 2.4 cm. STILL_RANGE_CM = 1.5 sits in that gap.
    spread = ev["dist_cm"].rolling(n_win, center=True).apply(np.ptp, raw=True)
    still = np.zeros(len(ev), bool)
    for i in np.flatnonzero((spread <= STILL_RANGE_CM).to_numpy()):
        still[i - half:i + half + 1] = True
    ev["still"] = still
    runs, start = [], None
    for i, s in enumerate(still):
        if s and start is None:
            start = i
        if (not s or i == len(still) - 1) and start is not None:
            end = i if s else i - 1
            runs.append((ev["t"].iloc[start], ev["t"].iloc[end]))
            start = None
    return runs


def speed_model(ev, stop, L=BIKE_LENGTH_M):
    """Estimated forward speed vs time for one pass (piecewise linear)."""
    t_in, t_out = ev["t"].iloc[0], ev["t"].iloc[-1] + dt
    beam_half_w = (ev["dist_cm"].median() / 100) * np.tan(np.radians(BEAM_HALF_ANGLE_DEG))
    if stop is None:            # constant speed: whole bike + beam width in T
        v = (L + 2 * beam_half_w) / (t_out - t_in)
        return [t_in, t_out], [v, v]
    s0, s1 = stop
    T_in, T_out = s0 - t_in, t_out - s1
    # no approach / departure seen (stop starts or ends the pass) -> no estimate
    v_in = 2 * (WHEEL_RADIUS_M + beam_half_w) / T_in if T_in > dt else np.nan  # tire in -> axle
    v_out = 2 * ((L - WHEEL_RADIUS_M) + beam_half_w) / T_out if T_out > dt else np.nan  # axle -> tire out
    return [t_in, s0, s1, t_out], [v_in, 0, 0, v_out]


# ---------- analyse + report ----------
if backgrounds:
    lo, hi = min(b[0] for b in backgrounds), max(b[0] for b in backgrounds)
    print(f"background removed: {bg_mask.sum()} readings near {lo - BG_TOL_CM:.0f}-{hi + BG_TOL_CM:.0f} cm "
          f"({min(b[1] for b in backgrounds):.1f}-{max(b[2] for b in backgrounds):.1f} s)")
print(f"{DATA.name}: {len(events)} pass(es), {len(strays)} stray echo(es) ignored "
      f"{[round(g['t'].iloc[0], 2) for g in strays]}, {len(too_close)} at-sensor obstruction(s) "
      f"ignored {[round(g['t'].iloc[0], 2) for g in too_close]}, {len(too_far)} outside bike lane "
      f"ignored {[(round(g['t'].iloc[0], 2), round(g['dist_cm'].median())) for g in too_far]}")
if not events:
    print("summary: no passes")
    sys.exit()
results = []
for k, ev in enumerate(events, 1):
    runs = still_runs(ev)
    longest = max(runs, key=lambda r: r[1] - r[0]) if runs else None
    # call it a stop only if the still stretch is longer than the test window itself
    stop = longest if longest and longest[1] - longest[0] > WINDOW_S else None
    # stop zone: first to last still stretch. A rider holding at the line can shift
    # a few cm between still stretches without really rolling on, so the speed
    # model treats the whole zone as speed 0.
    zone = (runs[0][0], runs[-1][1]) if stop else None
    total_still = sum(b - a for a, b in runs)
    # a stop zone of NOISE_STILL_S or more is a stationary object, not a vehicle stop
    noise = bool(zone) and zone[1] - zone[0] >= NOISE_STILL_S
    med = ev["dist_cm"].rolling(5, center=True, min_periods=1).median()
    ev["med"] = med
    ev["lat_rate"] = np.gradient(med.to_numpy(), ev["t"].to_numpy()) / 100  # m/s
    # sparse or two-surface echoes can hide a real stop from the stillness test, so a long
    # time in view counts as a probable stop (time-in-view is also the simple baseline)
    in_view = ev["t"].iloc[-1] - ev["t"].iloc[0] + dt
    iqr = ev["dist_cm"].quantile(0.75) - ev["dist_cm"].quantile(0.25)
    probable = not stop and in_view >= DWELL_STOP_S and iqr <= DWELL_IQR_CM
    # same 15 s rule for probable stops: held in view that long = stationary object, not a stop
    if probable and in_view >= NOISE_STILL_S:
        probable, noise = False, True
        zone = (ev["t"].iloc[0], ev["t"].iloc[0] + in_view)
    tm, vm = ([], []) if noise else speed_model(ev, zone)
    results.append((ev, runs, stop, zone, total_still, noise, probable, tm, vm))
    t_in, t_out = ev["t"].iloc[0], ev["t"].iloc[-1]
    verdict = (f"STATIONARY OBJECT (noise): held {zone[1] - zone[0]:.2f} s "
               f"({zone[0]:.2f}-{zone[1]:.2f} s) >= {NOISE_STILL_S:.0f} s, not counted" if noise
               else f"STOPPED: longest still {stop[1] - stop[0]:.2f} s ({stop[0]:.2f}-{stop[1]:.2f} s), "
               f"{total_still:.2f} s still in total, stop zone {zone[0]:.2f}-{zone[1]:.2f} s"
               if stop else f"PROBABLE STOP: in view {in_view:.2f} s, stillness not verified"
               if probable else "NO STOP")
    print(f"pass {k}: {t_in:.2f}-{t_out:.2f} s ({t_out - t_in + dt:.2f} s in beam), "
          f"median {ev['dist_cm'].median():.0f} cm, "
          f"still runs {[(round(a, 2), round(b, 2)) for a, b in runs]} -> {verdict}; "
          f"speed est {', '.join(f'{v:.2f}' for v in vm) or 'n/a'} m/s; "
          f"baseline (in view >= {BASELINE_DWELL_S} s): {'stop' if in_view >= BASELINE_DWELL_S else 'no stop'}")
n_noise = sum(r[5] for r in results)
n_stop = sum(bool(r[2]) and not r[5] for r in results)
n_prob = sum(r[6] for r in results)
print(f"summary: {n_stop} stop(s), {n_prob} probable stop(s), "
      f"{len(results) - n_stop - n_prob - n_noise} no-stop pass(es), "
      f"{n_noise} stationary object(s) excluded as noise")

# ---------- plot: one column per pass ----------
BLUE, ORANGE, GRAY, INK = "#2a78d6", "#eb6834", "#8a8984", "#52514e"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "font.size": 10})
n = len(results)
widths = [max(r[0]["t"].iloc[-1] - r[0]["t"].iloc[0], 1.4) + 0.8 for r in results]
fig, axs = plt.subplots(3, n, figsize=(max(10, 3.2 * n), 9), sharey="row", squeeze=False,
                        gridspec_kw={"height_ratios": [1.3, 1, 1], "width_ratios": widths})
dmax = max(r[0]["dist_cm"].max() for r in results)


def broken(ev, col):
    """(t, y) with NaN inserted at no-echo gaps so lines don't bridge them."""
    t, y = ev["t"].to_numpy(), ev[col].to_numpy(float)
    cut = np.flatnonzero(np.diff(t) > 1.5 * dt) + 1
    return np.insert(t, cut, np.nan), np.insert(y, cut, np.nan)

vmax = np.nanmax([v for r in results for v in r[-1]] + [1.0])

for c, (ev, runs, stop, zone, total_still, noise, probable, tm, vm) in enumerate(results):
    t_in, t_out = ev["t"].iloc[0], ev["t"].iloc[-1]
    col = axs[:, c]
    for ax in col:
        for run in runs if stop else []:
            ax.axvspan(*run, color=GRAY if noise else ORANGE, alpha=0.15, lw=0)
        ax.grid(axis="y", color="#e4e3df", lw=0.8)
        ax.set_xlim(t_in - 0.4, t_out + 0.4)

    ax = col[0]
    ax.plot(ev["t"], ev["dist_cm"], "o", ms=3, color=GRAY, label="raw reading")
    ax.plot(*broken(ev, "med"), color=BLUE, lw=2, label="5-pt median")
    ax.set_ylim(0, dmax * 1.15)
    label = (f"STATIONARY OBJECT {zone[1] - zone[0]:.0f} s: noise, not counted" if noise
             else f"STOPPED (longest still {stop[1] - stop[0]:.1f} s, {total_still:.1f} s in total)"
             if stop else f"PROBABLE STOP (in view {tm[-1] - tm[0]:.1f} s)" if probable
             else "NO STOP")
    ax.set_title(f"pass {c + 1}: {label}", loc="left", fontsize=10, color="#0b0b0b")
    if stop:
        ax.text(np.mean(zone), dmax * 1.05, f"shaded: flat within {STILL_RANGE_CM} cm",
                ha="center", va="top", color=INK, fontsize=8)

    ax = col[1]
    ax.plot(*broken(ev, "lat_rate"), color=BLUE, lw=2)
    ax.axhline(0, color=INK, lw=0.8)

    ax = col[2]
    ax.set_ylim(0, vmax * 1.25)
    if noise:
        ax.text(np.mean(zone), vmax * 0.6, f"no speed estimate:\nstill >= {NOISE_STILL_S:.0f} s, "
                "treated as noise", ha="center", color=INK, fontsize=8)
        continue
    tt = np.linspace(tm[0], tm[-1], 200)
    lo = np.interp(tt, *speed_model(ev, zone, 1.60))
    hi = np.interp(tt, *speed_model(ev, zone, 1.90))
    ax.fill_between(tt, lo, hi, color=BLUE, alpha=0.18, lw=0, label="bike length 1.6-1.9 m")
    ax.plot(tm, vm, color=BLUE, lw=2, label=f"bike length {BIKE_LENGTH_M} m")
    if np.isfinite(vm[0]):
        ax.text(tm[0], vm[0] + vmax * 0.05, f"~{vm[0]:.2f} m/s", fontsize=8, color=INK)
    if np.isfinite(vm[-1]) and vm[-1] != vm[0]:
        ax.text(tm[-1], vm[-1] + vmax * 0.05, f"~{vm[-1]:.2f} m/s", fontsize=8,
                color=INK, ha="right")

axs[0, 0].set_ylabel("sideways distance (cm)")
axs[1, 0].set_ylabel("d(distance)/dt (m/s)\n= sideways rate, not speed")
axs[2, 0].set_ylabel("forward speed, estimated (m/s)")
widest = int(np.argmax(widths))     # legends go where there's room
axs[0, widest].legend(loc="lower left", frameon=False, fontsize=8)
speed_cols = [c for c, r in enumerate(results) if not r[5]]   # noise passes have no speed
if speed_cols:
    w = max(speed_cols, key=lambda c: widths[c])
    axs[2, w].legend(loc="upper center", frameon=False, fontsize=8)
fig.supxlabel("time since logger start (s)", color=INK, fontsize=10)
fig.suptitle(f"{DATA.stem}: HC-SR04 at the stop line", x=0.01, ha="left", color="#0b0b0b")
fig.tight_layout()
fig.savefig(OUT, dpi=150)
print(f"saved {OUT}")
