import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pins

FACTORY = pins.setup()

import time
from datetime import datetime

from gpiozero import DigitalInputDevice

FLAME_SENSOR_PIN = 17
DURATION = 25
POLL = 0.01


def stamp():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def main():
    print(f"Pin factory: {FACTORY}")
    sensor = DigitalInputDevice(FLAME_SENSOR_PIN, pull_up=None, active_state=True)
    try:
        last = sensor.value
        changes = 0
        print(f"[{stamp()}] START  D0 = {last}")
        print(f"{DURATION} seconds of monitoring... Move a lighter toward / away from the sensor.")
        start = time.monotonic()
        while time.monotonic() - start < DURATION:
            value = sensor.value
            if value != last:
                changes += 1
                elapsed = time.monotonic() - start
                print(f"[{stamp()}] +{elapsed:5.2f}s  D0: {last} -> {value}")
                last = value
            time.sleep(POLL)
        print(f"[{stamp()}] END    D0 = {sensor.value}  (total changes: {changes})")
    finally:
        sensor.close()


if __name__ == "__main__":
    main()
