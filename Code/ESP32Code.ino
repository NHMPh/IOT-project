#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>
#include <Wire.h>
#include "MAX30105.h"
#include "heartRate.h"
#include "Adafruit_VL53L0X.h"
#include <Stepper.h>
#include <ESP32Servo.h>
Adafruit_VL53L0X lox = Adafruit_VL53L0X();
// WiFi and MQTT configuration
const char *ssid = "International University";
const char *password = "";
const char *mqttServer = "nhmph.serveftp.com"; //May not be availible
const int mqttPort = 1883;  // Changed to 1883
const char *mqttUser = "nhmph";
const char *mqttPassword = "49483";

// MQTT topic base
const char *username = "nhmph";
const char *device_name = "Living_room";  // Change as needed

// DHT Sensor
#define DHTPIN 15
#define DHTTYPE DHT11
DHT dht(DHTPIN, DHTTYPE);
#define GASSENSOR 34
#define SOUNDSENSOR 19
// Use plain WiFiClient for non-SSL
WiFiClient espClient;
PubSubClient client(espClient);

// Heart rate sensor
MAX30105 particleSensor;

const byte RATE_SIZE = 4;  // Number of samples for averaging
byte rates[RATE_SIZE];
byte rateSpot = 0;
long lastBeat = 0;

float beatsPerMinute;
int beatAvg;

const int motorIn1 = 5;
const int motorIn2 = 18;

const int stepsPerRevolution = 1024;  // depends on your stepper
Stepper curtainStepper(stepsPerRevolution, 14, 12, 27, 26);

const int servoPin = 25;  // example pin

Servo blindServo;

// Actuator Pins
const int relayPin_1 = 23;
const int trigPin = 16;
const int echoPin = 17;

//define sound speed in cm/uS
#define SOUND_SPEED 0.034

// Sensor Pins
const int lightLevelSensorPin = 32;
const int pirSensorPin = 33;

const int button_1 = 0;
const int button_2 = 2;

long duration;
float distanceCm;

float lastTemperature = NAN;
float lastHumidity = NAN;
int lastLightLevel = -1;
int lastPirMotion = -1;
int lastGasLevel = -1;
int lastSound = -1;
int lastBPM = -1;
int lastLaserDistance = -1;
int laserDistance = 0;
void setup() {
  Serial.begin(115200);
  Serial.println("Starting setup...");

  pinMode(motorIn1, OUTPUT);
  pinMode(motorIn2, OUTPUT);

  blindServo.attach(servoPin);

  // Initialize motor to off
  digitalWrite(motorIn1, LOW);
  digitalWrite(motorIn2, LOW);


  // Stepper motor speed
  curtainStepper.setSpeed(10);
  pinMode(relayPin_1, OUTPUT);
  pinMode(lightLevelSensorPin, INPUT);
  pinMode(pirSensorPin, INPUT);
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(button_2, INPUT_PULLDOWN);
  dht.begin();
  Serial.println("DHT sensor initialized");

  digitalWrite(relayPin_1, LOW);
  Serial.println("All outputs initialized to LOW");

  setupWiFi();


  // Initialize MAX30102
  if (!particleSensor.begin(Wire, I2C_SPEED_FAST)) {
    Serial.println("MAX30102 not found. Check wiring/power.");
    while (1)
      ;
  }
  particleSensor.setup();
  particleSensor.setPulseAmplitudeRed(0x0A);
  particleSensor.setPulseAmplitudeGreen(0);

  if (!lox.begin()) {
    Serial.println(F("Failed to boot VL53L0X"));
    while (1)
      ;
  }
  client.setServer(mqttServer, mqttPort);
  client.setCallback(mqttCallback);

  Serial.println("Setup complete.");
}

void setupWiFi() {
  Serial.print("Connecting to WiFi: ");
  Serial.println(ssid);

  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    Serial.print(".");
    delay(500);
  }

  Serial.println("\nWiFi connected.");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());
}

void mqttCallback(char *topic, byte *message, unsigned int length) {
  String msg;
  for (int i = 0; i < length; i++) {
    msg += (char)message[i];
  }
  Serial.println(String(topic));
  Serial.println(String(msg));
  String topicStr = String(topic);

  if (topicStr == "home/control/nhmph/living_room_light") {
    digitalWrite(relayPin_1, msg == "ON" ? HIGH : LOW);
    Serial.println(msg == "ON" ? "Light turned ON" : "Light turned OFF");

  } else if (topicStr == "home/control/nhmph/living_room_motor") {
    // Control DC motor via L298N
    if (msg == "FORWARD") {
      digitalWrite(motorIn1, HIGH);
      digitalWrite(motorIn2, LOW);
      Serial.println("Fan DC motor turned ON");
    } else if (msg == "BACKWARD") {
      digitalWrite(motorIn1, LOW);
      digitalWrite(motorIn2, HIGH);
      Serial.println("Fan DC motor turned OFF");
    }

  } else if (topicStr == "home/control/nhmph/living_room_step") {
    // Control stepper motor (open/close commands)
    if (msg == "STEP_FORWARD") {
      curtainStepper.step(stepsPerRevolution);  // Adjust steps to your curtain
      Serial.println("Curtain opening...");
    } else if (msg == "STEP_BACKWARD") {
      curtainStepper.step(-stepsPerRevolution);
      Serial.println("Curtain closing...");
    } else {
      Serial.println("Unknown curtain command: " + msg);
    }

  } else if (topicStr == "home/control/nhmph/living_room_servo/move_servo_to_angle") {
    // Move servo to angle (msg should be angle in degrees as string)
    int angle = msg.toInt();
    if (angle >= 0 && angle <= 180) {
      blindServo.write(angle);
      Serial.println("Blind servo moved to angle: " + String(angle));
    } else {
      Serial.println("Invalid servo angle: " + msg);
    }
  }
}

void reconnect() {
  while (!client.connected()) {
    Serial.println("Attempting MQTT connection...");
    if (client.connect("ESP32Client6", mqttUser, mqttPassword)) {
      Serial.println("MQTT connected.");

      client.subscribe("home/control/nhmph/living_room_light");
      client.subscribe("home/control/nhmph/living_room_motor");
      client.subscribe("home/control/nhmph/living_room_step");
      client.subscribe("home/control/nhmph/living_room_servo/move_servo_to_angle");
      Serial.println("Subscribed to light and fan topics.");
    } else {
      Serial.print("Failed, rc=");
      Serial.print(client.state());
      Serial.println(". Retrying in 5 seconds...");
      delay(5000);
    }
  }
}

unsigned long lastDebounce_1 = 0;
unsigned long lastDebounce_2 = 0;
const unsigned long debounceDelay = 50;

int lastButtonState_1 = HIGH;
int lastButtonState_2 = HIGH;

void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop();

  static unsigned long lastSensorSend = 0;

  int reading_1 = digitalRead(button_1);
  int reading_2 = digitalRead(button_2);
  unsigned long now = millis();

  // Button 1
  if (reading_1 != lastButtonState_1 && (now - lastDebounce_1 > debounceDelay)) {
    if (reading_1 == LOW) {
      digitalWrite(relayPin_1, !digitalRead(relayPin_1));
      Serial.println("Btn1 Press --------------------");
    }
    lastDebounce_1 = now;
  }
  lastButtonState_1 = reading_1;

  // Button 2
  if (reading_2 != lastButtonState_2 && (now - lastDebounce_2 > debounceDelay)) {
    if (reading_2 != LOW) {

      Serial.println("Btn2 Press --------------------");
    }
    lastDebounce_2 = now;
  }
  lastButtonState_2 = reading_2;

  if (now - lastSensorSend >= 100) {
    float h = dht.readHumidity();
    float t = dht.readTemperature();
    int lightLevelValue = digitalRead(lightLevelSensorPin);
    int pirMotionValue = digitalRead(pirSensorPin);
    int gasSensorValue = analogRead(GASSENSOR);
    int soundSensorValue = digitalRead(SOUNDSENSOR);

    String tempTopic = String("home/sensors/") + username + "/" + device_name + "/temperature";
    String humTopic = String("home/sensors/") + username + "/" + device_name + "/humidity";
    String lightLevelTopic = String("home/sensors/") + username + "/" + device_name + "/lightlevel";
    String pirMotionTopic = String("home/sensors/") + username + "/" + device_name + "/pir_motion";
    String gasSensorTopic = String("home/sensors/") + username + "/" + device_name + "/gas_sensor";
    String soundSensorTopic = String("home/sensors/") + username + "/" + device_name + "/sound_sensor";
    String ultrasonicTopic = String("home/sensors/") + username + "/" + device_name + "/ultrasonic_sensor";
    String bpmTopic = "home/sensors/nhmph/Living_room/heart_rate";
    String laserDistanceTopic = "home/sensors/nhmph/Living_room/laser_distance";
    // Temperature
    if (!isnan(t) && t != lastTemperature) {
      client.publish(tempTopic.c_str(), String(t).c_str());
      Serial.print("Temp: ");
      Serial.println(t);
      lastTemperature = t;
    }

    // Humidity
    if (!isnan(h) && h != lastHumidity) {
      client.publish(humTopic.c_str(), String(h).c_str());
      Serial.print("Humidity: ");
      Serial.println(h);
      lastHumidity = h;
    }

    // Light Level
    if (lightLevelValue != lastLightLevel) {
      client.publish(lightLevelTopic.c_str(), lightLevelValue == 1 ? "0" : "1");
      Serial.print("Light level: ");
      Serial.println(lightLevelValue);
      lastLightLevel = lightLevelValue;
    }

    // PIR Motion
    if (pirMotionValue != lastPirMotion) {
      client.publish(pirMotionTopic.c_str(), String(pirMotionValue).c_str());
      Serial.print("PIR motion: ");
      Serial.println(pirMotionValue);
      lastPirMotion = pirMotionValue;
    }
    // Gas sensor
    if (gasSensorValue < lastGasLevel - 15 || gasSensorValue > lastGasLevel + 15) {
      client.publish(gasSensorTopic.c_str(), String(gasSensorValue).c_str());
      Serial.print("Gas level: ");
      Serial.println(gasSensorValue);
      lastGasLevel = gasSensorValue;
    }
    // Sound sensor
    if (soundSensorValue != lastSound) {  // Only send when state changes
      client.publish(soundSensorTopic.c_str(), soundSensorValue == 1 ? "0" : "1");
      Serial.print("Sound detected: ");
      Serial.println(soundSensorValue);
      lastSound = soundSensorValue;
    }
    // Ultrasonic sensor measurement
    digitalWrite(trigPin, LOW);
    delayMicroseconds(2);
    digitalWrite(trigPin, HIGH);
    delayMicroseconds(10);
    digitalWrite(trigPin, LOW);

    duration = pulseIn(echoPin, HIGH);
    distanceCm = duration * SOUND_SPEED / 2;  // cm


    //Ultrasonic sensor
    static float lastDistance = -1;
    if (abs(distanceCm - lastDistance) > 1) {  // Publish if change > 1 cm
      client.publish(ultrasonicTopic.c_str(), String(distanceCm).c_str());
      Serial.print("Ultrasonic distance: ");
      Serial.print(distanceCm);
      Serial.println(" cm");
      lastDistance = distanceCm;
    }

    //heart rate sensor
    if (lastBPM < beatAvg - 5 || lastBPM > beatAvg + 5) {
      client.publish(bpmTopic.c_str(), String(beatAvg).c_str());
      Serial.print("BPM: ");
      Serial.println(beatAvg);
      lastBPM = beatAvg;
    }

    //laser sensor
    VL53L0X_RangingMeasurementData_t measure;
    lox.rangingTest(&measure, false);
    // lox.getRangingMeasurement(&measure, false);
    if (measure.RangeStatus != 4) {
      laserDistance = measure.RangeMilliMeter;
      if (laserDistance >= 8190)
        laserDistance = 0;
    } else {
      laserDistance = 0;
    }

    if (lastLaserDistance != laserDistance) {
      Serial.print("Distance (mm): ");
      Serial.println(laserDistance);
      Serial.println(lastLaserDistance);
      client.publish(laserDistanceTopic.c_str(), String(laserDistance).c_str());
      lastLaserDistance = laserDistance;
    }
    lastSensorSend = now;
  }
  long irValue = particleSensor.getIR();

  if (checkForBeat(irValue) == true) {
    //We sensed a beat!
    long delta = millis() - lastBeat;
    lastBeat = millis();

    beatsPerMinute = 60 / (delta / 1000.0);

    if (beatsPerMinute < 255 && beatsPerMinute > 20) {
      rates[rateSpot++] = (byte)beatsPerMinute;  //Store this reading in the array
      rateSpot %= RATE_SIZE;                     //Wrap variable

      //Take average of readings
      beatAvg = 0;
      for (byte x = 0; x < RATE_SIZE; x++)
        beatAvg += rates[x];
      beatAvg /= RATE_SIZE;
    }
  }
  if (irValue < 50000)
    beatAvg = 0;
}
