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
END_ANGLE = 150
SWEEP_TIME = 1.0
REPEATS = 5
STEP = 3


def sweep(servo, start, end):
    direction = 1 if end > start else -1
    angles = list(range(start, end, direction * STEP)) + [end]
    steps = len(angles) - 1
    t0 = time.monotonic()
    for i, angle in enumerate(angles):
        servo.angle = angle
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
        print(f"Start: {START_ANGLE} degrees")
        time.sleep(0.5)
        for i in range(1, REPEATS + 1):
            t_fwd = sweep(servo, START_ANGLE, END_ANGLE)
            t_back = sweep(servo, END_ANGLE, START_ANGLE)
            print(f"{i}/{REPEATS}  {START_ANGLE}->{END_ANGLE}: {t_fwd:.2f} s  |  "
                  f"{END_ANGLE}->{START_ANGLE}: {t_back:.2f} s")
        servo.angle = CENTER
        print(f"Returned to center: {CENTER} degrees")
        time.sleep(0.5)
        print("Done.")
    finally:
        servo.detach()
        servo.close()


if __name__ == "__main__":
    main()
