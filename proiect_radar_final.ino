#include <Servo.h>
#include <IRremote.hpp>

const int recv_pin = 5;
const int trig_pin = 6;
const int echo_pin = 7;
Servo myservo;

int speed = 1;
int pos = 0;
bool automat_radar = false;
int direction = 1;

void setup() {
  Serial.begin(9600);
  myservo.attach(10); 
  pinMode(trig_pin, OUTPUT);
  pinMode(echo_pin, INPUT);
  myservo.write(pos);
  IrReceiver.begin(recv_pin, ENABLE_LED_FEEDBACK);
}

int getDistance() {
  digitalWrite(trig_pin, LOW);
  delayMicroseconds(2);
  digitalWrite(trig_pin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trig_pin, LOW);
  long duration = pulseIn(echo_pin, HIGH, 30000);
  int distance = duration * 0.034 / 2;
  return (distance <= 0 || distance > 30) ? 30 : distance;
}

void sendData(int angle) {
  int dist = getDistance();
  // trimitem datele (angle, distance)
  Serial.print(angle);
  Serial.print(",");
  Serial.println(dist);
}

void loop() {
  if (IrReceiver.decode()) {
    unsigned long code = IrReceiver.decodedIRData.decodedRawData;

    if (code == 0xF807FF00) { if (speed > 1) speed--; }
    else if (code == 0xEA15FF00) { if (speed < 30) speed++; }
    else if (code == 0xE916FF00) { automat_radar = !automat_radar; }
    
    // daca nu e pe modeul automat apasam manual sa miscam 
    else if (!automat_radar) {
      if (code == 0xBB44FF00) { // dreapta complet
        for (int i = pos; i <= 180; i += speed) {
          myservo.write(i); pos = i;
          sendData(pos); delay(20);
        }
      }
      else if (code == 0xBF40FF00) { // stanga complet
        for (int i = pos; i >= 0; i -= speed) {
          myservo.write(i); pos = i;
          sendData(pos); delay(20);
        }
      }
      else if (code == 0xF30CFF00) { // +100 grade
        int tinta = min(pos + 100, 180);
        for (int i = pos; i <= tinta; i += speed) {
          myservo.write(i); pos = i;
          sendData(pos); delay(20);
        }
      }
    }
    IrReceiver.resume();
  }

  if (automat_radar) {
    pos += (direction * speed);
    if (pos >= 180) { pos = 180; direction = -1; }
    else if (pos <= 0) { pos = 0; direction = 1; }
    myservo.write(pos);
    sendData(pos);
    delay(40);
  }
}