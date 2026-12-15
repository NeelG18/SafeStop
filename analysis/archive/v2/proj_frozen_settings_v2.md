# Frozen stop detector, version 2 (2026-11-19)

Version 2 was frozen on **2026-11-19**, before its test data was labelled or run. Test data is
scored with this exact file, **once**, and nothing is tuned afterward. Version 1 and its test result
are kept unchanged in `archive/v1/`.

- Frozen script: `proj_stop_detection_v2_FROZEN_2026-11-19.py` (read-only)
- SHA-256: `f57c2040f10ade5c058d936b7d77532413e387bf8c1abb32b7a74865469aa093`
- Check it hasn't changed: `shasum -a 256 proj_stop_detection_v2_FROZEN_2026-11-19.py`
- Run (from the Project folder):
  `uv run --project ~/Desktop/CEE54N/UpdatedInClassData python proj_stop_detection_v2_FROZEN_2026-11-19.py "<test file>.csv"`

## Settings

| Setting | Value | Meaning |
|---|---|---|
| `NO_ECHO_CM` | 380 cm | readings below this count as "something there" |
| `BG_SPAN_S` | 15 s | **new in v2:** a distance recurring this long... |
| `BG_COVER` | 50% | **new in v2:** ...with echoes in at least this share of its seconds is fixed background |
| `BG_TOL_CM` | ±2 cm | **new in v2:** readings this close to a background distance are dropped while it's there |
| `EVENT_GAP_S` | 0.6 s | a longer echo gap starts a new fragment |
| `MERGE_GAP_S` | 3.5 s | fragments this close join into one pass... |
| `MERGE_DIST_CM` | 25 cm | ...if the next starts within this of where the last ended |
| `MIN_EVENT_SAMPLES` | 5 readings (0.25 s) | a pass needs one unbroken fragment this long |
| `MIN_PASS_CM` | 15 cm | passes with median below this are at-sensor obstructions |
| `MAX_PASS_CM` | 150 cm | **new in v2:** passes with median beyond this are outside the bike lane |
| `WINDOW_S` | 0.5 s (11 readings) | stillness test window |
| `STILL_RANGE_CM` | 1.5 cm | max spread in the window to count as still |
| `DWELL_STOP_S` | 1.65 s | probable stop: in view at least this long... |
| `DWELL_IQR_CM` | 25 cm | ...with distance spread (IQR) at most this |
| `NOISE_STILL_S` | 15 s | stopped or probable stop lasting this long = stationary object |

## Processing order

1. Drop fixed-background readings (posts, bins, parked bikes).
2. Split into fragments, join fragments into passes.
3. Drop stray echoes, at-sensor obstructions, and passes outside the bike lane.
4. Verdict per pass: **STOPPED** (verified stillness) / **STATIONARY OBJECT** (≥ 15 s, not
   counted) / **PROBABLE STOP** (in view ≥ 1.65 s, IQR ≤ 25 cm) / **NO STOP**.

**Simple baseline (frozen too, unchanged from v1):** stop if the pass is in view >= 1.65 s.
Printed beside every verdict.

## Scope and setup

Bicycles only. Sensor on the curb top, about 6 in (15 cm) above the road, about 15 in before the
stop sign, aimed across the bike lane.

## Development data (NOT for evaluating v2)

`perpendicular stop(in)`, `perpendicular go(in)`, `perpendicular go return stop(in)`,
`road trial 5 stop sign` (was v1's test file), `road trial 6 stop sign`, `road trial 10 stop sign`,
`11-16 trial 1`, `11-16 trial 2`, `11-17 trial 1`.

v2 on development data: road trial 5 = 1 real stop, 0 false stops; road trial 6 = no passes
(post, parked bike and car excluded); the other 7 files unchanged from v1.

## Test data for v2

`road trial 9 stop sign.csv` (v1's output was seen, labels not; never run with v2), plus any new
recordings.

## How to score (decided before seeing v2's test results)

For each bike on video:
1. **Detection:** did the sensor produce a pass for it? Report bikes with a pass / bikes on video.
2. **Stop accuracy on detected bikes:** detector verdict vs video label, for the detector and the
   baseline. PROBABLE STOP counts as "stop". Report verified vs probable separately.
3. **False alarms:** passes with no bike on video (pedestrians, objects, nothing).
4. List every error with its time and likely cause. Don't fix anything.
5. Report v2's test score next to v1's (road trial 5: real stop caught, 2 false stops).
