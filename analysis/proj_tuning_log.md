# Stop-detector tuning log (development data only)

Script: `proj_stop_detection.py`. Each entry: the detector's prediction made **before** seeing labels,
the team's labels, what was wrong, and any change made (with reason). Test-session files are
never tuned on and are not logged here.

Settings at start of log (2026-11-18): NO_ECHO_CM 380, EVENT_GAP_S 0.6, MIN_EVENT_SAMPLES 3,
WINDOW_S 0.5, STILL_RANGE_CM 1.5, NOISE_STILL_S 15, bike 1.75 m / wheel r 0.34 m / beam ±7.5°.

---

## 11-16 trial 2 (recorded 2026-11-16 19:08, 300 s, trigger < 200 cm)

**Bug found before prediction:** the sample interval `dt` was the median gap between *all* rows.
This file is mostly 1 Hz idle rows, so `dt` came out as 1.0 s, the stillness window shrank to one
reading and times-in-beam were wrong. Fix: `dt` = median of gaps < 0.5 s (the 20 Hz rows).
Not a tuning change. Re-ran all 5 earlier files: verdicts unchanged.

**Detector prediction (after bug fix, before labels):**

| Pass | Time (s) | Distance | Detector verdict |
|---|---|---|---|
| 1 | 5.35–5.60 | 2–16 cm | no stop (in view 0.30 s) |
| 2 | 212.70–212.80 | ~186 cm | no stop (in view 0.15 s) |
| strays | 211.10, 211.85, 213.95 | 186–191 cm | ignored (< 3 readings each) |

**Manual read (analyst, before labels):**
- 5.35–5.60 s: readings 2–16 cm are closer than anything on the road can be. Likely the sync hand
  wave or someone touching the sensor, so not a road user. The detector wrongly counts it as a pass.
- 211.1–214.0 s: 8 scattered readings at 186–191 cm over ~3 s, right at the 200 cm trigger edge,
  mostly no-echo in between. Probably **one** object about 1.9 m away with weak echoes; the detector
  splits it into 3 strays + a 0.15 s pass, so its "no stop" verdict is not meaningful. Stop status
  can't be judged from this data. If this recording was an empty-road control, it is a false alarm.

**Labels from team:** empty-road control. Nothing in the bike lane for the whole recording.

**Score:** 2 false alarms in 300 s (the 5 s one is the team's sync hand wave, used to align sensor
and video, confirmed; the 211–214 s one is something faint ~1.9 m away, cause unknown).
Sync waves are a data-collection step only and won't necessarily happen in deployment, so the
detector just needs to ignore them; no sync-detection feature added.

**Changes (2026-11-18):**
1. `MIN_EVENT_SAMPLES` 3 → 5. Physical basis, not fitted: a 1.75 m bike at 6 m/s (fast cyclist)
   stays in view >= 0.3 s = 6 readings at 20 Hz, so fewer than 5 readings can't be a bike pass.
   Removed both false alarms (the hand wave had 4 readings; the 186 cm fragment had 3).
2. New `MIN_PASS_CM = 15`: a pass whose median reading is under 15 cm is something at the sensor
   face, not a road user. Every real pass so far has median >= 43 cm. Not triggered by this file
   (rule 1 caught the wave first); kept for longer waves or obstructions.

**After changes:** 0 false alarms in this file. All 5 earlier files: verdicts unchanged.

**Open issue (not changed):** a faint object at the edge of range gets broken into fragments by
echo dropouts. If a real far-side rider does this, they will be missed entirely. Watch for it.

---

## 11-16 trial 1 (recorded 2026-11-16 18:52, 300 s, trigger < 200 cm)

**Detector prediction (before labels):** 7 passes, 9 stray echoes ignored.

| Pass | Time (s) | Median | Detector verdict |
|---|---|---|---|
| 1 | 82.05–83.10 | 112 cm | no stop |
| 2 | 113.25–114.20 | 89 cm | no stop |
| 3 | 116.60–117.00 | 113 cm | no stop |
| 4 | 189.65–190.60 | 70 cm | no stop |
| 5 | 191.25–194.75 | 76 cm | no stop |
| 6 | 220.20–220.50 | 89 cm | no stop |
| 7 | 243.25–246.40 | 32 cm | **stopped** 2.25 s (243.75–246.00) |
| strays | 19.45, 20.30 (sync wave); 105.45–115.35 (5 strays); 142.85; 166.15 | | ignored |

**Manual read (analyst, before labels).** The detector fragments road users whose echoes keep
dropping out (mostly the ones ~1 m or more away), so it over-counts passes and can't test stillness.
Grouping by eye:

| Event | Time (s) | Distance | Analyst guess |
|---|---|---|---|
| A | 19.45–20.30 | 8–11 cm | sync wave |
| B | 82.05–83.10 | ~110–115 cm | ride-through (~1 s in view) |
| C | 105.45–117.00 | ~105–113 cm (briefly 86–91) | **one** road user in view ~11.5 s, very sparse echoes. That long presence suggests a stop or very slow ride, but stillness can't be checked. Detector splits it into 5 strays + passes 2–3, all "no stop". |
| D | 142.85–143.20, 166.15–166.20 | 112–123 cm | 2 readings each: something brief and faint, or noise |
| E | 189.65–194.75 | 60–80 cm | **one** road user in view ~5 s (detector passes 4–5). Readings flip between ~60 and ~78 cm, like two surfaces taking turns in the beam. Slow: rolling stop, or a stop with sway. |
| F | 220.20–220.50 | ~89 cm | fast ride-through (0.35 s) |
| G | 243.25–246.40 | ~32 cm | full stop ~2.2 s, close to the sensor |

**Labels from team** (video; sensor time = video time + 8.15 s, from the sync wave at
sensor 19.45 s / video 0:11.3; confirmed by events B and C landing on labelled bikes):

| # | Video | Sensor time (s) | Label | Sensor saw | Detector verdict (before tuning) |
|---|---|---|---|---|---|
| 1 | 0:45.8 | ~54 | scooter, fast, no stop | **nothing** | missed |
| 2 | 0:55.5 | ~64 | bike, slow, no stop | **nothing** | missed |
| 3 | 1:13.7–1:15.1 | 82.0–83.4 | bike, slow, no stop | B, ~112 cm | no stop ✓ |
| 4 | 1:34.9–1:49.4 | 103.2–117.6 | bike, **stop** | C, sparse ~108 cm | no stop ✗ (fragmented) |
| 5 | 2:10.6–2:15.4 | 138.8–143.6 | bike, **stop** | 2 readings | ignored ✗ |
| 6 | 2:37.6–2:38.8 | 165.8–167.0 | bike, **stop**, in front of sensor | 2 readings | ignored ✗ |
| 7 | 3:01.5–3:07.2 | 189.7–195.4 | bike, **stop** | E, 60–80 cm | no stop ✗ (two-surface flicker) |
| – | 3:23.0 | ~211 | foliage falls in view | nothing | ✓ |
| 8 | 3:32.0–3:32.5 | 220.2–220.7 | person walking | F, ~89 cm | counted as a no-stop pass ✗ (not a vehicle) |
| – | 3:49 | ~237 | leaf dropped in front of sensor | nothing | ✓ |
| 9 | 3:55–3:58.8 | 243.2–247.0 | person standing | G, ~32 cm | **stopped** ✗ (false alarm: pedestrian) |
| 10 | 4:35.8–4:36.4 | 284.0–284.6 | bike, medium, no stop | **nothing** | missed |
| 11–12 | 5:01.8, 5:12.3 | ~310, ~320 | bike medium no stop; bike rolling stop | after recording ended (299 s) | not scored |

**Score before tuning:** 8 vehicles in the recording, only 3 detected as passes. 4 real stops, 0 caught.
The only "stop" was a pedestrian. Falling foliage and a dropped leaf were correctly ignored.

**Diagnosis:**
- **Detection is the main problem, not classification.** 5 of 8 vehicles gave 0–2 readings, including
  a bike stopped *directly in front of the sensor* (#6). Pedestrians (legs) gave solid echoes. The
  beam is probably missing the bikes (aimed too high or low, or tilted), or riders were beyond the
  200 cm trigger distance. Tuning can't fix readings that don't exist; this needs a setup fix.
- **Fragmentation:** sparse echoes split one bike into several pieces (#4).
- **Stillness fails on real stops at this range:** stopped bikes at ~1 m gave readings scattered by
  ±5 cm (#4) or flicking between two surfaces 60/78 cm (#7), so the 1.5 cm test never passes.
- **Pedestrians look like vehicles.** Nothing in the method separates them.

**Changes (2026-11-18):**
1. Fragment merging: consecutive fragments join if the gap is <= 3.5 s (`MERGE_GAP_S`; the
   largest gap inside labelled bike #4 was 3.25 s) and the next one starts within 25 cm
   (`MERGE_DIST_CM`) of where the last one ended. End-to-start, not medians: medians wrongly
   merged go-trial passes 3 and 4 (one ends ~137 cm, the next starts ~81 cm).
2. A merged pass still needs one unbroken fragment of >= 5 readings, so stray echoes alone never
   add up to a road user (otherwise the empty-road control's 211 s fragments became a pass).
3. New verdict tier **PROBABLE STOP**: no verified stillness, but in view >= 3.0 s
   (`DWELL_STOP_S`). Basis: a 1.75 m bike clearing the beam in 3 s averages under ~0.6 m/s.
   Labelled no-stops so far were in view <= 2.1 s; labelled stops 5.2 and 11.6 s. This is the
   time-in-view baseline built into the method, kept as a separate tier so verified and
   unverified stops stay distinguishable.

**After changes:** #4 and #7 are PROBABLE STOP ✓; #3 still no stop ✓. Still wrong: 5 vehicles
undetected (hardware), pedestrian #9 = STOPPED, pedestrian #8 = a pass. All 6 earlier files:
verdicts unchanged, empty-road control 0 passes.

**Open:** pedestrian rejection needs site geometry (sensor-to-curb and bike-lane distances).

---

## Site geometry and scope (team, 2026-11-18)

- Sensor sits on top of the curb, about **6 in (15 cm) above the road**, aimed across the road.
- About **15 in (38 cm) upstream of the stop sign**, so a rider stopping at the sign has the
  front wheel roughly in the beam.
- **Scope decision:** claims cover **bicycles only**. Scooters are excluded (1 scooter in the data, missed).

**Likely cause of the trial 1 misses:** at 15 cm the beam crosses a bike's wheels through the
lower spokes, mostly open air (the rim bottom is ~3 cm up, the hub ~34 cm), and below the frame and
chainring. A pedal or shoe at the bottom of the stroke is the only solid target, which fits the
sparse readings and the 60/78 cm flicker. People's feet and ankles at 15 cm are solid targets, which
fits pedestrians giving dense echoes. Not yet confirmed: needs a parked-bike check at 15 cm vs
hub height.

**Decision (team, 2026-11-18):** keep the sensor at 6 in for the test session. Low detection of
bikes at curb height is reported as a known limitation and failed case, with raising the sensor
to hub height as the top recommendation. The test session should report the **detection rate**
(bikes with a pass / bikes on video) separately from stop accuracy on the bikes that were detected.

---

## 11-17 trial 1 (recorded 2026-11-17 15:11, 60 s, trigger < 200 cm, sensor at 6 in)

**Detector prediction (before labels):**

| Event | Time (s) | Readings | Detector verdict | Analyst read |
|---|---|---|---|---|
| A | 1.45 | 1 reading, 196 cm | stray, ignored | noise or something far |
| B | 4.30–5.30 | 13 readings, 3–6 cm | at-sensor obstruction, ignored | sync wave |
| C | 15.05–16.85 | ~17 readings, flicking between ~110 and ~84 cm | **no stop** (in view 1.85 s) | a bike riding through, fairly slowly; the two levels look like two parts of the bike |
| D | 51.15–51.65 | 3 readings, 96–113 cm | stray, ignored | probably a bike the sensor barely saw (like trial 1's misses); stop status unknown |
| E | 57.50–59.25 | 4 readings, 170–185 cm | stray, ignored | something faint ~1.8 m away (far side of the lane?) for ~1.75 s |

**Labels from team** (sensor time = video time − 6.9 s, from the sync wave at sensor 4.3 s /
video 0:11.2):

| Video | Sensor (s) | Label | Sensor saw | Detector (before tuning) |
|---|---|---|---|---|
| 0:21.2–0:24.0 | 14.3–17.1 | bike, **stop** | C: 1.85 s, 15 readings, flicking 84/110 cm | no stop ✗ |
| 0:57.4–0:58.6 | 50.5–51.7 | bike, slow, no stop | D: 3 readings | ignored: detection miss |
| – | 1.45, 57.5–59.25 | nothing on video | A, E | ignored ✓ |

**Diagnosis:** stillness can't work here (readings span 83–112 cm). Comparing with the labelled
slow no-stops, only time in view separates them:

| Pass | Label | In view | Fill (readings / possible) | Spread (IQR) |
|---|---|---|---|---|
| 11-17 C | stop | 1.85 s | 41% | 13.2 cm |
| 11-16 #3 | slow, no stop | 1.10 s | 27% | 3.3 cm |
| go-return pass 2 | no stop (trial name) | 1.45 s | 93% | 11.9 cm |
| go pass 3 | unlabelled | 2.10 s | 90% | 46.9 cm |

**Change (2026-11-18):** `DWELL_STOP_S` 3.0 → **1.65 s**, halfway between the longest labelled
no-stop (1.45 s) and this stop (1.85 s).

**After change:** 11-17 C = PROBABLE STOP ✓. All other labelled passes unchanged.
Side effect: **go trial pass 3 (2.10 s, unlabelled) flips to PROBABLE STOP.** It is in a "go"
trial, so it may be a false alarm; its distance rose steadily 56 → 150 cm, so it may not even be
a bike. Waiting on label.

**Caution:** the margin is thin (0.2 s on each side) and rests on one stop. On the test data,
expect some slow ride-throughs to be called probable stops and some quick stops to be missed. This
threshold is the method's main uncertainty and should be named as such in the report.

**Label for go pass 3 (team):** no stop. So time in view alone fails: a no-stop (2.10 s) was in
view longer than a stop (1.85 s).

**Second feature checked: distance spread (IQR) over the pass.**

| Pass | Label | IQR |
|---|---|---|
| 11-17 C | stop | 13.2 cm |
| 11-16 #4 | stop | 6.7 cm |
| 11-16 #7 | stop | 12.1 cm |
| stop trial / road 10 p1 / go-return p3 | stop (stillness-verified) | 3.1–4.2 cm |
| go pass 3 | no stop | **46.9 cm** (distance rose 56 → 150) |
| go-return p2, 11-16 #3 | no stop | 11.9, 3.3 cm |

**Change (2026-11-18):** new `DWELL_IQR_CM = 25`. A PROBABLE STOP now also needs IQR <= 25 cm.
Basis: a stopped bike holds its distance from the curb; something moving across or away at an
angle doesn't. 25 cm matches the fragment-merging tolerance and sits between every stop (<= 13 cm)
and go pass 3 (47 cm).

**After change:** go pass 3 = no stop ✓; 11-17 C, 11-16 #4, #7 still PROBABLE STOP ✓. Every
labelled pass in development data is now correct, apart from detection misses (hardware) and
pedestrians (no rule).

**Current scorecard, development data, bikes only:** 5 labelled stops on detected bikes, 5
caught (2 verified, 3 probable). 5 labelled no-stops on detected bikes, 5 correct. Detection
misses at 6 in: 6 of 9 bikes in the 11-16/11-17 road sessions. Pedestrians: 1 false stop, 1
false pass. Empty road: 0 false alarms.

---

## Consistency fix: 15 s noise rule for probable stops (2026-11-18)

Gap: the 15 s stationary-object rule only checked stillness-verified time. A parked object with
sparse echoes (no verified stillness) held in view for 15 s or more would have become a
PROBABLE STOP. Change: a probable stop held in view >= `NOISE_STILL_S` (15 s) is now a
STATIONARY OBJECT (noise), not counted. This applies the team's existing 15 s decision; it is
not new tuning.

Checks: a synthetic sparse object (~100 cm, 50% dropouts, ±4 cm jitter, 20 s) is now noise
(was a probable stop). All 8 real files: verdicts unchanged (longest probable stop is 11.6 s).

Decided not to change: the stillness window counts 11 consecutive echoes, not 0.5 s of time.
With dropouts it spans longer, so verified stops get stricter and sparse passes fall to the
probable-stop rule. A time-based window could hold only 2–3 readings during dropouts and create
false verified stops. Documented as an assumption.

---

## FROZEN (2026-11-18)

Added the simple baseline (stop if in view >= 1.65 s) to the printed output, then froze a
read-only copy: `proj_stop_detection_FROZEN_2026-11-18.py`, SHA-256
`bcb4b42b021551f4e55dc51f857ad62986d028ef6925f8b760a34a2f76220947`. Settings and the test-scoring
plan are in `proj_frozen_settings.md`. On development data the baseline differs from the detector
on one pass (go pass 3: baseline "stop", label no stop). No further tuning; test files are not
logged here.

---

## UNFROZEN for version 2 (2026-11-19)

Team decision after the first test result: the v1 detector made 2 false stops on a fixed object
in TEST road trial 5, so development reopens. The v1 test results in `proj_test_results.md` stand
as reported and are not rewritten.

Data reassignment, so the next test stays honest:
- `TEST road trial 5 stop sign.csv` moves to **development** (its labels have been seen).
- `road trial 9 stop sign.csv` stays **test**. Its v1 output was seen but no labels; it is not
  run during v2 development.
- v2 is evaluated on road trial 9 plus new, unseen recordings.

### v2 change 1: fixed-background removal

Problem (TEST road trial 5, now development): a fixed object at ~61 cm echoed on and off for the
whole recording. Gaps split it into chunks under 15 s, so two chunks became false stops.

Measured on all 9 development files: background objects (trial 6 post and parked bike, trial 5
object) recur at one distance for 19–60 s with echoes in 59–100% of those seconds. Real road users
last <= 11 s at one distance (longest: go-return stop) or recur sparsely (<= 16% of seconds, e.g.
different bikes at the same lane position).

Rule: a distance (±2 cm, `BG_TOL_CM`) recurring for >= 15 s (`BG_SPAN_S`, same as the stationary
rule) with echoes in >= 50% of those seconds (`BG_COVER`) is background. Its readings are dropped
between its first and last appearance, before passes are formed.

### v2 change 2: bike-lane distance cutoff

Removing background exposed far objects in trial 6 (turning car ~195 cm, far-lane glimpses
~314 cm), which became probable stops. Every labelled bike so far has median <= 126 cm; every
far object >= 186 cm. New `MAX_PASS_CM = 150` (about a bike lane's width): passes with median
beyond it are outside the bike lane and ignored.

### v2 results on development data

| File | v1 | v2 |
|---|---|---|
| TEST road trial 5 | 1 real stop ✓ + 2 false stops | 1 real stop ✓ (verified, 6.5 s still), 0 false stops; 1 short no-stop pass at 54 s (unlabelled) |
| road trial 6 | whole file = noise | no passes: post + parked bike removed as background, car (195 cm) and far glimpses (314 cm) outside bike lane |
| 7 other files | — | unchanged |

Known cost: in trial 6 the team's own stop merges into the parked-bike background (it stopped and
stayed), so that stop isn't counted. Consistent with the 15 s rule: a bike that stops and stays is
indistinguishable from one placed there.

Still not fixed: pedestrians (11-16 #8 walking = pass, #9 standing = false stop) and detection
misses at 6 in (hardware).

### File reorganization (2026-11-19)

- v1 frozen script, its settings, v1 test results and v1 plots moved to `archive/v1/`
  (frozen script SHA-256 unchanged).
- `TEST road trial 5 stop sign.csv` renamed `road trial 5 stop sign.csv` (now development data;
  contents unchanged). Plot regenerated with v2.
- Stale `proj_11-16_trial_2.png` (from before the empty-road fixes) moved to `archive/stale_plots/`.
- Clean summary of the whole history: `proj_evaluation_history.md`.

---

## FROZEN v2 (2026-11-19)

Checked first: v2 on all 9 development files matches the results above (road trial 9 not run).
Froze a read-only copy: `proj_stop_detection_v2_FROZEN_2026-11-19.py`, SHA-256
`f57c2040f10ade5c058d936b7d77532413e387bf8c1abb32b7a74865469aa093`. Settings, test data and the
scoring plan are in `proj_frozen_settings_v2.md`. No further tuning. v2 test results go in
`proj_test_results_v2.md`.

---

## 11-17 data excluded; v3 draft (2026-11-26)

**Team finding:** all 11-17 recordings (11-17 trial 1, TEST 11-17 trials 2–4) were made at a
winding road next to a right-turn site, where the bike lane is much wider than at the straight
stop-sign site. They are invalid for this study. 11-16 and earlier recordings are valid.

**Files moved** (not deleted) to `archive/excluded_11-17_winding_road/`: the four CSVs and their
plots. v2's frozen script (SHA-256 unchanged, `f57c2040…`), settings, test results, confusion
matrix and assumptions moved to `archive/v2/`. Those v2 test results are kept as a record but are
no longer valid evidence, because three of v2's four test files were 11-17.

**What 11-17 had influenced:** `DWELL_STOP_S` was lowered 3.0 → 1.65 s because of the 11-17 trial 1
stop (in view 1.85 s). The likely reason it was so short is the wider lane: bikes were farther away
and gave sparser echoes. Every other setting had support from valid files.

**v3 draft change:** `DWELL_STOP_S` back to **3.0 s**, sitting between the longest valid labelled
no-stop (2.10 s, go pass 3; also 2.00 s, road trial 9 rolling stop) and the shortest valid
probable stop (5.15 s, 11-16 #7). Nothing else changed. The baseline uses the same 3.0 s.

**Data roles for v3 (draft and final):** road trial 9 moves to development (its labels have been seen). All new
straight-site recordings are test data.

**v3 draft on the 9 valid development files:** every labelled pass correct. Detector and baseline agree on
every pass, so on valid data so far the stillness and spread checks haven't shown an advantage over
time-in-view alone.

## v3 draft frozen (2026-11-26; withdrawn before testing, see next entry)

Read-only copy `proj_stop_detection_v3_FROZEN_2026-11-26.py`, SHA-256
`c500e73eec3cdb16e6e3f06bb80491f14fdd5b2464105e558d9e0940f15cd1d2`. Settings and scoring plan in
`proj_frozen_settings_v3.md`. Results go in `proj_test_results_v3.md`.

---

## v3 draft withdrawn before testing; probable-stop threshold re-derived (2026-11-26)

The v3 draft (frozen earlier today at 3.0 s) was withdrawn before any test file was run, so no
test result is affected. Its files are in `archive/v3_withdrawn/`. Instead of reverting to the old 3.0 s, the
threshold was re-derived from the valid development data with `proj_threshold_sweep.py`.

**Labelled bike passes used (15, all valid files):** 10 no-stops, 5 stops (3 with verified
stillness, 2 that needed the probable rule: 11-16 #7 at 5.15 s and #4 at 11.6 s). Excluded: 11-17
files, unlabelled passes (road trial 5 pass 2, road trial 10), and non-bikes (11-16 pedestrians).

| Truth | In view (s) | IQR (cm) |
|---|---|---|
| no stop ×8 | 0.65–1.45 | 1.9–19.4 |
| no stop (road trial 9 rolling stop) | 2.00 | 31.4 |
| no stop (go pass 3) | 2.10 | 46.9 |
| stop (probable) | 5.15, 11.60 | 12.1, 6.7 |
| stop (verified) | 7.70, 8.90, 11.20 | 2.3–4.2 |

**Sweep result (0 errors):**
- Detector (verified, or in view >= T with IQR <= 25 cm): any T above 1.45 s and up to 5.15 s. The
  two longest no-stops (2.00, 2.10 s) are already rejected by the spread check.
- Baseline (in view >= T only): any T above 2.10 s and up to 5.15 s.

**Choice:** the midpoint of each zero-error range, which leaves the widest margin on both sides:
- `DWELL_STOP_S` = **3.3 s** (detector; ~1.85 s margin each side).
- New `BASELINE_DWELL_S` = **3.6 s** (baseline; ~1.5 s margin each side). The baseline gets its own
  best threshold from the same data so the comparison is fair.

In view >= 3.3 s means an average speed through the beam under roughly 0.6 m/s (~2 km/h).

**Caveat:** the upper edge rests on a single probable stop (5.15 s). Any threshold from about 1.5 to
5.1 s fits the development data equally well, so the exact value is a choice, not a measurement.

**After change:** all 9 valid files give the same verdicts as before; detector and baseline agree
on every labelled pass. Not frozen yet.

**Team choice (2026-11-26):** `DWELL_STOP_S` = **2.5 s** instead of the 3.3 s midpoint, leaning
toward catching short stops (margins: 1.05 s above the longest steady-distance no-stop, 2.65 s below
the shortest stop). `BASELINE_DWELL_S` stays at its own best, 3.6 s. All 9 valid files unchanged;
detector 15/15, baseline 15/15.

## FROZEN v3, final (2026-11-26)

This is the only v3 that has ever been run on test data.

Read-only copy `proj_stop_detection_v3_FROZEN_2026-11-26.py`, SHA-256
`d3972fa5760540f96d34a4a9f70f2e28e72c59548ceb83aa46463e8fd36b7456`. Settings and scoring plan in
`proj_frozen_settings_v3.md`. Results go in `proj_test_results_v3.md`.

---

## Development-data confusion matrix for frozen v3 (2026-11-26)

`proj_confusion_matrix_dev_v3.py` → `proj_confusion_matrix_dev_v3.png`. 26 labelled road users in 7
development files (unlabelled passes in road trials 5 and 10 not tabulated; the empty-road control
has no road users and 0 passes). Shows fit on the data v3 was tuned on, not test accuracy.

| | v3 detector | Baseline (≥ 3.6 s) |
|---|---|---|
| Bikes detected | 15/20 | 15/20 |
| Correct on detected bikes | 15/15 | 15/15 |
| Stop recall / precision | 5/8, 5/6 | 5/8, 5/5 |
| False stops | 1 (person standing still, 11-16 trial 1) | 0 |

The three missed stops: two bikes that gave 2 readings (11-16), and the team's bike in road trial 6
that stopped and stayed, removed with the background.

---

## Split robustness check (2026-11-26, secondary analysis)

`proj_split_robustness.py`: pools the 20 labelled, detected bike passes (6 stops) from all 9 valid
labelled files (development + v3 test), re-splits the files, re-chooses both thresholds from the
training files by the v3 rule (midpoint of the fewest-error range) and scores the held-out files.
Frozen v3 is unchanged; this only asks whether the split mattered.

- Leave one file out (9 splits): detector 0/20 held-out errors, baseline 0/20.
- Every 3-file hold-out (84 splits): detector 100% held-out accuracy in every split (threshold
  chosen 3.10–4.75 s). Baseline 98.8% on average, with errors in 7 splits (8%): whenever both
  shorter stops (11-16 trial 1, 5.15 s; road trial 4, 4.60 s) are held out, it learns only from
  long stops (≥ 7.7 s), picks ~4.9 s and misses road trial 4's 4.60 s stop. The detector catches
  that stop by stillness regardless of its time threshold.
- Detection rate does depend on the split (development 15/20 bikes vs test 5/14), because the
  close-range perpendicular trials are easier to detect than the roadside setup, not because of
  any tuned setting.

**Update (team decision, 2026-11-26): unlabelled development passes are assumed correct.** Road
trial 5 pass 2 (no stop, 0.8 s) and road trial 10 passes 1–3 (verified stop 4.95 s; no stops 0.7 s,
1.1 s) are added as bikes with the method's verdict as truth, in the development matrix, the
threshold sweep and the split check.

- Development matrix (30 road users, 8 files): detector and baseline both 19/19 correct on detected
  bikes; detector 1 false stop (person standing), baseline 0.
- Threshold sweep (19 passes): detector error-free range unchanged (1.45–5.10 s). Baseline range
  narrows to 2.10–4.95 s (midpoint 3.52 s); the frozen 3.6 s is still inside it. Frozen v3 and its
  test result are unchanged.
- Split check (24 passes, 10 files): detector 100% held-out accuracy in every split; baseline errors
  now in 1 of 84 splits (was 7), still the road trial 4 4.60 s stop.
- Caveat: assuming the method is right on these passes can only make it look better; they are all
  clear-cut (one long verified stop, three short passes).
