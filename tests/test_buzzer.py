"""Pasif buzzer testi: GPIO27'de PWM ile 5 kisa bip.

Repo kokunden calistir:
    python tests/test_buzzer.py              # 2500 Hz
    python tests/test_buzzer.py 1500 3500    # verilen frekanslar sirayla
    python tests/test_buzzer.py all          # 2500, 1500, 3500 sirayla

Pasif buzzer DC ile otmez; PWM (value=0.5) ile ton uretilir.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pins

FACTORY = pins.setup()

import time

from gpiozero import PWMOutputDevice

BUZZER_PIN = 27
DEFAULT_FREQS = [2500]
ALL_FREQS = [2500, 1500, 3500]
BEEPS = 5
ON_TIME = 0.2   # saniye
OFF_TIME = 0.3  # saniye
MAX_RUNTIME = 30  # saniye


def parse_freqs(args):
    if not args:
        return DEFAULT_FREQS
    if args == ["all"]:
        return ALL_FREQS
    return [int(a) for a in args]


def main():
    freqs = parse_freqs(sys.argv[1:])
    print(f"Pin factory: {FACTORY}")
    start = time.monotonic()
    for freq in freqs:
        if time.monotonic() - start > MAX_RUNTIME - BEEPS * (ON_TIME + OFF_TIME) - 1:
            print("30 sn sinirina gelindi, durduruluyor.")
            break
        buzzer = PWMOutputDevice(BUZZER_PIN, frequency=freq, initial_value=0)
        try:
            print(f"--- {freq} Hz: {BEEPS} bip ---")
            for i in range(1, BEEPS + 1):
                buzzer.value = 0.5
                print(f"{i}/{BEEPS}  BIP")
                time.sleep(ON_TIME)
                buzzer.value = 0
                time.sleep(OFF_TIME)
        finally:
            buzzer.value = 0
            buzzer.close()
        time.sleep(1.0)
    print("Bitti.")


if __name__ == "__main__":
    main()
