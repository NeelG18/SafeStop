# Side check: frozen v3 on the excluded 11-17 recordings

**Not part of v3's test score.** These four files were recorded at a winding road next to a
right-turn site (bike lane much wider than at the straight stop-sign site), and their earlier labels
and v2 results were seen during development. This check only shows how v3 copes with a wider lane.
Scoring uses only road users the team labels as **in the bike lane**.

Detector: `proj_stop_detection_v3_FROZEN_2026-11-26.py` (SHA-256 `d3972fa5…b7456`, checked).
Run 2026-11-26. Files and plots: `archive/excluded_11-17_winding_road/` (plots in `side_check_v3/`).

Sensor time = video time − offset (from each file's sync wave):

| File | Sync wave (sensor) | Sync wave (video) | Offset |
|---|---|---|---|
| 11-17 trial 1 | 4.30 s | 0:11.2 | 6.90 s |
| 11-17 trial 2 | 2.55 s | 0:10.0 | 7.45 s |
| 11-17 trial 3 | 3.25 s | 0:05.2 | 1.95 s |
| 11-17 trial 4 | 4.35 s | 0:07.3 | 2.95 s |

## v3 output (before corrected labels)

| File | Pass | Time (s) | Median | v3 detector | Baseline (≥ 3.6 s) |
|---|---|---|---|---|---|
| trial 1 | 1 | 15.05–16.85 | 86 cm | no stop (1.85 s) | no stop |
| trial 2 | 1 | 84.90–88.75 | 116 cm | probable stop (3.9 s) | stop |
| trial 2 | 2 | 215.75–216.10 | 98 cm | no stop | no stop |
| trial 3 | 1 | 36.20–37.20 | 83 cm | no stop | no stop |
| trial 3 | 2 | 81.45–84.75 | 114 cm | probable stop (3.35 s) | **no stop** |
| trial 3 | 3 | 95.20–96.55 | 84 cm | no stop | no stop |
| trial 3 | 4 | 155.45–162.85 | 77 cm | probable stop (7.45 s) | stop |
| trial 3 | 5 | 166.00–166.85 | 99 cm | no stop | no stop |
| trial 4 | 1 | 55.45–55.80 | 72 cm | no stop | no stop |

Ignored (strays, at-sensor, or beyond 150 cm): as listed in each file's run output; same as v2
except for verdicts above.

**Differences from v2 on these files** (threshold 1.65 → 2.5 s, baseline 1.65 → 3.6 s):
- trial 1 pass 1 (earlier labelled a bike stop, in view 1.85 s) is now **no stop**.
- trial 3 pass 2 (earlier labelled a slow car in the bike lane): detector still probable stop;
  baseline now no stop.

## Corrected in-lane labels (team, 2026-11-26) and scoring

Only road users the team marked as in the (wider) bike lane. Rolling stops count as no stop; a bike
with no stop label (trial 4, fast) counts as no stop.

| File | Sensor time (s) | Label | Sensor saw | v3 detector | Baseline |
|---|---|---|---|---|---|
| trial 1 | 14.3–17.1 | bike, **stop** | pass 1 (1.85 s) | **no stop ✗** | **no stop ✗** |
| trial 1 | 50.5–51.7 | bike, slow, no stop | 3 strays | no pass | no pass |
| trial 2 | 35.1–35.7 | bike, slow, no stop | 2 strays | no pass | no pass |
| trial 2 | 83.8–88.9 | bike, **stop** | pass 1 | probable stop ✓ | stop ✓ |
| trial 2 | 212.1–217.9 | bus turning into bike lane | pass 2 (98 cm) | no stop (non-bike pass) | no stop (non-bike pass) |
| trial 2 | 246.3–247.9 | person walking diagonally | nothing | no pass ✓ | ✓ |
| trial 2 | 260.4–263.3 | person near white line | nothing | no pass ✓ | ✓ |
| trial 2 | 271.6–275.3 | car on bike lane | 1 stray (200 cm) | no pass ✓ | ✓ |
| trial 2 | 275.6–276.4 | e-scooter | 1 stray | no pass ✓ | ✓ |
| trial 2 | 296.2–298.9 | bike, slow, no stop | 2 strays | no pass | no pass |
| trial 2 | 299.6–300.6 | bike, medium, no stop | after recording ended | not scored | not scored |
| trial 3 | 19.6–21.4 | car | pass beyond 150 cm | no pass ✓ | ✓ |
| trial 3 | 35.9–37.7 | bike, medium, no stop | pass 1 | no stop ✓ | no stop ✓ |
| trial 3 | 81.1–85.6 | car, slow, in bike lane | pass 2 (3.35 s, 114 cm) | **probable stop ✗** (false stop) | no stop (non-bike pass) |
| trial 3 | 95.1–97.4 | bike, slow, no stop | pass 3 | no stop ✓ | no stop ✓ |
| trial 3 | 155.6–158.6 | car on bike lane | joined into pass 4 | no pass | no pass |
| trial 3 | 158.1–165.3 | bike, slow, **stop** | pass 4 | probable stop ✓ | stop ✓ |
| trial 3 | 166.1–167.8 | bike, slow, no stop | pass 5 | no stop ✓ | no stop ✓ |
| trial 3 | 177.6–180.6 | car on bike lane | pass beyond 150 cm | no pass ✓ | ✓ |
| trial 4 | 55.5–56.6 | bike, fast, no stop | pass 1 | no stop ✓ | no stop ✓ |
| trial 4 | 60.5–60.8 | e-scooter | 3 strays | no pass ✓ | ✓ |
| trial 4 | 91.1–92.1 | bike, medium, no stop | 1 stray | no pass | no pass |
| trial 4 | 282.6–286.6 | bike, fast (stop not labelled), in front of car | nothing | no pass | no pass |

**v3 detector**

| Truth \ Said | Stop | No stop | No pass |
|---|---|---|---|
| Bike stopped (3) | **2** | 1 | 0 |
| Bike didn't stop (9) | 0 | **4** | 5 |
| Not a bike (10) | 1 | 1 | 8 |

**Baseline (in view ≥ 3.6 s)**

| Truth \ Said | Stop | No stop | No pass |
|---|---|---|---|
| Bike stopped (3) | **2** | 1 | 0 |
| Bike didn't stop (9) | 0 | **4** | 5 |
| Not a bike (10) | 0 | 2 | 8 |

| Measure | v3 detector | Baseline |
|---|---|---|
| In-lane bikes detected | 7/12 (58%) | 7/12 |
| Correct verdict on detected bikes | 6/7 | 6/7 |
| False stops | 1 (slow car) | 0 |
| Stop recall (bike stops called stop) | 2/3 | 2/3 |
| Stop precision (stop calls that were bike stops) | 2/3 | 2/2 |

**What it shows (wider lane, already-seen data, not a test score):**
- On in-lane bikes the two methods give identical verdicts. The only difference is the slow car,
  which the detector calls a probable stop (in view 3.35 s, steady distance) and the baseline
  doesn't (under 3.6 s).
- The missed stop (trial 1) was seen for only 1.85 s, under both thresholds. The wider lane puts
  bikes farther from the sensor with sparser echoes, so stops look shorter than at the straight site.
- Detection of in-lane bikes is 7/12, against 7/24 over every bike in these four files. All 12
  bikes the team now marks as outside the lane were missed, so most earlier misses were riders
  outside the lane area the sensor covers.

**Direction of errors vs the team's claim ("many cyclists don't stop"):**
- The false stop on the slow car pushes the stop count **up**, which works against the claim
  (conservative).
- The missed short stop pushes the stop count **down**, which works in favour of the claim (not
  conservative). One case each way here.
- Missed detections were all non-stopping bikes (5/5), so among detected bikes the stop share is
  inflated (2 of 7 detected vs 3 of 12 in-lane). Conservative for the claim.
