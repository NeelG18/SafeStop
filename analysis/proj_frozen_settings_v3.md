# Frozen stop detector, version 3 (2026-11-26)

Version 3 was frozen on **2026-11-26**, before any of its test data was run. Test data is scored
with this exact file, **once**, and nothing is tuned afterward. Earlier versions are kept unchanged
in `archive/v1/` and `archive/v2/`. A v3 draft (3.0 s threshold) was also frozen, then withdrawn
before any test file was run; it is kept in `archive/v3_withdrawn/`. Only this file (SHA-256
`d3972fa5…`) has ever been run on test data.

- Frozen script: `proj_stop_detection_v3_FROZEN_2026-11-26.py` (read-only)
- SHA-256: `d3972fa5760540f96d34a4a9f70f2e28e72c59548ceb83aa46463e8fd36b7456`
- Check it hasn't changed: `shasum -a 256 proj_stop_detection_v3_FROZEN_2026-11-26.py`
- Run (from the Project folder):
  `uv run --project ~/Desktop/CEE54N/UpdatedInClassData python proj_stop_detection_v3_FROZEN_2026-11-26.py "<test file>.csv"`

## Why v3 exists

The 11-17 recordings were made at a winding road next to a right-turn site, where the bike lane is
much wider than at the straight stop-sign site. They are excluded (`archive/excluded_11-17_winding_road/`).
v2's probable-stop time threshold (1.65 s) had been set from 11-17 data, so it was re-derived from
the valid development data (`proj_threshold_sweep.py`, 15 labelled bike passes).

## Settings (changes from v2 in bold)

| Setting | Value | Meaning |
|---|---|---|
| `NO_ECHO_CM` | 380 cm | readings below this count as "something there" |
| `BG_SPAN_S` | 15 s | a distance recurring this long... |
| `BG_COVER` | 50% | ...with echoes in at least this share of its seconds is fixed background |
| `BG_TOL_CM` | ±2 cm | readings this close to a background distance are dropped while it's there |
| `EVENT_GAP_S` | 0.6 s | a longer echo gap starts a new fragment |
| `MERGE_GAP_S` | 3.5 s | fragments this close join into one pass... |
| `MERGE_DIST_CM` | 25 cm | ...if the next starts within this of where the last ended |
| `MIN_EVENT_SAMPLES` | 5 readings (0.25 s) | a pass needs one unbroken fragment this long |
| `MIN_PASS_CM` | 15 cm | passes with median below this are at-sensor obstructions |
| `MAX_PASS_CM` | 150 cm | passes with median beyond this are outside the bike lane |
| `WINDOW_S` | 0.5 s (11 readings) | stillness test window |
| `STILL_RANGE_CM` | 1.5 cm | max spread in the window to count as still |
| `DWELL_STOP_S` | **2.5 s** (v2: 1.65 s) | probable stop: in view at least this long... |
| `DWELL_IQR_CM` | 25 cm | ...with distance spread (IQR) at most this |
| `NOISE_STILL_S` | 15 s | stopped or probable stop lasting this long = stationary object |
| `BASELINE_DWELL_S` | **3.6 s** (new; v2's baseline used 1.65 s) | baseline: stop if in view at least this long |

**Threshold choice.** On the 15 labelled development passes, the detector makes no errors for any
`DWELL_STOP_S` above 1.45 s and up to 5.15 s; the team chose **2.5 s** (1.05 s above the longest
steady-distance no-stop, 2.65 s below the shortest stop), leaning toward catching short stops. The
baseline makes no errors above 2.10 s up to 5.15 s; it gets its own midpoint, **3.6 s**, so the
comparison is against the baseline's best version. Both are choices within a range the data can't
narrow further.

**Planned sensitivity check:** also report how test verdicts would change at 1.5 s and 3.3 s
(without changing the frozen model).

## Scope and setup

Bicycles only. Straight stop-sign site: sensor on the curb top, about 6 in (15 cm) above the road,
about 15 in before the stop sign, aimed across the bike lane.

## Development data (NOT for evaluating v3)

`perpendicular stop(in)`, `perpendicular go(in)`, `perpendicular go return stop(in)`,
`road trial 5`, `road trial 6`, `road trial 9`, `road trial 10`, `11-16 trial 1`, `11-16 trial 2`.
v3 on these: every labelled pass correct (detector and baseline both 15/15).

Seen but excluded (wrong site): `11-17 trial 1`, `TEST 11-17 trials 2–4`.

## Test data for v3

New straight-site recordings never seen before, each scored once.

## How to score (decided before seeing v3's test results)

For each bike on video:
1. **Detection:** bikes with a pass / bikes on video.
2. **Stop accuracy on detected bikes:** verdict vs video label, for the detector and the baseline.
   PROBABLE STOP counts as "stop"; rolling stop counts as "no stop". Report verified vs probable.
3. **False alarms:** passes with no bike on video (pedestrians, vehicles, objects, nothing).
4. List every error with its time and likely cause. Don't fix anything.
5. Confusion matrix (truth: bike stopped / bike didn't stop / not a bike; said: stop / no stop /
   no pass) for the detector and the baseline.
6. Sensitivity: number of verdicts that would change at 1.5 s and 3.3 s.

## Official split (team decision, 2026-11-26)

All reported results use this development/test split only. The re-split analysis in
`proj_split_robustness.py` is a secondary robustness check and is not used for any reported score.
