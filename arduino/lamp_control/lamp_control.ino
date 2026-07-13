// ==============================================
// HAND GESTURE LAMP CONTROL — Arduino side
// Board: SainSmart UNO R3 (Arduino Uno compatible)
// Pin 12 -> relay module signal pin
// ==============================================
//
// Listens on the serial port for single-character commands sent by the
// Python companion script (python/gesture_control.py) and drives a relay
// that switches a lamp on/off.
//
//   '1' -> turn lamp ON  (open hand detected)
//   '0' -> turn lamp OFF (closed hand / fist detected)

const int LAMP_PIN = 12;

int lampState = 0; // 0 = off, 1 = on

void setup() {
  pinMode(LAMP_PIN, OUTPUT);
  digitalWrite(LAMP_PIN, LOW); // start with the lamp off

  Serial.begin(9600);
  delay(2000); // let the serial connection stabilize before Python starts talking

  Serial.println("=================================");
  Serial.println("ARDUINO READY TO RECEIVE COMMANDS");
  Serial.println("=================================");
  Serial.println("Waiting for connection from Python...");
  Serial.println("");
  Serial.println("Expected commands:");
  Serial.println("  '1' - Turn lamp ON  (open hand)");
  Serial.println("  '0' - Turn lamp OFF (closed hand)");
  Serial.println("=================================");
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();

    Serial.print("Command received: ");
    Serial.println(command);

    if (command == '1') {
      digitalWrite(LAMP_PIN, HIGH); // relay closes the circuit
      lampState = 1;
      Serial.println(">>> LAMP ON (open hand detected) <<<");
    }
    else if (command == '0') {
      digitalWrite(LAMP_PIN, LOW); // relay opens the circuit
      lampState = 0;
      Serial.println(">>> LAMP OFF (closed hand detected) <<<");
    }
    else {
      Serial.print("Invalid command received: ");
      Serial.println(command);
      Serial.println("Send only '1' (on) or '0' (off)");
    }

    Serial.println(lampState == 1 ? "STATUS: LAMP ON" : "STATUS: LAMP OFF");
    Serial.println("---------------------------------");
  }
}
