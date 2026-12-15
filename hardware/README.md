# Hardware

![Wiring schematic](proj_hardware_schematic.png)

| HC-SR04 | Arduino Uno |
|---|---|
| VCC | 5V |
| Trig | pin 9 |
| Echo | pin 10 |
| GND | GND |

The sensor sits on the curb about 6 in above the road and 15 in before the stop-sign pole, aimed
straight across the bike lane. It samples at 20 Hz (40 Hz picked up late echoes) and sends readings
over USB at 115200 baud.

## Recording a trial

1. Upload `ultrasonic_logger/ultrasonic_logger.ino` to the Arduino with the Arduino IDE, then close
   the IDE's Serial Monitor and Plotter.
2. Install the recorder's one dependency: `pip install -r requirements.txt` (pyserial).
3. Run the recorder:

   ```bash
   python ultrasonic_record.py "road trial 11" 300   # name, duration in seconds
   ```

The sketch streams every 20 Hz sample. The recorder finds the Arduino's USB port and keeps
everything from 0.5 s before to 0.5 s after any reading under 380 cm, plus 1 reading/s otherwise.
It writes `<name>.csv` with a metadata header (`pd.read_csv(path, comment="#")`). Press Ctrl+C to
stop early; what was recorded so far is still saved.
