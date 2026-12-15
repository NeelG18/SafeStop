# Assumptions of the v2 stop detector

Applies to `proj_stop_detection_v2_FROZEN_2026-11-19.py` (SHA-256 `f57c2040…aa093`).
"Held up / broke on test data" refers to the v2 held-out tests in `proj_test_results_v2.md`.

## A. Scope and site

| # | Assumption | Basis | On test data |
|---|---|---|---|
| A1 | Only bicycles are of interest; scooters and other vehicles are out of scope. | Team decision (one scooter in development data, missed). | Scooters ignored, not scored. |
| A2 | One site: sensor on the curb top, ~6 in (15 cm) above the road, ~15 in before the stop sign, aimed straight across the bike lane. | Team setup. | Results apply only to this setup. |
| A3 | Riders stop with the bike in the beam (front wheel near the sensor). | First stop trial video. | **Broke once:** a rider stopped past the sensor and was missed. |
| A4 | The bike lane lies within 150 cm of the sensor. | Every labelled bike ≤ 126 cm; far objects ≥ 186 cm. | Held: 2 cars beyond 150 cm correctly ignored. |
| A5 | One road user is in the beam at a time. | Development data. | **Broke once:** a car and the bike in front of it were joined into one pass (the bike's verdict was still right). |

## B. Sensor and data

| # | Assumption | Basis | On test data |
|---|---|---|---|
| B1 | The sensor reports the distance to the nearest surface in its cone; a reading of 400 cm (or ≥ 380 cm) means nothing there. | HC-SR04 behaviour; logger saves no echo as 400 cm. | Held. |
| B2 | Readings arrive every 0.05 s (20 Hz) while something is detected. | Logger header (measured 20.00 Hz). | Held. |
| B3 | Bikes produce enough echoes at 6 in to be seen. | Implicit in the design. | **Broke most often:** only 8 of 24 bikes produced a pass. |
| B4 | Video and sensor clocks differ by a constant offset, found from the sync hand wave. | Wave visible in both. | Held (confirmed by team-noted readings in 3 files). |

## C. Forming passes

| # | Assumption | Basis | On test data |
|---|---|---|---|
| C1 | A distance that keeps echoing for ≥ 15 s, in ≥ 50% of those seconds (±2 cm), is a fixed object (post, bin, parked bike) and is removed. | Development: fixed objects held 19–60 s at 59–100% coverage; road users ≤ 11 s or ≤ 16% coverage. | No fixed objects appeared in v2's test files. |
| C2 | Echo gaps over 0.6 s split detections into fragments. | Initial choice. | — |
| C3 | Fragments ≤ 3.5 s apart that start within 25 cm of where the last ended belong to one road user. | Longest gap inside one labelled stopped bike: 3.25 s. | Mostly held; see A5. |
| C4 | A real road user gives at least 5 unbroken readings (0.25 s); fewer is a stray echo. | A bike at ~6 m/s still gives ~6 readings; empty-road control. | **Cost:** 7 missed bikes left 1–4 echoes and were discarded. |
| C5 | A pass with typical distance under 15 cm is something at the sensor (hand, obstruction). | Sync waves read 2–11 cm; real passes ≥ 32 cm. | Held (sync waves ignored). |

## D. Classifying a pass

| # | Assumption | Basis | On test data |
|---|---|---|---|
| D1 | **A stopped bike gives a flat reading:** within 1.5 cm over 0.5 s (11 readings), for more than 0.5 s = verified stop. | First stop trial: still windows ≤ 1.2 cm, moving ≥ 2.4 cm (sensor steps ~0.4 cm). | No verified stops in v2's tests; at 6 in, echoes are usually too sparse. |
| D2 | **When stillness can't be checked, long + steady means stopped:** in view ≥ 1.65 s with distance spread (IQR) ≤ 25 cm = probable stop. | 1.65 s is between the longest labelled no-stop (1.45 s) and shortest stop (1.85 s); stops had IQR ≤ 13 cm, an angled no-stop 47 cm. | Held: 2 of 2 detected stops caught, rolling stop correctly rejected. **Broke once:** a car moving slowly in the bike lane looked like a stopped bike. |
| D3 | A moving bike changes distance (or is in view briefly); a slow rider at a constant distance would look like a stop. | Physical reasoning. | Not tested directly; the one detected rolling stop drifted and was caught. |
| D4 | Anything stopped or held ≥ 15 s is a stationary object, not a stop; nobody waits that long. | Team decision; longest real stop ~11.6 s. | Not triggered. |
| D5 | Rolling stops count as "no stop" (the rider must fully stop). | Stop-sign rule. | Applied in scoring. |
| D6 | Every pass is a bicycle (nothing separates pedestrians or vehicles inside 150 cm). | Known gap. | **Broke twice:** a bus (no stop) and a slow car (stop) were counted as bikes. |
| D7 | The stillness window counts 11 consecutive echoes, not 0.5 s of time; with dropouts it spans longer, making verified stops stricter. | Design choice (a time window could hold 2–3 readings and create false verified stops). | — |

## E. Baseline

| # | Assumption | Basis |
|---|---|---|
| E1 | The simple comparison is "stop if in view ≥ 1.65 s", using the same passes and the same time threshold, without stillness or spread checks. | Frozen alongside the detector. |

## F. Evaluation

| # | Assumption | Basis |
|---|---|---|
| F1 | Video labels are ground truth. | Team review of video. |
| F2 | Test files were never used to set any rule or threshold in v2. | Freeze with fingerprint before running; road trial 5 moved to development once its labels were seen. |
| F3 | Where a file has no sync wave (road trials 5, 9), passes are matched to labels in time order. | Only one plausible match each. |
| F4 | A bike with no stop label (11-17 trial 4, #11, fast) is counted as "didn't stop". | Judgment call. |
| F5 | 24 bikes and 8 classified decisions are enough to show the method is promising, not to state an accuracy rate. | Sample size. |

## G. Speed estimate (secondary, not validated)

| # | Assumption |
|---|---|
| G1 | Bike length 1.75 m (range 1.6–1.9 m shown), wheel radius 0.34 m (700c). |
| G2 | Beam about 15° wide (±7.5°). |
| G3 | Speed falls steadily into a stop and rises steadily out of it; constant through a pass without a stop. |
| G4 | The bike stops with its front axle in line with the sensor. |
