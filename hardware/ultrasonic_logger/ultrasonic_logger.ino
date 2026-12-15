// Ultrasonic logger: HC-SR04 sampled at 20 Hz with a 4 m range.
// Every sample is sent as CSV over serial. ultrasonic_record.py decides what
// to save (event windows at 20 Hz, 1 Hz when nothing is detected) and adds
// the real-life time, since the Arduino has no clock of its own.
//
// Wiring: VCC -> 5V, GND -> GND, Trig -> pin 9, Echo -> pin 10

const int TRIG_PIN = 9;
const int ECHO_PIN = 10;

const unsigned long PERIOD_MS = 50;  // 50 ms -> 20 Hz
const float MAX_RANGE_CM = 400.0;    // 4 m
const float CM_PER_US = 0.0343 / 2;  // speed of sound, halved for round trip
// Echo timeout: round trip for 4 m is ~23.3 ms, so stop waiting after 25 ms
const unsigned long ECHO_TIMEOUT_US = 25000;

unsigned long nextSample, startTime;
bool running = false;

float readDistanceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  unsigned long echoUs = pulseIn(ECHO_PIN, HIGH, ECHO_TIMEOUT_US);
  if (echoUs == 0) return MAX_RANGE_CM;  // no echo -> nothing within 4 m
  float d = echoUs * CM_PER_US;
  return d > MAX_RANGE_CM ? MAX_RANGE_CM : d;
}

void setup() {
  Serial.begin(115200);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  digitalWrite(TRIG_PIN, LOW);
  Serial.println("READY: send any line to start");
}

void loop() {
  if (!running) {
    if (Serial.available()) {
      while (Serial.available()) Serial.read();
      Serial.println("Timestamp (ms),Distance (cm)");
      startTime = millis();
      nextSample = startTime;
      running = true;
    }
    return;
  }

  if ((long)(millis() - nextSample) >= 0) {
    nextSample += PERIOD_MS;
    unsigned long t = millis() - startTime;
    float d = readDistanceCm();
    Serial.print(t);
    Serial.print(',');
    Serial.println(d, 1);
  }
}
