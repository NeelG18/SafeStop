# SafeStop

**Do cyclists come to a full stop at Stanford stop signs, and can a cheap ultrasonic sensor measure that without recording anyone's identity?**

SafeStop is a curb-mounted HC-SR04 ultrasonic sensor plus a rule-based detector that reads the
sensor's distance trace and calls each bike pass a *stop* or a *roll-through*. It records only
distances, never images, so no one passing it can be identified.

Neel Gonugunta and Maple Serngadichaivit · Stanford CEE 54N · fall 2026 ·
[Case study](https://neelg18.github.io/safestop.html)

## Results (held-out test data)

The detector was frozen (SHA-256 below) and run **once** on six recordings it had never seen. We
wrote down its predictions before comparing them with labels from video.

| | |
|---|---|
| Cyclists who rolled through (video ground truth) | 13 of 14 |
| Precision: detected passes classified correctly | 5 of 5 (100%) |
| Recall: bikes detected at all | 5 of 14 (36%) |
| False alarms (non-bikes, empty-road control) | 0 |

![Confusion matrices for the frozen detector and the 3.6 s baseline](analysis/proj_confusion_matrix_v3.png)

The analysis works, and the hardware is the limit. Every detected bike was classified correctly,
but the curb-mounted sensor caught only about a third of the bikes. All the missed bikes were
non-stoppers, so the measured non-stop rate (80%) understates the true rate (93%). A simple
baseline, "stop if in view for at least 3.6 s", tied the detector on the test data.

## How it works

```
HC-SR04 (curb, 6 in up, aimed across the bike lane)
   │ trig pin 9 / echo pin 10, 20 Hz
Arduino Uno ── USB, 115200 baud ──▶ recorder (Python) ──▶ <trial>.csv ──▶ stop detector
```

- **Recorder:** caps the range at 2 m (the width of the bike lane). It keeps full-rate readings
  from 0.5 s before to 0.5 s after each detection, and 1 reading/s otherwise.
- **Detector rules** (`analysis/proj_stop_detection_v3_FROZEN_2026-11-26.py`):
  1. Drop fixed background: a distance that recurs for 15 s or more is debris or a parked object.
  2. Group readings into passes: join echo fragments, and drop stray echoes (fewer than 5
     readings), anything within 15 cm of the sensor, and anything beyond 150 cm.
  3. Classify each pass. It's a **verified stop** if it stays flat within 1.5 cm for more than
     0.5 s, and a **probable stop** if it's in view for at least 2.5 s with less than 25 cm of
     spread. Otherwise it's **no stop**. Anything still for 15 s or more is a stationary object.

## Repository layout

| Path | What |
|---|---|
| `hardware/ultrasonic_logger/ultrasonic_logger.ino` | Arduino sketch: samples the HC-SR04 at 20 Hz and streams it over serial |
| `hardware/ultrasonic_record.py` | Recorder: saves event windows to `<trial>.csv` (needs pyserial) |
| `hardware/README.md` | Wiring, placement and how to record a trial |
| `analysis/proj_stop_detection_v3_FROZEN_2026-11-26.py` | The frozen detector used for the test results (read-only) |
| `analysis/proj_stop_detection.py` | Working copy (identical to v3) |
| `analysis/*.csv` | Every valid sensor recording: 9 development files and 6 test files |
| `analysis/ground truth.xlsx` | Labels from video, one sheet per trial: time, vehicle, speed, stopped or not |
| `analysis/proj_frozen_settings_v3.md` | Settings, data roles and the test plan, written before testing |
| `analysis/proj_test_results_v3.md` | Test predictions (recorded before labels) and outcomes |
| `analysis/proj_tuning_log.md`, `proj_evaluation_history.md` | Every rule change and why |
| `analysis/proj_threshold_sweep.py`, `proj_split_robustness.py` | Threshold choice and robustness checks |
| `analysis/proj_confusion_matrix_*.py`, `proj_report_figures.py` | Figures in the report |
| `analysis/proj_demo_player.py`, `analysis/demo/` | Replay tool: verdicts appear in sync with a trial (data-only playback works without video) |
| `analysis/archive/` | Earlier frozen versions (v1, v2, a withdrawn v3 draft) and the excluded 11-17 site |

Which files are development data and which are test data is listed in `proj_frozen_settings_v3.md`.

## Run it

Requires Python 3.11+.

```bash
cd analysis
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt

# check the frozen detector is unchanged
shasum -a 256 proj_stop_detection_v3_FROZEN_2026-11-26.py
# d3972fa5760540f96d34a4a9f70f2e28e72c59548ceb83aa46463e8fd36b7456

# run it on one recording: prints each pass and writes proj_<trial>.png
python proj_stop_detection_v3_FROZEN_2026-11-26.py "road trial 4 sidewalk.csv"
```

(Docstrings in the scripts show `uv run --project ../UpdatedInClassData ...`, which was our course
environment. Plain `python` with the requirements above works the same. The frozen file is left
unedited so its hash still matches.)

## Data and privacy

The CSVs hold only timestamps and distances. For ground truth we filmed only wheels and the bottom
of bikes, with no faces or license plates, and reduced the footage to a table of events
(`analysis/ground truth.xlsx`). **No ground-truth video is in this repository.**

## Limitations

- The sensor detects only about a third of the bikes. Sound may pass through spokes or under the
  frame, and riders who stop past the beam are missed.
- It assumes a straight, ~2 m bike lane. Curved or wider lanes broke this (see the excluded 11-17 site).
- Scooters are too thin and fast to register, and every moving object in the lane is treated as a bike.
- Small sample: 14 labelled bikes in the test set, recorded at off-peak times.

## License

[MIT](LICENSE) © 2026 Neel Gonugunta and Maple Serngadichaivit
