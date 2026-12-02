#include <Arduino.h>
#include <ESP32Servo.h>

constexpr int TRIG_PIN = 5;
constexpr int ECHO_PIN = 18;
constexpr int SERVO_PIN = 13;

Servo scanServo;
int currentAngle = 0;
int stepDir = 3;

float readDistanceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  long durationUs = pulseIn(ECHO_PIN, HIGH, 25000);
  if (durationUs <= 0) {
    return 300.0f;
  }
  return (durationUs * 0.0343f) / 2.0f;
}

void setup() {
  Serial.begin(115200);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  scanServo.attach(SERVO_PIN);
  scanServo.write(currentAngle);
  delay(300);
}

void loop() {
  scanServo.write(currentAngle);
  delay(35);

  float distanceCm = readDistanceCm();
  unsigned long nowMs = millis();

  Serial.print(nowMs);
  Serial.print(",");
  Serial.print(currentAngle);
  Serial.print(",");
  Serial.print(distanceCm, 1);
  Serial.println(",0.0");

  currentAngle += stepDir;
  if (currentAngle >= 180 || currentAngle <= 0) {
    stepDir = -stepDir;
  }
}
