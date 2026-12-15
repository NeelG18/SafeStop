# Stop detector: development and evaluation history

**Question:** do cyclists stop at the stop sign?
**Sensor:** one HC-SR04 ultrasonic sensor on the curb top, about 6 in (15 cm) above the road and
15 in before the stop sign, aimed across the bike lane at 20 Hz.
**Scope:** bicycles only.

The detector went through two versions. Version 1 was frozen and tested on held-out data, failed
in a specific way, and was fixed in version 2. Version 2 is evaluated on data neither version
was developed on.

---

## 1. Development of version 1 (Oct 29 – Nov 18)

The detector is a set of rules, each with a stated physical reason. It was built up file by
file. For each file the detector's verdict was recorded **before** the team's video labels, then
compared and corrected. Full detail is in `proj_tuning_log.md`.

| Step | Data that drove it | What was added |
|---|---|---|
| Stillness test | first perpendicular stop trial | stopped = reading flat within 1.5 cm for > 0.5 s (sensor resolution ~0.4 cm; still windows ≤ 1.2 cm, moving ≥ 2.4 cm) |
| Multiple passes per file | perpendicular go trials | each detection event analysed separately |
| Stationary-object rule | team decision | still ≥ 15 s = parked object, not a stop |
| Minimum length | empty-road control (11-16 trial 2) | a pass needs ≥ 5 consecutive readings (a fast bike still gives ~6); 2 false alarms → 0 |
| Fragment joining | 11-16 trial 1 | sparse echoes from one bike are joined if ≤ 3.5 s apart and at a matching distance |
| Probable stop | 11-16 and 11-17 trials | at 6 in, stopped bikes echo too sparsely to verify stillness. In view ≥ 1.65 s and distance spread (IQR) ≤ 25 cm = probable stop |

**Simple baseline**, frozen alongside: stop if the bike is in view ≥ 1.65 s.

Development also found two limits that tuning can't fix:
- At 6 in the beam mostly passes through spokes, so 6 of 9 bikes in the 11-16/11-17 sessions gave
  too few readings to detect.
- Pedestrians are counted like bikes.

## 2. Version 1 frozen (Nov 18)

The script was saved read-only with SHA-256
`bcb4b42b021551f4e55dc51f857ad62986d028ef6925f8b760a34a2f76220947`, together with a scoring plan
written before seeing any test data. Files: `archive/v1/`.

## 3. Version 1 test: road trial 5 (Nov 19)

Road trial 5 had not been used in development. Video showed **one bike stop**. This recording had
no sync wave, so the stop was matched to the only cluster of readings that wasn't background.

| Pass | Truth | v1 detector | Baseline |
|---|---|---|---|
| 0–20.7 s, ~61 cm | fixed object | noise ✓ | stop ✗ |
| 21.3–30.4 s, ~68 cm | **bike stop** | stopped ✓ | stop ✓ |
| 38.2–44.3 s, ~61 cm | fixed object | **stopped ✗** | stop ✗ |
| 49.0–59.9 s, ~61 cm | fixed object | **stopped ✗** | stop ✗ |

**Result:** the real stop was caught, but there were **2 false stops** (baseline: 3).

**Diagnosis:** a fixed object ~61 cm away echoed on and off for the whole minute. The gaps split
it into chunks shorter than the 15 s stationary-object limit, so the later chunks passed as stops.
The rule assumed a fixed object appears as one continuous detection, and it doesn't.

## 4. Version 2 (Nov 19)

Development reopened to fix this failure. Road trial 5 was moved to development data, since its
labels had now been seen.

| Change | Evidence | Rule |
|---|---|---|
| Fixed-background removal | Across all development files, fixed objects held one distance for 19–60 s with echoes in 59–100% of those seconds. Road users held one distance ≤ 11 s, or echoed in ≤ 16% of seconds. | A distance (±2 cm) recurring ≥ 15 s with echoes in ≥ 50% of those seconds is background; those readings are dropped. |
| Bike-lane distance cutoff | Removing background exposed far objects in road trial 6 (turning car ~195 cm, far lane ~314 cm). Every labelled bike was ≤ 126 cm. | Passes with typical distance > 150 cm (about a bike lane's width) are ignored. |

**On development data:** road trial 5 now has 1 stop and 0 false stops. In road trial 6, the
post, a parked bike and the car are all excluded. The other 7 files are unchanged.

**Known costs of v2:**
- A rider who stops and stays ≥ 15 s becomes background and isn't counted (same trade-off as the
  stationary-object rule).
- Pedestrians and detection misses at 6 in remain unsolved.

## 4b. Version 2 frozen (Nov 19)

After checking v2 against all 9 development files, the script was saved read-only with SHA-256
`f57c2040f10ade5c058d936b7d77532413e387bf8c1abb32b7a74865469aa093`
(`proj_stop_detection_v2_FROZEN_2026-11-19.py`). Settings and the scoring plan, written before its
test, are in `proj_frozen_settings_v2.md`. Results go in `proj_test_results_v2.md`.

## 4c. 11-17 data excluded, version 3 (Nov 26)

The team found that all 11-17 recordings were made at a winding road next to a right-turn site,
where the bike lane is much wider than at the straight stop-sign site. Those four files (one
development, three test) were excluded and archived, not deleted. Three of v2's four test files
were 11-17, so v2's test score no longer stands; it is kept in `archive/v2/` as a record.

One v2 setting came from 11-17 data: the probable-stop time threshold had been lowered from 3.0 to
1.65 s because of an 11-17 stop seen for only 1.85 s (likely short because the wider lane put bikes
farther from the sensor). A v3 draft was v2 with that threshold back at **3.0 s**; nothing else
changed.

That v3 draft (3.0 s) was frozen and then withdrawn before any test file was run, and the threshold was re-derived from the 15
labelled bike passes in the valid files (`proj_threshold_sweep.py`). The detector makes no errors for
any threshold above 1.45 s up to 5.15 s; the team chose **2.5 s**, leaning toward catching short
stops. The baseline (time only) makes no errors above 2.10 s up to 5.15 s and gets its own midpoint,
**3.6 s**. Both get all 15 passes right.

v3 was frozen on Nov 26 (SHA-256 `d3972fa5…b7456`, `proj_frozen_settings_v3.md`) before any new
straight-site data was run. New, never-seen recordings are its test data.

## 5. Data handling

| Role | Files |
|---|---|
| Development | perpendicular stop / go / go return stop, road trials 5, 6, 10, 11-16 trials 1–2, 11-17 trial 1 |
| Test for v2 | road trial 9 (not used in development; its v1 output was seen, but not its labels), plus new recordings |

`road trial 5 stop sign.csv` was named `TEST road trial 5 stop sign.csv` while it was test data;
it was renamed when it moved to development. The contents are unchanged.

## 6. Where this fits the validation evidence

- **Failed case and false alarm:** v1's false stops on the fixed object, with diagnosis and fix.
- **Baseline comparison:** v1 test, detector 2 false stops vs baseline 3; both caught the stop.
- **Independent check:** v1 was tested on held-out data; v2 is evaluated on road trial 9 and new
  recordings.
- **Limits:** bicycles only; one site; detection misses at 6 in; pedestrians not separated;
  long waits ≥ 15 s not counted.
