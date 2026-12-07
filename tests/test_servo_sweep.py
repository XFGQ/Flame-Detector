"""SG90 hizli tarama testi: GPIO18.

Repo kokunden calistir:  python tests/test_servo_sweep.py
Servo 30 -> 150 derece (120 derecelik alan, merkez 90) arasini 1 saniyede
gidip 1 saniyede geri doner; bu gidis-donus 5 kez tekrarlanir.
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
CENTER = 90
START_ANGLE = 30
END_ANGLE = 150     # 150 - 30 = 120 derece
SWEEP_TIME = 1.0    # saniye, bir yondeki tarama suresi
REPEATS = 5
STEP = 3            # derece; 40 adim x 25 ms = 1 sn (servo PWM periyodu 20 ms)
# Sure: 0.5 + 5 x 2 x 1 sn + 0.5 = ~11 sn (< 30 sn)


def sweep(servo, start, end):
    """start'tan end'e SWEEP_TIME saniyede esit adimlarla gider."""
    direction = 1 if end > start else -1
    angles = list(range(start, end, direction * STEP)) + [end]
    steps = len(angles) - 1
    t0 = time.monotonic()
    for i, angle in enumerate(angles):
        servo.angle = angle
        # Her adimi planlanan zamana hizala, boylece toplam sure ~SWEEP_TIME olur.
        target = t0 + SWEEP_TIME * (i + 1) / (steps + 1)
        time.sleep(max(0.0, target - time.monotonic()))
    return time.monotonic() - t0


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
        servo.angle = START_ANGLE
        print(f"Baslangic: {START_ANGLE} derece")
        time.sleep(0.5)
        for i in range(1, REPEATS + 1):
            t_fwd = sweep(servo, START_ANGLE, END_ANGLE)
            t_back = sweep(servo, END_ANGLE, START_ANGLE)
            print(f"{i}/{REPEATS}  {START_ANGLE}->{END_ANGLE}: {t_fwd:.2f} sn  |  "
                  f"{END_ANGLE}->{START_ANGLE}: {t_back:.2f} sn")
        servo.angle = CENTER
        print(f"Merkeze donuldu: {CENTER} derece")
        time.sleep(0.5)
        print("Bitti.")
    finally:
        servo.detach()
        servo.close()


if __name__ == "__main__":
    main()
