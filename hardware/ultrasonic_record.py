"""Record ultrasonic distance from the Arduino (ultrasonic_logger sketch) to <name>.csv.

Usage:
    python3 ultrasonic_record.py [duration_s]             -> next "bike trial N"
    python3 ultrasonic_record.py "<name>" [duration_s]
    python3 ultrasonic_record.py 60                       -> e.g. bike trial 3.csv
    python3 ultrasonic_record.py "bike trial 2" 60

The Arduino sends every 20 Hz sample. What gets saved:
  - an event is any reading closer than 380 cm; every sample from 0.5 s before
    to 0.5 s after each event is saved (20 Hz)
  - outside event windows (nothing detected) one sample per second is saved
Each row gets the real-life clock time as well as ms since the start.

Press Ctrl+C to stop early; what was recorded so far is still saved.
Load in pandas with: pd.read_csv(path, comment='#')
Close the Arduino IDE Serial Monitor/Plotter first.
"""
import bisect
import os
import re
import sys
import time
from datetime import datetime, timedelta

import serial
import serial.tools.list_ports

BAUD = 115200
ARDUINO_HEADER = "Timestamp (ms),Distance (cm)"
HEADER = "Real Time (YYYY-MM-DD HH:MM:SS.sss),Timestamp (ms),Distance (cm)"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
NO_TARGET_CM = 380.0  # >= this counts as "nothing detected" (95% of 4 m)
EVENT_PAD_MS = 500    # save this much before and after each event
IDLE_PERIOD_MS = 1000  # 1 Hz when nothing is detected


def find_port():
    for p in serial.tools.list_ports.comports():
        if "usbmodem" in p.device or "usbserial" in p.device:
            return p.device
    sys.exit("No Arduino found. Is it plugged in?")


def next_trial_name():
    """Return "bike trial N" with N one more than the highest existing trial."""
    nums = [int(m.group(1)) for f in os.listdir(OUT_DIR)
            if (m := re.fullmatch(r"bike trial (\d+)\.csv", f))]
    return f"bike trial {max(nums, default=0) + 1}"


def is_number(s):
    try:
        float(s)
        return True
    except ValueError:
        return False


def select_samples(samples):
    """Return the (t_ms, distance_cm) samples to save."""
    event_times = [t for t, d in samples if d < NO_TARGET_CM]
    kept, last_saved = [], None
    for t, d in samples:
        # any event within +/- EVENT_PAD_MS of this sample?
        i = bisect.bisect_left(event_times, t - EVENT_PAD_MS)
        near_event = i < len(event_times) and event_times[i] <= t + EVENT_PAD_MS
        if near_event or last_saved is None or t - last_saved >= IDLE_PERIOD_MS:
            kept.append((t, d))
            last_saved = t
    return kept


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-h", "--help"):
        sys.exit(__doc__)
    name = next_trial_name() if not args or is_number(args[0]) else args.pop(0).removesuffix(".csv")
    duration = float(args[0]) if args else 30
    path = os.path.join(OUT_DIR, name + ".csv")
    if os.path.exists(path):
        sys.exit(f"{path} already exists; not overwriting.")

    port = find_port()
    print(f"Connecting to {port} at {BAUD} baud...")
    deadline = time.time() + 30
    while True:
        try:
            ser = serial.Serial(port, BAUD, timeout=1)  # opening the port resets the Arduino
            break
        except serial.SerialException:
            if time.time() > deadline:
                sys.exit(f"{port} is still busy. Close the Arduino IDE Serial Monitor/Plotter and try again.")
            print("Port busy: close the Arduino IDE Serial Monitor. Waiting...")
            time.sleep(2)
    deadline = time.time() + 10
    while not ser.readline().decode(errors="ignore").startswith("READY"):
        if time.time() > deadline:
            sys.exit("Arduino did not respond. Is ultrasonic_logger uploaded?")

    ser.write(b"start\n")
    start_clock = datetime.now().astimezone()  # Arduino's t = 0 (within a few ms)
    print(f"RECORDING {name}.csv for {duration:g} s (Ctrl+C to stop)")

    samples = []
    deadline = time.time() + duration
    try:
        while time.time() < deadline:
            line = ser.readline().decode(errors="ignore").strip()
            if line == ARDUINO_HEADER or line.count(",") != 1:
                continue  # skip header and partial/garbled lines
            try:
                t, d = int(line.split(",")[0]), float(line.split(",")[1])
            except ValueError:
                continue
            samples.append((t, d))
            if d < NO_TARGET_CM:
                print(f"  {t / 1000:7.2f} s  DETECTED {d:.1f} cm")
    except KeyboardInterrupt:
        print("Stopped early.")
    ser.close()

    kept = select_samples(samples)
    metadata = {
        "trial": name,
        "recorded_at": start_clock.isoformat(timespec="seconds"),
        "time_zone": start_clock.strftime("%Z (UTC%z)"),
        "sketch": "ultrasonic_logger/ultrasonic_logger.ino",
        "sensor": "HC-SR04 ultrasonic, trig pin 9, echo pin 10",
        "range": "0-400 cm (no echo is saved as 400 cm)",
        "event": f"distance < {NO_TARGET_CM:g} cm; saved {EVENT_PAD_MS} ms before and after at 20 Hz",
        "idle_rate": "1 Hz when nothing is detected",
        "measured_sample_rate_hz": f"{(len(samples) - 1) / (samples[-1][0] - samples[0][0]) * 1000:.2f}"
        if len(samples) > 1 else 0,
        "samples_received": len(samples),
        "samples_saved": len(kept),
        "serial_port": f"{port} @ {BAUD} baud",
        "columns": "Real Time = local clock time; Timestamp = ms since start; Distance in cm",
    }
    with open(path, "w") as f:
        for key, value in metadata.items():
            f.write(f"# {key}: {value}\n")
        f.write(HEADER + "\n")
        for t, d in kept:
            real = (start_clock + timedelta(milliseconds=t)).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
            f.write(f"{real},{t},{d:.1f}\n")
    print(f"Saved {len(kept)} of {len(samples)} samples to {path}")


if __name__ == "__main__":
    main()
