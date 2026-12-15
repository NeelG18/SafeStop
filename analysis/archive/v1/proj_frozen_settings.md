# Frozen stop detector (2026-11-18)

The detector was frozen on **2026-11-18**, before any test data was seen. Test data is scored with
this exact file, **once**, and nothing is tuned afterward.

- Frozen script: `proj_stop_detection_FROZEN_2026-11-18.py` (read-only)
- SHA-256: `bcb4b42b021551f4e55dc51f857ad62986d028ef6925f8b760a34a2f76220947`
- Check it hasn't changed: `shasum -a 256 proj_stop_detection_FROZEN_2026-11-18.py`
- Run: `uv run --project ../UpdatedInClassData python proj_stop_detection_FROZEN_2026-11-18.py "<test file>.csv"`

## Settings

| Setting | Value | Meaning |
|---|---|---|
| `NO_ECHO_CM` | 380 cm | readings below this count as "something there" |
| `EVENT_GAP_S` | 0.6 s | a longer echo gap starts a new fragment |
| `MERGE_GAP_S` | 3.5 s | fragments this close join into one pass... |
| `MERGE_DIST_CM` | 25 cm | ...if the next starts within this of where the last ended |
| `MIN_EVENT_SAMPLES` | 5 readings (0.25 s) | a pass needs one unbroken fragment this long |
| `MIN_PASS_CM` | 15 cm | passes with median below this are at-sensor obstructions |
| `WINDOW_S` | 0.5 s (11 readings) | stillness test window |
| `STILL_RANGE_CM` | 1.5 cm | max spread in the window to count as still |
| `DWELL_STOP_S` | 1.65 s | probable stop: in view at least this long... |
| `DWELL_IQR_CM` | 25 cm | ...with distance spread (IQR) at most this |
| `NOISE_STILL_S` | 15 s | still or held this long = stationary object (noise) |

## Verdicts

1. **STOPPED (verified):** reading within 1.5 cm over a 0.5 s window, for more than 0.5 s.
2. **STATIONARY OBJECT (noise):** stopped or probable stop lasting 15 s or more. Not counted.
3. **PROBABLE STOP:** not verified, but in view >= 1.65 s with IQR <= 25 cm.
4. **NO STOP:** everything else.

**Simple baseline (frozen too):** stop if the pass is in view >= 1.65 s, with no stillness or
spread checks. Printed beside every verdict.

## Scope and setup this applies to

Bicycles only. Sensor on the curb top, about 6 in (15 cm) above the road, about 15 in before
the stop sign, aimed across the bike lane.

## Development data (used for tuning, so NOT for evaluation)

`perpendicular stop(in)`, `perpendicular go(in)`, `perpendicular go return stop(in)`,
`road trial 6 stop sign`, `road trial 10 stop sign`, `11-16 trial 1`, `11-16 trial 2`,
`11-17 trial 1`. Full history in `proj_tuning_log.md`.

## Test data

Unseen candidate: `road trial 9 stop sign.csv`, plus everything from the test session.

## How to score the test session (decided before seeing it)

For each bike on video:
1. **Detection:** did the sensor produce a pass for it? Report the detection rate
   (bikes with a pass / bikes on video).
2. **Stop accuracy on detected bikes:** detector verdict vs video label, for both the detector
   and the baseline. Count PROBABLE STOP as "stop". Also report verified vs probable separately.
3. **False alarms:** passes with no bike on video (pedestrians, objects, nothing).
4. List every error with its time and a likely cause. Don't fix anything.
