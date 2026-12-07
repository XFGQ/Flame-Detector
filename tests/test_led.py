"""LED testi: GPIO22'deki LED'i 5 kez yakip sondurur (0.5 sn).

Repo kokunden calistir:  python tests/test_led.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pins

FACTORY = pins.setup()

import time

from gpiozero import LED

LED_PIN = 22
BLINKS = 5
DELAY = 0.5  # saniye


def main():
    print(f"Pin factory: {FACTORY}")
    led = LED(LED_PIN)
    try:
        for i in range(1, BLINKS + 1):
            led.on()
            print(f"{i}/{BLINKS}  LED YANIK")
            time.sleep(DELAY)
            led.off()
            print(f"{i}/{BLINKS}  LED SONUK")
            time.sleep(DELAY)
        print("Bitti.")
    finally:
        led.off()
        led.close()


if __name__ == "__main__":
    main()
