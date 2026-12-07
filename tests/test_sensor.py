"""KY-026 alev sensoru testi: GPIO17 (D0) degerini 25 saniye izler.

Repo kokunden calistir:  python tests/test_sensor.py
Deger her degistiginde zaman damgasiyla yazdirilir.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pins

FACTORY = pins.setup()

import time
from datetime import datetime

from gpiozero import DigitalInputDevice

FLAME_SENSOR_PIN = 17
DURATION = 25      # saniye
POLL = 0.01        # saniye


def stamp():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def main():
    print(f"Pin factory: {FACTORY}")
    # Modulun kendi cikis surucusu var; Pi'nin dahili pull direnci kullanilmiyor.
    # active_state=True: .value ham pin seviyesini verir (1 = HIGH, 0 = LOW).
    sensor = DigitalInputDevice(FLAME_SENSOR_PIN, pull_up=None, active_state=True)
    try:
        last = sensor.value
        changes = 0
        print(f"[{stamp()}] BASLANGIC  D0 = {last}")
        print(f"{DURATION} saniye izleniyor... Cakmagi sensore yaklastir / uzaklastir.")
        start = time.monotonic()
        while time.monotonic() - start < DURATION:
            value = sensor.value
            if value != last:
                changes += 1
                elapsed = time.monotonic() - start
                print(f"[{stamp()}] +{elapsed:5.2f}s  D0: {last} -> {value}")
                last = value
            time.sleep(POLL)
        print(f"[{stamp()}] BITIS      D0 = {sensor.value}  (toplam degisim: {changes})")
    finally:
        sensor.close()


if __name__ == "__main__":
    main()
