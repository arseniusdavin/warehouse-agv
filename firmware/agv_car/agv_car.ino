#include <SPI.h>
#include <MFRC522.h>

#define leftSensor 15
#define rightSensor 22
#define middlesensor 35

#include "secrets.h"
#include <Firebase.h>
/* Use the following instance for Test Mode (No Authentication) */
Firebase fb(REFERENCE_URL);


/*
Pin for RFID to ESP32 WroomD2 V1 
D5 = SDA
D18 = SCK
D23 = MOSI
D19 = MISO
D4 = RST
GND = GND
3V3 = 3V3
*/




String nodeA = "D03EF78B";

String nodeB = "32BDF78B";

String nodeC = "6E56F88B";

String nodeD = "2246F78B";

String nodeE = "2A0FF78B";

String nodeF = "8E0BF88B";

String nodeG = "F420F78B";

String nodeH = "CF99F68B";

String nodeI = "A516F88B";

String nodeJ = "10D5F68B";

String nodeK = "3EECF78B";

String nodeL = "EE8EF88B";

// String nodeA = "8F33F78B";
// String nodeB = "A4E9F68B";
// String nodeF = "04C3F68B";
// String nodeJ = "8C28F78B";
// String nodeK = "633B0A35";

#define SS_PIN 5
#define RST_PIN 4

// Variable to read data from RFID-RC522.
int readsuccess;
char str[32] = "";
String UID_Result = "";

// Create MFRC522 object as "mfrc522" and set SS/SDA PIN and Reset PIN.
MFRC522 mfrc522(SS_PIN, RST_PIN);

//____________________________getUID()
// Subroutine to obtain UID/ID when RFID card or RFID keychain is tapped to RFID-RC522 module.
int getUID() {
  if (!mfrc522.PICC_IsNewCardPresent()) {
    return 0;
  }
  if (!mfrc522.PICC_ReadCardSerial()) {
    return 0;
  }

  byteArray_to_string(mfrc522.uid.uidByte, mfrc522.uid.size, str);
  UID_Result = str;

  mfrc522.PICC_HaltA();
  mfrc522.PCD_StopCrypto1();

  return 1;
}
//____________________________

//____________________________byteArray_to_string()
void byteArray_to_string(byte array[], unsigned int len, char buffer[]) {
  for (unsigned int i = 0; i < len; i++) {
    byte nib1 = (array[i] >> 4) & 0x0F;
    byte nib2 = (array[i] >> 0) & 0x0F;
    buffer[i * 2 + 0] = nib1 < 0xA ? '0' + nib1 : 'A' + nib1 - 0xA;
    buffer[i * 2 + 1] = nib2 < 0xA ? '0' + nib2 : 'A' + nib2 - 0xA;
  }
  buffer[len * 2] = '\0';
}


int leftSensorValue;
int rightSensorValue;
int middleSensorValue;

// correct pin for current configuration
#define motor1Pin1 25
#define motor1Pin2 26
#define motor2Pin1 32
#define motor2Pin2 33
// set enable pin 1
#define enable1Pin 12  //left motor
// set enable pin 2
#define enable2Pin 14  //right motor

// Setting PWM properties
const int freq = 15000;
const int pwmChannel1 = 0;
const int pwmChannel2 = 1;
const int resolution = 8;

int leftDutyCycle1 = 175;   //175
int rightDutyCycle2 = 181;  //190
int DutyCycle1;
int DutyCycle2;

int previousleft = 165;  // 175
int wantedleft = 179;    //179
float newleft;

int previousright = 170;  //190
int wantedright = 190;    // 199
float newright;

int previouslefthard = 170;
int wantedlefthard = 190;
float newlefthard;

int previousrighthard = 174;
int wantedrighthard = 190;
float newrighthard;

String currentPath = "";     // This will store node IDs like "A", "B", "C" etc.
String currentMotions = "";  // This will store motions like "F", "R", "L", "B"
int pathIndex = 0;           // To keep track of which node we're at in the path

// Converts UID to corresponding Node Identifier
String UIDtoNode(String uid) {
  if (uid == nodeA) return "A";
  if (uid == nodeB) return "B";
  if (uid == nodeC) return "C";
  if (uid == nodeD) return "D";
  if (uid == nodeE) return "E";
  if (uid == nodeF) return "F";
  if (uid == nodeG) return "G";
  if (uid == nodeH) return "H";
  if (uid == nodeI) return "I";
  if (uid == nodeJ) return "J";
  if (uid == nodeK) return "K";
  if (uid == nodeL) return "L";
  return "";
}

// Executes motion based on the motion code
void executeMotion(String motionCode) {
  // String motionChartoString = String(motionCode);
  // fb.setString("Motion", motionCode);
  // Serial0.println("update motion in FB");
  if (motionCode == "F") {
    forwardRFID();
  } else if (motionCode == "R") {
    rightRFID();
  } else if (motionCode == "L") {
    leftRFID();
  } else if (motionCode == "B") {
    rotateRFID();
  } else if (motionCode == "S") {
    stop();
  }
}

int car_read = 0;
int car_ready;
int stop_state = 0;

void setup() {
  Serial0.begin(115200);

  SPI.begin();
  // Init MFRC522.
  mfrc522.PCD_Init();

  pinMode(leftSensor, INPUT);
  pinMode(rightSensor, INPUT);
  pinMode(middlesensor, INPUT);
  pinMode(motor1Pin1, OUTPUT);
  pinMode(motor1Pin2, OUTPUT);
  pinMode(motor2Pin1, OUTPUT);
  pinMode(motor2Pin2, OUTPUT);
  pinMode(enable1Pin, OUTPUT);
  pinMode(enable2Pin, OUTPUT);


  // configure LEDC PWM
  ledcAttachChannel(enable1Pin, freq, resolution, pwmChannel1);
  ledcAttachChannel(enable2Pin, freq, resolution, pwmChannel2);


  /* Connect to WiFi */
  Serial0.println();
  Serial0.println();
  Serial0.print("Connecting to: ");
  Serial0.println(WIFI_SSID);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  while (WiFi.status() != WL_CONNECTED) {
    Serial0.print("-");
    delay(300);
  }

  Serial0.println();
  Serial0.println("WiFi Connected");
  Serial0.println();

}


void loop() {
  while (car_read == 0) {
    fb.getInt("/car/car_read", car_read);
    delay(100);
  }
  while (car_read == 1) {
    String retrievedString;
    fb.getString("/path", retrievedString);
    Serial0.print("Retrieved String: ");
    Serial0.println(retrievedString);

    String costString;
    fb.getString("/cost", costString);
    Serial0.print("Cost String: ");
    Serial0.println(costString);

    String motionString;
    fb.getString("/motion", motionString);
    Serial0.print("Motion String: ");
    Serial0.println(motionString);

    currentMotions = motionString;
    currentPath = retrievedString;
    fb.setInt("/car_ready", 0);
    unsigned long stopwatch;
    unsigned long currentWatch = millis();
    car_ready = 0;
    stop_state = 0;
    delay(100);
    backwardForRt2();
    delay(500);
    while (car_ready == 0) {


      readsuccess = getUID();

      if (readsuccess) {
        String detectedNode = UIDtoNode(UID_Result);  // Convert UID to node identifier like "A", "B" etc.
        // fb.setString("CarNode", detectedNode);
        Serial0.print("detected Node:");
        Serial0.println(detectedNode);
        int nodeIndex = currentPath.indexOf(detectedNode);

        if (nodeIndex != -1) {
          Serial0.println("Node detected");
          char motionCode = currentMotions.charAt(nodeIndex);  // Get the motion for the current node
          executeMotion(String(motionCode));                   // Execute the motion
          Serial0.print("Execute motion: ");
          Serial0.println(motionCode);
          if (motionCode == 'S') {
            unsigned long nextWatch = millis();
            stopwatch = nextWatch - currentWatch;
            fb.setInt("/car_ready", 1);
            fb.setInt("/duration", stopwatch);
            car_ready = 1;
            car_read = 0;
            stop_state = 1;
          }
        }
      }

      DutyCycle1 = leftDutyCycle1;
      DutyCycle2 = rightDutyCycle2;
      leftSensorValue = digitalRead(leftSensor);
      rightSensorValue = digitalRead(rightSensor);
      middleSensorValue = digitalRead(middlesensor);

      if (leftSensorValue == 1 && middleSensorValue == 1 && rightSensorValue == 1 && stop_state == 0) {
        Serial0.println("move forward");
        ledcWrite(enable1Pin, DutyCycle1);
        ledcWrite(enable2Pin, DutyCycle2);
        digitalWrite(motor1Pin1, HIGH);
        digitalWrite(motor1Pin2, LOW);
        digitalWrite(motor2Pin1, HIGH);
        digitalWrite(motor2Pin2, LOW);
      }

      else if (leftSensorValue == 1 && middleSensorValue == 1 && rightSensorValue == 0 && stop_state == 0) {
        const float G111 = 0.99;
        const float G222 = 0.01;
        int previousleftless = 65;
        int wantedleftless = 80; 
        int newleftless;
        newright = (G111 * previousright) + (G222 * wantedright);
        newleftless = (G111 * previousleftless) + (G222 * wantedleftless);
        Serial.print("move left");
        Serial.println(newright);
        ledcWrite(enable1Pin, round(newleftless));
        ledcWrite(enable2Pin, round(newright));
        digitalWrite(motor1Pin1, HIGH);
        digitalWrite(motor1Pin2, LOW);
        digitalWrite(motor2Pin1, HIGH);
        digitalWrite(motor2Pin2, LOW);
        previousright = newright;
        previousleftless = newleftless;
      }

      else if (leftSensorValue == 0 && middleSensorValue == 1 && rightSensorValue == 1 && stop_state == 0) {
        const float G11 = 0.99;
        const float G22 = 0.01;
        int previousrightless = 70;
        int wantedrightless = 85;
        int newrightless;
        newleft = (G11 * previousleft) + (G22 * wantedleft); 
        newrightless = (G11 * previousrightless) + (G22 * wantedrightless); 
        Serial.print("move right");
        Serial.println(newleft);
        ledcWrite(enable1Pin, round(newleft));
        ledcWrite(enable2Pin, round(newrightless));
        digitalWrite(motor1Pin1, HIGH);
        digitalWrite(motor1Pin2, LOW);
        digitalWrite(motor2Pin1, HIGH);
        digitalWrite(motor2Pin2, LOW);
        previousleft = newleft;
        previousrightless = newrightless;
      }

      else if (leftSensorValue == 1 && middleSensorValue == 0 && rightSensorValue == 0 && stop_state == 0) {
        const float G1rh = 0.85;
        const float G2rh = 0.15;
        int previousleftlessh = 55;
        int wantedleftlessh = 65;
        int newleftlessh;
        newrighthard = (G1rh * previousrighthard) + (G2rh * wantedrighthard); // adjust the decrease amount as needed
        newleftlessh = (G1rh * previousleftlessh) + (G2rh * wantedleftlessh);
        Serial.print("move hard left");
        Serial.println(newright);
        ledcWrite(enable1Pin, round(newleftlessh));
        ledcWrite(enable2Pin, round(newrighthard));
        digitalWrite(motor1Pin1, HIGH);
        digitalWrite(motor1Pin2, LOW);
        digitalWrite(motor2Pin1, HIGH);
        digitalWrite(motor2Pin2, LOW);
        previousrighthard = newrighthard;
        previousleftlessh = newleftlessh;
      }

      else if (leftSensorValue == 0 && middleSensorValue == 0 && rightSensorValue == 1 && stop_state == 0) {
        const float G1lh = 0.9;
        const float G2lh = 0.1;
        int previousrightlessh = 60;
        int wantedrightlessh = 70;
        int newrightlessh;
        newlefthard = (G1lh * previouslefthard) + (G2lh * wantedlefthard); 
        newrightlessh = (G1lh * previousrightlessh) + (G2lh * wantedrightlessh); 
        Serial.print("move hard right");
        Serial.println(newleft);
        ledcWrite(enable1Pin, round(newlefthard));
        ledcWrite(enable2Pin, round(newrightlessh));
        digitalWrite(motor1Pin1, HIGH);
        digitalWrite(motor1Pin2, LOW);
        digitalWrite(motor2Pin1, HIGH);
        digitalWrite(motor2Pin2, LOW);
        previouslefthard = newlefthard;
        previousrightlessh = newrightlessh;
      }

      else if (leftSensorValue == 0 && middleSensorValue == 0 && rightSensorValue == 0 && stop_state == 0) {
        Serial0.println("Pim-Pim, going backward!");
        ledcWrite(enable1Pin, 175);
        ledcWrite(enable2Pin, 187);
        digitalWrite(motor1Pin1, LOW);
        digitalWrite(motor1Pin2, HIGH);
        digitalWrite(motor2Pin1, LOW);
        digitalWrite(motor2Pin2, HIGH);
      }

      else if (leftSensorValue == 0 && middleSensorValue == 1 && rightSensorValue == 0 && stop_state == 0) {
        Serial0.println("BUG 010");
        Serial0.println("move forward");
        ledcWrite(enable1Pin, DutyCycle1);
        ledcWrite(enable2Pin, DutyCycle2);
        digitalWrite(motor1Pin1, HIGH);
        digitalWrite(motor1Pin2, LOW);
        digitalWrite(motor2Pin1, HIGH);
        digitalWrite(motor2Pin2, LOW);
      }

      else if (leftSensorValue == 1 && middleSensorValue == 0 && rightSensorValue == 1 && stop_state == 0) {
        Serial0.println("BUG 101");
        Serial0.println("move forward");
        ledcWrite(enable1Pin, DutyCycle1);
        ledcWrite(enable2Pin, DutyCycle2);
        digitalWrite(motor1Pin1, HIGH);
        digitalWrite(motor1Pin2, LOW);
        digitalWrite(motor2Pin1, HIGH);
        digitalWrite(motor2Pin2, LOW);
      }
    }
  }
}

//--------------------------------------------------------------
//functions that will be CALLED for RFID
void forward()
{
  Serial.println("forward");
  ledcWrite(enable1Pin, 175);
  ledcWrite(enable2Pin, 180);
  digitalWrite(motor1Pin1, HIGH);
  digitalWrite(motor1Pin2, LOW);
  digitalWrite(motor2Pin1, HIGH);
  digitalWrite(motor2Pin2, LOW);
}

void left() 
{
  Serial.println("Move Left");
  int newDutyCycle2 = 180; // adjust the decrease amount as needed
  ledcWrite(enable1Pin, 0);
  ledcWrite(enable2Pin, newDutyCycle2);
  digitalWrite(motor1Pin1, HIGH);
  digitalWrite(motor1Pin2, LOW);  // Right wheel stops
  digitalWrite(motor2Pin1, HIGH);
  digitalWrite(motor2Pin2, LOW);
}

void right() 
{
  Serial.println("move right");
  int newDutyCycle1 = 165; // adjust the decrease amount as needed
  ledcWrite(enable1Pin, newDutyCycle1);
  ledcWrite(enable2Pin, 0);
  digitalWrite(motor1Pin1, HIGH);
  digitalWrite(motor1Pin2, LOW);
  digitalWrite(motor2Pin1, HIGH);
  digitalWrite(motor2Pin2, LOW);
}

void backward()
{
  ledcWrite(enable1Pin, 175);
  ledcWrite(enable2Pin, 187);
  digitalWrite(motor1Pin1, LOW);
  digitalWrite(motor1Pin2, HIGH);
  digitalWrite(motor2Pin1, LOW);
  digitalWrite(motor2Pin2, HIGH);
}

void stop() {
  Serial.println("stop");
  ledcWrite(enable1Pin, 0);
  ledcWrite(enable2Pin, 0);
  digitalWrite(motor1Pin1, HIGH);
  digitalWrite(motor1Pin2, LOW);
  digitalWrite(motor2Pin1, HIGH);
  digitalWrite(motor2Pin2, LOW);
}
//--------------------------------------------------------------
//functions created specifically for rotateRFID function
void rtright()
{
  float rtnewleft;
  float rtpreviousleft = 165;
  float rtwantedleft = 177;
  float rtg1 = 0.35;
  float rtg2 = 0.65;
  rtnewleft = (rtg1 * rtpreviousleft) + (rtg2 * rtwantedleft);
  ledcWrite(enable1Pin, rtnewleft);
  ledcWrite(enable2Pin, 0);
  digitalWrite(motor1Pin1, HIGH);
  digitalWrite(motor1Pin2, LOW);
  digitalWrite(motor2Pin1, HIGH);
  digitalWrite(motor2Pin2, LOW);
  rtpreviousleft = rtnewleft;
}

void rtleft()
{
  float rtnewright;
  float rtpreviousright = 175;
  float rtwantedright = 182;
  float rtg11 = 0.35;
  float rtg22 = 0.65;
  rtnewright = (rtg11 * rtpreviousright) + (rtg22 * rtwantedright);
  ledcWrite(enable1Pin, 0);
  ledcWrite(enable2Pin, rtnewright);
  digitalWrite(motor1Pin1, HIGH);
  digitalWrite(motor1Pin2, LOW);
  digitalWrite(motor2Pin1, HIGH);
  digitalWrite(motor2Pin2, LOW);
  rtpreviousright = rtnewright;
}
void backwardForRt()
{
  
  ledcWrite(enable1Pin, 195);
  ledcWrite(enable2Pin, 0);
  digitalWrite(motor1Pin1, LOW);
  digitalWrite(motor1Pin2, HIGH);
  digitalWrite(motor2Pin1, LOW);
  digitalWrite(motor2Pin2, HIGH);
}
void backwardForRt1()
{
  Serial.println("forward");
  ledcWrite(enable1Pin, 173);
  ledcWrite(enable2Pin, 170);
  digitalWrite(motor1Pin1, LOW);
  digitalWrite(motor1Pin2, HIGH);
  digitalWrite(motor2Pin1, HIGH);
  digitalWrite(motor2Pin2, LOW);
}
void backwardForRt2()
{
  ledcWrite(enable1Pin, 173);
  ledcWrite(enable2Pin, 170);
  digitalWrite(motor1Pin1, LOW);
  digitalWrite(motor1Pin2, HIGH);
  digitalWrite(motor2Pin1, LOW);
  digitalWrite(motor2Pin2, HIGH);
}

//--------------------------------------------------------------
//RFID functions are the ones below
void rightRFID(){
  stop();  
  delay(350);
  backward();
  delay(300);
  stop();
  delay(250);
  right();
  delay(600);
}

void leftRFID()
{
  stop();  
  delay(350);
  backward();
  delay(300);
  stop();
  delay(250);
  left();
  delay(600);
}

void rotateRFID()
{
  stop();
  delay(350);
  backwardForRt2();
  delay(400);
  stop();
  delay(100);
  backwardForRt1();
  delay(300);
  leftSensorValue = digitalRead(leftSensor);
  middleSensorValue = digitalRead(middlesensor);
  rightSensorValue = digitalRead(rightSensor);
}


void forwardRFID()
{
  forward();
  delay(150);
}