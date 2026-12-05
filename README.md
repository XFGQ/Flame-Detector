# Smart Flame Detector

A term project for the **AID403 – Internet of Things** course at the International University of Sarajevo.

**Authors:** Furkan Duman, Ömer Faruk Yaşar

## Overview

A KY-026 flame sensor mounted on a servo slowly sweeps a 70° field of view (55°–125°, centered at 90°). When a flame is detected, a buzzer sounds, an LED lights up, and the detection angle is recorded. The data will be shown live on a web dashboard, and a project website is also planned.

> **Status:** Only the Raspberry Pi environment and GPIO setup are done so far. The servo sweep, flame detection logic, web dashboard, project website and MQTT messaging are **planned** (see [Roadmap](#roadmap)).

## Hardware

- Raspberry Pi 5 (8 GB)
- 32 GB microSD card (Raspberry Pi OS 64-bit)
- KY-026 Flame Sensor (only the digital output **DO** is used; the Pi has no ADC)
- SG90 micro servo
- Active buzzer module (KY-012)
- Red 5 mm LED + 220 Ω resistor
- Breadboard
- Jumper wires
- Official 27W USB-C power supply

## Wiring

| Component | Wire / Pin | Raspberry Pi physical pin | GPIO |
|-----------|------------|---------------------------|------|
| KY-026 Flame Sensor | VCC | Pin 1 (3.3V) | – |
| | GND | Pin 6 (GND) | – |
| | DO | Pin 11 | GPIO17 |
| SG90 Servo | Red (power) | Pin 2 (5V) | – |
| | Brown (ground) | Pin 9 (GND) | – |
| | Orange (signal) | Pin 12 | GPIO18 (hardware PWM capable) |
| Buzzer module (KY-012) | VCC | Pin 4 (5V) | – |
| | GND | Pin 14 (GND) | – |
| | I/O | Pin 13 | GPIO27 |
| Red LED | Anode → 220 Ω resistor | Pin 15 | GPIO22 |
| | Cathode | Pin 20 (GND) | – |

**Notes:**

- The KY-026 must be powered from **3.3V**, because the Raspberry Pi GPIO pins are **not 5V tolerant**.
- The sensor's DO output goes **LOW** when a flame is detected (active-low).

## Software Stack

- Python 3
- [gpiozero](https://gpiozero.readthedocs.io/)
- Flask + Flask-SocketIO *(planned)*
- Mosquitto MQTT *(planned)*
- SQLite *(planned)*

## Raspberry Pi 5 GPIO Note

- The original `RPi.GPIO` library and `pigpio` do **not** work on the Raspberry Pi 5.
- On this system, the `pinctrl-rp1` chip that drives the 40-pin header shows up as `gpiochip15`, and gpiozero's `LGPIOFactory` cannot open it.
- `pins.py` first tries `LGPIOFactory`; if that fails, it falls back to `RPiGPIOFactory` (provided by `rpi-lgpio`).
- **Every script must call `pins.setup()` at the start**, before creating any gpiozero devices.

## Setup

1. Install system packages:

   ```bash
   sudo apt update
   sudo apt install python3-gpiozero python3-lgpio python3-venv python3-pip git sqlite3 gpiod mosquitto mosquitto-clients
   ```

2. Create and activate a virtual environment (with access to the system-installed GPIO libraries):

   ```bash
   python3 -m venv --system-site-packages venv
   source venv/bin/activate
   ```

3. Install Python dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Test the GPIO pin factory:

   ```bash
   python -c "import pins; print('Factory:', pins.setup())"
   ```

## Roadmap

- [x] Raspberry Pi 5 environment setup (OS, SSH, networking, Python venv, GPIO)
- [ ] Phase 1: Servo sweep (55°–125°) + flame detection + buzzer & LED alarm
- [ ] Phase 2: Web dashboard (Flask) – live status, detection angle, event history (SQLite)
- [ ] Phase 3: MQTT messaging between the device and the dashboard
- [ ] Project website
- [ ] Phase 4 (optional): Camera snapshot verification and Telegram notifications

## Expected Outcomes

- Detect the presence of a flame and its direction (servo angle)
- Local audible and visual alarm (buzzer + LED)
- Remote monitoring dashboard
- Event logging

## Safety

- Before connecting or disconnecting any wires, shut down the Pi (`sudo shutdown now`) and unplug the power cable.
- Use only a small, controlled flame (e.g. a lighter) for testing, and keep it away from the wires.
- IR flame sensors can give false alarms in direct sunlight.

## Project Structure

```
.
├── pins.py            # GPIO pin factory setup for Raspberry Pi 5
├── requirements.txt   # Python dependencies (pip)
├── README.md
└── .gitignore
```
