# Test results, version 2 (frozen detector, no tuning)

Detector: `proj_stop_detection_v2_FROZEN_2026-11-19.py`
(SHA-256 `f57c2040f10ade5c058d936b7d77532413e387bf8c1abb32b7a74865469aa093`).
Each file is run once. Predictions are recorded **before** labels; errors are reported, not fixed.
Version 1's test result (road trial 5) is in `archive/v1/proj_test_results.md`.

---

## road trial 9 stop sign

Run 2026-11-19 with frozen v2 (hash checked: `f57c2040…`). No background found, nothing outside
the bike lane.

| Pass | Time (s) | Median | v2 detector | Baseline |
|---|---|---|---|---|
| 1 | 26.15–28.10 | 82 cm | no stop (in view 2.00 s, but distance spread > 25 cm) | **stop** |
| 2 | 43.70–44.35 | 113 cm | no stop | no stop |
| stray | 31.85 | | ignored | |

Identical to v1's output on this file: neither v2 rule applies here. Detector and baseline
disagree on pass 1, so the label for pass 1 decides which method scores it.

**Labels (team, 2026-11-19):** pass 1 = bike, **rolling stop** (slowed hard, didn't stop);
pass 2 = bike, no stop. Scored with "rolling stop" = no stop (no full stop). No sync wave, so passes
are matched to labels in time order.

**Score:**

| Pass | Truth | v2 detector | Baseline |
|---|---|---|---|
| 1 | rolling stop (no stop) | no stop ✓ | stop ✗ (false stop) |
| 2 | no stop | no stop ✓ | no stop ✓ |

- Detection: 2 of 2 bikes.
- Stop accuracy on detected bikes: **detector 2/2, baseline 1/2.**
- False stops: detector 0, baseline 1.

**What it shows:** this is the rolling-stop case the method was meant for. The rider was in view
for 2.0 s, long enough for the time-only baseline to call it a stop. The detector rejected it
because the distance kept changing (spread > 25 cm): the bike kept moving. The spread rule was
added on development data (go-trial pass 3) and here it held up on unseen data.

---

## TEST 11-17 trial 4 (recorded 2026-11-17 15:25, 300 s, trigger < 200 cm, sensor at 6 in)

Run 2026-11-19 with frozen v2 (hash checked: `f57c2040…`). Sync wave at sensor 4.35 s.

| Pass | Time (s) | Median | v2 detector | Baseline |
|---|---|---|---|---|
| 1 | 55.45–55.80 | 72 cm | no stop (0.4 s) | no stop |

Ignored as stray echoes (fewer than 5 readings in a row), possibly bikes the sensor barely saw:

| Time (s) | Readings |
|---|---|
| 6.10–6.30 | 3, 183–190 cm |
| 60.25–60.45 | 3, 115–119 cm |
| 91.20 | 1, ~111 cm |
| 98.15 | 1, ~143 cm |
| 122.00–122.15 | 4, falling 254 → 74 cm (something crossing toward the sensor) |
| 242.05–242.10 | 2, 130–133 cm |

**Labels (team video log, 2026-11-19).** Sensor time = video time − 2.95 s (sync wave at sensor
4.35 s, video 0:07.3). Bike #2 lands on pass 1, confirming the alignment.

| # | Sensor time (s) | Label | Sensor saw | v2 detector | Baseline |
|---|---|---|---|---|---|
| 1 | 23.3–24.1 | bike, medium, no stop | nothing | **missed** | missed |
| 2 | 55.5–56.6 | bike, fast, no stop | pass 1 | no stop ✓ | no stop ✓ |
| 3 | 60.5–60.8 | e-scooter, fast (out of scope) | 3 strays | not counted | – |
| 4 | 91.1–92.1 | bike, medium, no stop | 1 stray | **missed** | missed |
| 5 | 98.5–99.2 | e-scooter, medium (out of scope) | 1 stray | not counted | – |
| 6 | 122.3–122.9 | bike, fast, no stop | 4 strays (254 → 74 cm) just before | **missed** | missed |
| 7 | 165.7–166.4 | bike, fast, no stop | nothing | **missed** | missed |
| 8 | 231.5–234.3 | bike, slow, **rolling stop** | nothing | **missed** | missed |
| 9 | 238.5–239.3 | bike, medium, no stop | nothing | **missed** | missed |
| 10 | 242.5–243.4 | bike, medium/fast, no stop | 2 strays just before | **missed** | missed |
| 11 | 282.6–286.6 | bike, fast, in front of a car (stop not labelled) | nothing | **missed** | missed |

Unlabelled: 3 strays at 6.1–6.3 s (183–190 cm), ignored.

**Score:**
- Detection: **1 of 9 bikes**. Three more (#4, #6, #10) gave 1–4 echoes, too few for a pass.
- Stop accuracy on detected bikes: detector 1/1, baseline 1/1.
- False stops: 0 and 0. No non-bike passes.
- The rolling stop (#8), the case the detector handles best, produced no echoes at all.

**What it shows:** the worst detection of any file. Most bikes here were medium or fast, crossed
the beam in under a second, and gave the 6 in sensor nothing to work with.

---

## Summary across held-out tests

| Test | Version | Bikes detected | Detector stop accuracy | Baseline stop accuracy | Detector false stops | Baseline false stops |
|---|---|---|---|---|---|---|
| road trial 5 | v1 | 1/1 | 1/1 | 1/1 | 2 (fixed object) | 3 |
| road trial 9 | v2 | 2/2 | 2/2 | 1/2 | 0 | 1 |

Small numbers: 3 bikes across two held-out files. Road trial 5 is development data for v2, so v2
has only one held-out file so far. These results support the method, but they can't establish an
accuracy rate. More unseen recordings would be needed for that.

---

## TEST 11-17 trial 2 (recorded 2026-11-17 15:13, 300 s, trigger < 200 cm, sensor at 6 in)

Run 2026-11-19 with frozen v2 (hash checked: `f57c2040…`). Sync wave at sensor 2.55 s
(ignored as an at-sensor obstruction).

| Pass | Time (s) | Median | v2 detector | Baseline |
|---|---|---|---|---|
| 1 | 84.90–88.75 | 116 cm | **probable stop** (in view 3.9 s, sparse echoes) | stop |
| 2 | 215.75–216.10 | 98 cm | no stop (in view 0.4 s) | no stop |

Ignored as stray echoes (fewer than 5 readings in a row), so not counted. Some may be bikes the
sensor barely saw:

| Time (s) | Readings |
|---|---|
| 35.6–35.75 | 2, ~115–120 cm |
| 213.45–214.10 | 2, 143–167 cm |
| 264.55–266.55 | 6 scattered, 143–153 cm |
| 273.50 | 2, ~200 cm |
| 275.60 | 1, ~95 cm |
| 297.05–297.50 | 2, ~115 cm |

**Labels (team video log, 2026-11-19).** Sensor time = video time − 7.45 s (sync wave at sensor
2.55 s, video 0:10.0). Confirmed by the team's note that the e-scooter is at sensor 275.6 s.

| # | Sensor time (s) | Label | Sensor saw | v2 detector | Baseline |
|---|---|---|---|---|---|
| 1 | 35.1–35.7 | bike, slow, no stop | 2 readings (stray) | **missed** | missed |
| 2 | 69.5–69.8 | bike, medium, no stop | nothing | **missed** | missed |
| 3 | 83.8–88.9 | bike, **stop** | pass 1, 3.9 s | probable stop ✓ | stop ✓ |
| 4 | 126.3–128.4 | bike, slow, no stop | nothing | **missed** | missed |
| 5 | 212.1–217.9 | bus turning right into the bike lane | 2 strays + pass 2 (98 cm, 0.4 s) | no stop (a non-bike pass, not a false stop) | no stop |
| 6 | 221.4–222.5 | bike, medium, no stop | nothing (team: "sensor did not detect") | **missed** | missed |
| 7 | 246.3–247.9 | person walking diagonally | nothing | ✓ not counted | ✓ |
| 8 | 260.4–263.3 | person walking near white line | nothing in that window | ✓ not counted | ✓ |
| 9 | 271.6–275.3 | car on the bike lane | 1 stray at ~200 cm | ✓ not counted | ✓ |
| 10 | 275.6–276.4 | e-scooter, fast (out of scope) | 1 stray at 94 cm | not counted | not counted |
| 11 | 296.2–298.9 | bike, slow, no stop | 2 readings (stray) | **missed** | missed |
| 12 | 299.6–300.6 | bike, medium, no stop | after recording ended (299 s) | not scored | not scored |

Unlabelled: 6 scattered readings at 143–153 cm, 264.6–266.6 s (between #8 and #9), ignored.

**Score:**
- Detection: **1 of 6 bikes** (#3). Bikes #1 and #11 gave 2 readings each, too few for a pass;
  #2, #4 and #6 gave nothing.
- Stop accuracy on detected bikes: detector 1/1 (probable stop), baseline 1/1.
- False stops: detector 0, baseline 0.
- Non-bike passes: 1 (the bus turning into the bike lane at 98 cm; called no stop, so it adds a
  false "no-stop bike" to any count). Pedestrians, the car and the scooter produced no passes.

**What it shows:** when the sensor sees a bike, the verdict is right, but at 6 in it misses most
bikes (5 of 6 here). Riders passing at slow or medium speed were invisible or gave 1–2 echoes.
A large vehicle entering the bike lane is detected and counted like a bike.

---

## Summary across held-out tests (updated 2026-11-19)

| Test | Version | Bikes detected | Detector stop accuracy | Baseline stop accuracy | Detector false stops | Baseline false stops | Non-bike passes |
|---|---|---|---|---|---|---|---|
| road trial 5 | v1 | 1/1 | 1/1 | 1/1 | 2 (fixed object) | 3 | 2 (fixed object) |
| road trial 9 | v2 | 2/2 | 2/2 | 1/2 | 0 | 1 | 0 |
| 11-17 trial 2 | v2 | 1/6 | 1/1 | 1/1 | 0 | 0 | 1 (bus) |
| 11-17 trial 3 | v2 | 4/7 | 4/4 | 4/4 | 1 (slow car) | 1 | 1 (slow car) |
| 11-17 trial 4 | v2 | 1/9 | 1/1 | 1/1 | 0 | 0 | 0 |
| **v2 total** | | **8/24 (33%)** | **8/8** | **7/8** | **1** | **2** | **2** |

Labelled bike stops in v2's tests: 3, of which 2 were detected and called stop; 1 was missed (it
stopped past the sensor). Labelled rolling stops: 2, of which 1 was detected and correctly called
no stop (the baseline called it a stop); 1 gave no echoes.

v2 classified every detected bike correctly; the baseline missed the rolling stop. Its one false
stop was a car moving slowly in the bike lane. But the sensor detected only a third of the bikes
(8 of 24), so detection, not classification, limits the result. Small sample: 24 bikes, 8
stop/no-stop decisions.

---

## Confusion matrices (v2 held-out tests)

Built by `proj_confusion_matrix_v2.py` from the labels above; plot: `proj_confusion_matrix_v2.png`.
36 labelled road users across road trial 9 and 11-17 trials 2–4. Rolling stops count as "didn't
stop". "No pass" = no pass produced (missed, stray echoes, or outside the bike lane). Bike #11 in
11-17 trial 4 had no stop label; it was fast, so it is counted as "didn't stop".

**v2 detector**

| Truth \ Said | Stop | No stop | No pass |
|---|---|---|---|
| Bike stopped | **2** | 0 | 1 |
| Bike didn't stop | 0 | **6** | 15 |
| Not a bike | 1 | 1 | 10 |

**Baseline (in view ≥ 1.65 s)**

| Truth \ Said | Stop | No stop | No pass |
|---|---|---|---|
| Bike stopped | **2** | 0 | 1 |
| Bike didn't stop | 1 | **5** | 15 |
| Not a bike | 1 | 1 | 10 |

| Measure | v2 detector | Baseline |
|---|---|---|
| Bikes detected | 8/24 (33%) | 8/24 |
| Correct verdict on detected bikes | 8/8 | 7/8 |
| Stop precision (called stop that really were bike stops) | 2/3 | 2/4 |
| Stop recall (bike stops called stop) | 2/3 | 2/3 |

The only cell where the two methods differ is the rolling stop in road trial 9.
