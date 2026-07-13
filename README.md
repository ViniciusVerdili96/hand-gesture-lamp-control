# Hand Gesture Lamp Control

A computer-vision + embedded systems project that turns a lamp on and off using **hand gestures**, no buttons or switches involved.

A webcam feed is processed in real time with **OpenCV** and **MediaPipe Hands** to detect whether a hand is open or closed. The result is sent over a serial connection to an **Arduino**, which drives a relay wired to the lamp.

```
Open hand   ✋  ->  lamp ON
Closed hand ✊  ->  lamp OFF
```

## Demo

[Watch the demo video](media/demo.mp4)

## How it works

1. The Python script captures video from the webcam and runs MediaPipe's hand-landmark model on each frame.
2. It counts how many fingers are extended to classify the hand as **open** or **closed**.
3. When the gesture changes, a single character (`'1'` or `'0'`) is sent to the Arduino over serial.
4. The Arduino sketch reads that character and switches a relay connected to the lamp accordingly.

```
Webcam --> OpenCV / MediaPipe (Python) --> Serial (USB) --> Arduino --> Relay --> Lamp
```

## Hardware

- Arduino Uno (or compatible, e.g. SainSmart UNO R3)
- 1-channel relay module
- Lamp / bulb + socket (mains-rated relay and wiring if switching mains voltage)
- USB cable (Arduino <-> PC)
- Webcam

**Wiring**

| Arduino pin | Relay module pin |
|---|---|
| Pin 12      | Signal (IN)       |
| 5V          | VCC               |
| GND         | GND               |

The lamp is wired through the relay's switching contacts (NO/COM), not directly to the Arduino.

> ⚠️ If switching mains (110V/220V) voltage, make sure the relay module is rated for it and take proper electrical safety precautions.

## Software

- [Arduino IDE](https://www.arduino.cc/en/software) (to upload the sketch)
- Python 3.9+
- Dependencies listed in [requirements.txt](requirements.txt):
  - `opencv-python`
  - `mediapipe`
  - `pyserial`

## Project structure

```
.
├── arduino/
│   └── lamp_control/
│       └── lamp_control.ino   # Arduino sketch: reads serial commands, drives the relay
├── python/
│   └── gesture_control.py     # Webcam capture, gesture detection, serial communication
├── media/
│   └── demo.mp4                # Demo video
├── requirements.txt
└── README.md
```

## Getting started

1. **Upload the Arduino sketch**
   - Open `arduino/lamp_control/lamp_control.ino` in the Arduino IDE.
   - Select your board and port, then upload.

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set the serial port**
   - In `python/gesture_control.py`, update `ARDUINO_PORT` to match your system
     (e.g. `COM3` on Windows, `/dev/ttyUSB0` on Linux/macOS).

4. **Run it**
   ```bash
   python python/gesture_control.py
   ```
   Show an open or closed hand to the webcam and watch the lamp respond. Press `q` to quit.

## Possible extensions

- Support additional gestures (e.g. dimming via finger count).
- Replace the relay with a PWM-controlled dimmer for brightness control.
- Add sensor feedback (temperature, presence) and log readings to CSV, turning this into a small home-automation / data-acquisition node.

## Author

**Vinicius Verdili** — Computer Engineering student, working with Arduino, Python, and embedded systems.

## License

Licensed under the [MIT License](LICENSE).
