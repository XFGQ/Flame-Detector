"""SG90 servo testi: GPIO18.

Repo kokunden calistir:  python tests/test_servo.py
1) 90 -> 55 -> 125 -> 90 (her biri 1.5 sn)
2) 55'ten 125'e ve geri, 1'er derecelik adimlarla yavas tarama
Sonunda servo detach() edilir (sinyal kesilir).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pins

FACTORY = pins.setup()

import time

from gpiozero import AngularServo

SERVO_PIN = 18
MIN_ANGLE = 55
MAX_ANGLE = 125
CENTER = 90
HOLD = 1.5        # saniye, sabit konumlarda bekleme
STEP_DELAY = 0.08  # saniye, taramada her 1 derecelik adim
# Sure: 4 x 1.5 = 6 sn + 2 x 70 x 0.08 = 11.2 sn -> toplam ~18 sn (< 30 sn)


def main():
    print(f"Pin factory: {FACTORY}")
    servo = AngularServo(
        SERVO_PIN,
        min_angle=0,
        max_angle=180,
        min_pulse_width=0.0005,
        max_pulse_width=0.0024,
    )
    try:
        print("--- Sabit konumlar ---")
        for angle in (CENTER, MIN_ANGLE, MAX_ANGLE, CENTER):
            servo.angle = angle
            print(f"Aci: {angle}")
            time.sleep(HOLD)

        print(f"--- Yavas tarama {MIN_ANGLE} -> {MAX_ANGLE} -> {MIN_ANGLE} ---")
        servo.angle = MIN_ANGLE
        time.sleep(0.5)
        for angle in list(range(MIN_ANGLE, MAX_ANGLE + 1)) + list(range(MAX_ANGLE - 1, MIN_ANGLE - 1, -1)):
            servo.angle = angle
            if angle % 10 == 5:
                print(f"Aci: {angle}")
            time.sleep(STEP_DELAY)
        print("Bitti.")
    finally:
        servo.detach()
        servo.close()


if __name__ == "__main__":
    main()
