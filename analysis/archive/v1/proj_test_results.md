# Test results (frozen detector, no tuning)

Detector: `proj_stop_detection_FROZEN_2026-11-18.py`
(SHA-256 `bcb4b42b021551f4e55dc51f857ad62986d028ef6925f8b760a34a2f76220947`).
Each file is run once. Predictions are recorded **before** labels; errors are reported, not fixed.

---

## road trial 9 stop sign (recorded 2026-11-07)

| Pass | Time (s) | Median | Detector | Baseline |
|---|---|---|---|---|
| 1 | 26.15–28.10 | 82 cm | no stop | stop |
| 2 | 43.70–44.35 | 113 cm | no stop | no stop |
| stray | 31.85 | | ignored | |

**Labels:** _pending_

---

## TEST road trial 5 stop sign (recorded 2026-11-07 16:57, 60 s, trigger < 380 cm)

| Pass | Time (s) | Median | Detector | Baseline |
|---|---|---|---|---|
| 1 | 0.05–20.65 | 61 cm | stationary object (noise) | stop |
| 2 | 21.30–30.35 | 68 cm | **stopped** (still 3.15 s in total, zone 22.90–29.80) | stop |
| 3 | 38.20–44.30 | 61 cm | **stopped** (6.1 s) | stop |
| 4 | 45.35–46.85 | 283 cm | no stop | no stop |
| 5 | 49.00–59.85 | 61 cm | **stopped** (zone 49.00–59.85) | stop |
| stray | 32.60 | | ignored | |

**Observation before labels (not a fix):** a fixed object at ~60–62 cm echoes on and off for the
whole recording, as in road trial 6 (same day). The detector flagged 0–20.65 s as noise, but
passes 3 and 5 are the same ~61 cm reading split into chunks under 15 s, so they are likely
**false stops** on the background object. Pass 2 (~68 cm, with 96–115 cm readings at its start)
looks like a real road user in front of the object. A ~0.75 s burst at 93–117 cm around
54.15–54.90 s sits inside pass 5 and was not separated.

**Labels (team, 2026-11-19):** a single bike stop, around 0:15–0:21 in the video. Nothing else
labelled.

**Alignment assumption:** this recording has no sync wave, so the video-to-sensor offset is
unknown. The stop is matched to pass 2 (sensor 21.3–30.35 s), the only cluster of readings that
isn't the ~61 cm background. That implies the video started about 6 s after the logger. Not
verified.

**Score:**

| Pass | Truth | Detector | Baseline |
|---|---|---|---|
| 1 (0–20.7 s, 61 cm) | fixed background object | noise ✓ | stop ✗ (false alarm) |
| 2 (21.3–30.4 s, 68 cm) | **bike stop** | **stopped ✓** (verified) | stop ✓ |
| 3 (38.2–44.3 s, 61 cm) | fixed background object | stopped ✗ (false alarm) | stop ✗ |
| 4 (45.4–46.9 s, 283 cm) | nothing labelled | no stop (spurious pass, not a stop) | no stop |
| 5 (49.0–59.9 s, 61 cm) | fixed background object | stopped ✗ (false alarm) | stop ✗ |

- Detection: 1 of 1 bikes detected.
- Stop accuracy on detected bikes: detector 1/1, baseline 1/1.
- False stop alarms: **detector 2, baseline 3**.

**Failed case:** the fixed ~61 cm object. Its echoes come and go, so gaps (and the far reading
in pass 4) split it into chunks shorter than the 15 s noise cutoff. The first chunk (20.7 s) was
caught as noise; the two later chunks (6.1 s and 10.9 s) were counted as stops. The 15 s rule
assumes a stationary object stays in one continuous pass, and here it didn't. Lesson: the setup
needs a clear beam, or the method needs to learn the background reading and ignore it. Not fixed,
because this is test data.
