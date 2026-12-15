# Test results, version 3 (frozen detector, no tuning)

Detector: `proj_stop_detection_v3_FROZEN_2026-11-26.py`
(SHA-256 `d3972fa5760540f96d34a4a9f70f2e28e72c59548ceb83aa46463e8fd36b7456`).
Each file is run once. Predictions are recorded **before** labels; errors are reported, not fixed.

Six test files, run 2026-11-26 with frozen v3 (hash checked: `d3972fa5…`). None had been seen before.

## Predictions (before labels)

| File | Pass | Time (s) | Median | v3 detector | Baseline (≥ 3.6 s) |
|---|---|---|---|---|---|
| 11-19 trial 1 | 1 | 36.25–37.05 | 133 cm | no stop (0.85 s) | no stop |
| 11-19 trial 2 | 1 | 67.40–67.90 | 125 cm | no stop (0.55 s) | no stop |
| 11-19 trial 2 | 2 | 82.05–83.60 | **18 cm** | no stop (1.6 s) | no stop |
| 11-19 trial 2 | 3 | 195.25–196.65 | 90 cm | no stop (1.45 s) | no stop |
| 11-19 trial 3 | – | – | – | no passes | – |
| road trial 4 sidewalk | 1 | 17.25–21.80 | 57 cm | **stopped** (verified, 0.8 s still; in view 4.6 s) | stop |
| road trial 4 sidewalk | 2 | 46.95–47.50 | 77 cm | no stop (0.6 s) | no stop |
| road trial 7 | – | – | – | no passes | – |
| road trial 8 | – | – | – | no passes | – |

Ignored by the rules:
- Sync waves: 11-19 trial 1 at 10.55 s, trial 2 at 3.15 s, trial 3 at 5.25 s. Road trials 4, 7, 8
  (recorded 2026-11-07) have no sync wave.
- Stray echoes: 11-19 trial 1 at 16.6 s; trial 2 at 53.4, 89.95, 119.05, 148.3 s; trial 3 at 144.9,
  156.25 s; road trial 7 at 3.15 s (113.5 cm); road trial 8 at 2.35 s (58.5 cm).
- Beyond the 150 cm bike-lane cutoff: road trial 8 at 14.7 s (~289 cm) and 22.4 s (~282 cm).
- Fixed background: road trial 7, a fixed object at 56–65 cm for the whole minute (859 readings
  removed), as in road trials 5 and 6 from the same day.

**Observations before labels (not fixes):**
- 11-19 trial 2 pass 2 sits at 10–23 cm, very close to the sensor: possibly a person, a foot or
  something near the curb rather than a bike in the lane.
- road trial 4 is named "sidewalk": pass 1 may be a pedestrian; the stillness stretch is short
  (0.8 s) inside 4.6 s in view.
- road trial 7: anything at the same ~56–65 cm as the fixed object would be removed with it. Only
  one other reading exists (113.5 cm), so either nothing passed or the object hid it.

**Labels (team, 2026-11-26).** Clock alignment: 11-19 trial 1 sensor = video + 3.35 s (sync at
sensor 10.55 s / video 0:07.2); trial 2 sensor = video − 3.05 s (sensor 3.15 s / video 0:06.2);
trial 3 sensor = 5.25 s + "time from signal". Road trials 4, 7, 8 have no sync wave; the team
confirmed their outcomes directly.

| File | Sensor time (s) | Label | Sensor saw | v3 detector | Baseline |
|---|---|---|---|---|---|
| 11-19 t1 | 16.3–17.2 | bike, medium, no stop | 1 stray (157 cm) | **missed** | missed |
| 11-19 t1 | 35.6–38.0 | bike, slow, no stop | pass 1 | no stop ✓ | no stop ✓ |
| 11-19 t2 | 16.0–18.0 | bike, medium, no stop (turned left away) | nothing | **missed** | missed |
| 11-19 t2 | 49.5–50.6 | person, corner of frame | nothing | ✓ | ✓ |
| 11-19 t2 | 52.5–53.8 | bike, medium, no stop | 1 stray (150 cm) | **missed** | missed |
| 11-19 t2 | 66.8–68.8 | bike, medium, no stop | pass 1 | no stop ✓ | no stop ✓ |
| 11-19 t2 | 82.0–85.0 | **sensor being moved** (excluded from score) | pass 2 (18 cm) | no stop | no stop |
| 11-19 t2 | 89.5–90.5 | bike, medium, no stop | 1 stray | **missed** | missed |
| 11-19 t2 | 118.8–120.0 | bike, medium, no stop | 1 stray | **missed** | missed |
| 11-19 t2 | 147.5–150.5 | person walking a scooter | 1 stray | ✓ | ✓ |
| 11-19 t2 | 165.7–166.7 | bike, fast, no stop | nothing | **missed** | missed |
| 11-19 t2 | 186.0–192.0 | sensor being moved (excluded from score) | nothing | – | – |
| 11-19 t2 | 195.0–196.0 | bike, medium, no stop | pass 3 | no stop ✓ | no stop ✓ |
| 11-19 t2 | 196.0–197.4 | bike, medium, no stop (right behind) | joined into pass 3 | **missed** (not counted separately) | missed |
| 11-19 t2 | ~302 | bike, fast, no stop | after recording ended (299 s) | not scored | not scored |
| 11-19 t3 | 144.9–145.5 | bike, fast, no stop | 1 stray (134 cm) | **missed** | missed |
| 11-19 t3 | 162.9–163.7 | e-scooter, fast | nothing | ✓ | ✓ |
| road trial 4 | 17.3–21.8 | bike, **stop** | pass 1 | **stopped ✓** (verified) | stop ✓ |
| road trial 4 | 47.0–47.5 | bike, no stop | pass 2 | no stop ✓ | no stop ✓ |
| road trial 7 | ? | bike, no stop | nothing (fixed ~60 cm object) | **missed** | missed |
| road trial 7 | ? | e-scooter, no stop | nothing | ✓ | ✓ |
| road trial 8 | – | nothing passed | 2 far detections (~285 cm), ignored | ✓ no passes | ✓ |

Unlabelled and ignored: 11-19 trial 3 stray at 156.25 s.
Assumption: the team confirmed road trial 4 as "correct" without listing vehicles; both passes are
scored as bikes.

## Score

Plot: `proj_confusion_matrix_v3.png` (script `proj_confusion_matrix_v3.py`).

**Excluded from the score (team decision, 2026-11-26):** the two times the team moved the sensor in
11-19 trial 2. They are setup handling during data collection, not road users, so they don't count
toward the test. The first did produce a pass (18 cm, called no stop); it is reported here but not
scored. This changes the scope of what's counted, not the detector.

**v3 detector** (baseline identical in every cell)

| Truth \ Said | Stop | No stop | No pass |
|---|---|---|---|
| Bike stopped (1) | **1** | 0 | 0 |
| Bike didn't stop (13) | 0 | **4** | 9 |
| Not a bike (4) | 0 | 0 | 4 |

| Measure | v3 detector | Baseline |
|---|---|---|
| Bikes detected | 5/14 (36%) | 5/14 |
| Correct verdict on detected bikes | 5/5 | 5/5 |
| False stops | 0 | 0 |
| Stop recall / precision | 1/1, 1/1 | 1/1, 1/1 |
| Non-bike passes | 0 | 0 |

**Sensitivity (planned before testing).** At 1.5 s and 3.3 s no scored verdict changes. (The
excluded sensor-moving pass, 1.6 s in view with a 6 cm spread, would have been called a stop at
1.5 s: a reminder that short thresholds turn anything held briefly near the sensor into a stop.)

**What it shows:**
- Every detected bike got the right verdict, with no false stops, on data never seen before.
- The detector and baseline agree on every pass, so this test can't show the extra checks beating
  time-in-view. There was only one stop, and it was clearly long (4.6 s) and verified.
- Detection is the limit: 9 of 14 bikes gave no pass. Most left a single stray echo (6 of 9),
  two riders right behind each other were joined into one pass, and one bike in road trial 7 was
  hidden by a fixed object at ~60 cm.
- For the claim "many cyclists don't stop": video shows 13 of 14 bikes didn't stop (93%). Among
  detected bikes the sensor finds 4 of 5 (80%). The sensor-based figure is lower than the truth,
  so it is a conservative estimate.
