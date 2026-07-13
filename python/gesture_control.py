"""
Hand Gesture Lamp Control — Python side.

Uses a webcam feed + MediaPipe Hands to detect whether the user's hand is
open or closed, then sends a single-character command over serial to an
Arduino that drives a relay connected to a lamp.

    Open hand   -> sends '1' -> lamp ON
    Closed hand -> sends '0' -> lamp OFF
"""

import cv2
import mediapipe as mp
import serial
import time

# ========== CONFIGURATION ==========
ARDUINO_PORT = "COM3"  # change to match your system (COM3/COM4 on Windows, /dev/ttyUSB0 on Linux, etc.)
BAUD_RATE = 9600
OPEN_HAND_FINGER_THRESHOLD = 4  # 4 or 5 fingers open counts as an "open hand" gesture

FINGERTIP_LANDMARKS = [8, 12, 16, 20]  # index, middle, ring, pinky
FINGER_BASE_LANDMARKS = [6, 10, 14, 18]


def connect_to_arduino(port: str, baud_rate: int) -> serial.Serial:
    try:
        connection = serial.Serial(port, baud_rate, timeout=1)
        time.sleep(2)  # give the Arduino time to reset after the serial connection opens
        print(f"Connected to Arduino on port {port}")
        return connection
    except serial.SerialException:
        print(f"Error: could not connect to Arduino on port {port}")
        print("Check: 1) correct port  2) Arduino is plugged in  3) sketch has been uploaded")
        raise SystemExit(1)


def count_open_fingers(hand_landmarks, handedness_label: str) -> int:
    """Counts how many fingers are extended (0-5) for a detected hand."""
    open_fingers = 0

    # Thumb needs special-casing since it moves sideways rather than up/down
    if handedness_label == "Right":
        if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
            open_fingers += 1
    else:  # Left hand
        if hand_landmarks.landmark[4].x > hand_landmarks.landmark[3].x:
            open_fingers += 1

    for tip, base in zip(FINGERTIP_LANDMARKS, FINGER_BASE_LANDMARKS):
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[base].y:
            open_fingers += 1

    return open_fingers


def detect_gesture(open_fingers: int) -> str:
    return "open" if open_fingers >= OPEN_HAND_FINGER_THRESHOLD else "closed"


def main() -> None:
    arduino = connect_to_arduino(ARDUINO_PORT, BAUD_RATE)

    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.5,
    )

    capture = cv2.VideoCapture(0)
    if not capture.isOpened():
        print("Error: could not open the webcam")
        raise SystemExit(1)

    print("System started. Show your hand to the camera...")
    print("Open hand   -> turns the lamp ON")
    print("Closed hand -> turns the lamp OFF")
    print("Press 'q' to quit\n")

    previous_gesture = None

    try:
        while True:
            success, frame = capture.read()
            if not success:
                break

            frame = cv2.flip(frame, 1)  # mirror for a more natural view
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(frame_rgb)

            current_gesture = None

            if results.multi_hand_landmarks:
                for hand_landmarks, handedness in zip(
                    results.multi_hand_landmarks, results.multi_handedness
                ):
                    mp_drawing.draw_landmarks(
                        frame,
                        hand_landmarks,
                        mp_hands.HAND_CONNECTIONS,
                        mp_drawing.DrawingSpec(color=(0, 0, 255), thickness=2),
                        mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2),
                    )

                    hand_side = handedness.classification[0].label
                    open_fingers = count_open_fingers(hand_landmarks, hand_side)
                    current_gesture = detect_gesture(open_fingers)

                    cv2.putText(
                        frame, f"Fingers open: {open_fingers}", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2,
                    )
                    cv2.putText(
                        frame, f"Gesture: {current_gesture.upper()}", (10, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2,
                    )

            # Only send a command over serial when the gesture actually changes
            if current_gesture and current_gesture != previous_gesture:
                if current_gesture == "open":
                    arduino.write(b"1")
                    print("Sent: LAMP ON (open hand)")
                    cv2.putText(
                        frame, "LAMP ON", (10, 150),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2,
                    )
                elif current_gesture == "closed":
                    arduino.write(b"0")
                    print("Sent: LAMP OFF (closed hand)")
                    cv2.putText(
                        frame, "LAMP OFF", (10, 150),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2,
                    )
                previous_gesture = current_gesture

            cv2.putText(
                frame, "Press 'q' to quit", (10, frame.shape[0] - 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1,
            )

            cv2.imshow("Hand Gesture Recognition - Lamp Control", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        print("\nShutting down...")
        arduino.write(b"0")  # make sure the lamp is off on exit
        arduino.close()
        capture.release()
        cv2.destroyAllWindows()
        print("System stopped.")


if __name__ == "__main__":
    main()
