# Smart Flame Detector

A Raspberry Pi 5 flame detector that scans with a servo-mounted KY-026 sensor, raises a local buzzer and LED alarm, and streams sensor readings over MQTT to a Node-RED dashboard.

> Project 3: Fire detection, **AID403 – Internet of Things**, International University of Sarajevo

## Overview

The project has two independent programs that run on the Raspberry Pi:

- **Servo scan + alarm (`main.py`):** the SG90 servo sweeps the KY-026 flame sensor back and forth between 30° and 150° (a 120° field centered at 90°, 1.2 s per direction in 3° steps). If the sensor sees a flame, the passive buzzer sounds (2500 Hz PWM) and the LED lights up. The terminal prints the servo angle where the flame was detected. The alarm stays on for 1 second after the last detection, which filters out the sensor's flicker.
- **MQTT publisher (`mqtt_publisher.py`):** reads the flame sensor every 0.5 seconds and publishes each reading as JSON to a Mosquitto broker running on the Pi. The LED mirrors the sensor state. The program also publishes an `online`/`offline` status message, which the broker keeps (retained) and sends to new subscribers.

On the laptop, a **Node-RED** flow subscribes to the sensor topic. A dashboard shows the readings on a live chart, along with a text status (`FLAME DETECTED` / `No flame`).

## Project report and demo

- [Project report (PDF)](report/Fire-Detection-Project-Report.pdf)
- [Demonstration video](report/media/flame-detection-demo.mp4): a burning match in front of the sensor turns on the LED and the buzzer
- Setup photos: [overview 1](report/media/setup-overview-1.jpg), [overview 2](report/media/setup-overview-2.jpg), [overview 3](report/media/setup-overview-3.jpg), [sensor on servo](report/media/sensor-on-servo.jpg)

## Architecture

```mermaid
flowchart LR
    S[KY-026 flame sensor] -->|GPIO17| P[Raspberry Pi 5<br/>Python: mqtt_publisher.py]
    P -->|JSON over MQTT<br/>flamedetector/data| B[Mosquitto broker<br/>on the Pi, port 1883]
    B -->|subscribe| N[Node-RED<br/>on the laptop]
    N --> D[Dashboard chart<br/>+ status text]
```

## Screenshots

![MQTT publisher and subscriber terminals](pics/mqtt-publisher-terminal.png)

`mqtt_publisher.py` running on the Pi (right) and `mosquitto_sub` receiving the JSON messages on `flamedetector/data` (left).

![Node-RED editor overview](pics/node-red-editor-overview.png)

The Node-RED editor with the imported flow, the `xfgq-pi` MQTT broker configuration node and incoming messages in the debug sidebar.

![Node-RED flow](pics/node-red-flow.png)

The flow: the MQTT input node feeds the flame chart, the status text and a debug node.

![Dashboard with no flame](pics/node-red-dashboard-no-flame.png)

The dashboard while no flame is present: the status reads "No flame" and the chart stays at 0.

![Dashboard with flame detections](pics/node-red-dashboard-flame-detected.png)

The dashboard after a lighter was held near the sensor: the chart shows the detections as spikes to 1.

![Debug messages with no flame](pics/node-red-debug-messages-no-flame.png)

Debug sidebar with incoming payloads while no flame is present (`flame: 0`).

![Debug messages with flame](pics/node-red-debug-messages-flame.png)

Debug sidebar with incoming payloads during a detection (`flame: 1`).

## Hardware

- Raspberry Pi 5 (8 GB) with a 32 GB microSD card (Raspberry Pi OS 64-bit)
- Official 27 W USB-C power supply
- KY-026 flame sensor (only the digital output D0 is used; the Pi has no analog input)
- SG90 micro servo
- Passive buzzer (2 pins)
- Red 5 mm LED
- 2 × 330 Ω resistors (one for the LED, one in series with the buzzer)
- Breadboard
- Jumper wires (female-female and male-female)

> **Note on resistors:** The course parts list specifies a 150 Ω resistor for the LED. We did not have a 150 Ω resistor, so we used a 330 Ω one instead. The LED is slightly dimmer, and the current (about 4 mA) stays well within the safe limit for a GPIO pin. The passive buzzer is also connected through a 330 Ω series resistor.

## Wiring

Physical pin numbers refer to the 40-pin header. The code uses BCM GPIO numbers.

| Physical pin | Function | BCM | Connected to |
|---|---|---|---|
| 1 | 3.3V | – | KY-026 `+` (3.3V only, never 5V) |
| 2 | 5V | – | SG90 red (power) |
| 6 | GND | – | KY-026 `G` |
| 9 | GND | – | SG90 brown (ground) |
| 11 | GPIO17 | 17 | KY-026 `D0` (digital output) |
| 12 | GPIO18 | 18 | SG90 orange (signal, hardware PWM capable) |
| 13 | GPIO27 | 27 | 330 Ω resistor → passive buzzer `+` |
| 14 | GND | – | Passive buzzer `-` |
| 15 | GPIO22 | 22 | 330 Ω resistor → LED anode (long leg) |
| 20 | GND | – | LED cathode (short leg) |

Notes:

- The KY-026 D0 output is **active-high** on our module: `0` with no flame, `1` with a flame. Its sensitivity is set with the blue potentiometer on the module.
- The passive buzzer does not sound on DC; it needs a PWM signal (the code uses 2500 Hz at 50% duty cycle). No transistor is used and pin 4 (5V) is left unconnected.

Detailed wiring references (in Turkish):

- [WIRING.txt](connections-and-instructions/WIRING.txt): pin table, breadboard positions, jumper colors and component test status
- [Flame Detector Kablolama Semasi-1.pdf](connections-and-instructions/Flame%20Detector%20Kablolama%20Semasi-1.pdf): header orientation and per-component wiring diagram. All connections match the current setup except the buzzer: the PDF shows an earlier active buzzer module (KY-012) powered from pin 4, which is no longer used. The passive buzzer with the 330 Ω resistor described in the buzzer PDF below and in `WIRING.txt` replaces it.
- [Buzzer Basit Baglanti.pdf](connections-and-instructions/Buzzer%20Basit%20Baglanti.pdf): breadboard layout for the passive buzzer with the 330 Ω resistor

## Software stack

- Python 3
- [gpiozero](https://gpiozero.readthedocs.io/): GPIO control (installed with apt, together with lgpio)
- [paho-mqtt](https://pypi.org/project/paho-mqtt/): MQTT client
- [python-dotenv](https://pypi.org/project/python-dotenv/): loads MQTT settings from `.env`
- [Mosquitto](https://mosquitto.org/): MQTT broker on the Pi
- [Node-RED](https://nodered.org/) with [@flowfuse/node-red-dashboard](https://dashboard.flowfuse.com/): dashboard on the laptop

On the Raspberry Pi 5, `RPi.GPIO` and `pigpio` do not work, and gpiozero's `LGPIOFactory` cannot open the 40-pin header automatically. Opening it requires the chip number that the header has on this system (`gpiochip15`). `pins.py` tries `LGPIOFactory(chip=15)` first and falls back to `RPiGPIOFactory` (provided by `rpi-lgpio`) if that fails. Every script calls `pins.setup()` before it creates any gpiozero device.

## Project structure

```
.
├── main.py                       Servo scan with flame-triggered buzzer and LED alarm
├── mqtt_publisher.py             Publishes flame sensor readings as JSON over MQTT
├── pins.py                       Selects a working gpiozero pin factory on the Pi 5
├── requirements.txt              pip dependencies
├── .env.example                  Template for the MQTT connection settings (.env)
├── config/
│   └── mosquitto/
│       └── flamedetector.conf    Mosquitto listener and authentication settings
├── node-red/
│   └── flame-dashboard.json      Node-RED flow and dashboard (import into Node-RED)
├── tests/
│   ├── test_sensor.py            Monitors the flame sensor output for 25 s
│   ├── test_led.py               Blinks the LED 5 times
│   ├── test_buzzer.py            Plays 5 beeps on the passive buzzer at given frequencies
│   ├── test_servo.py             Fixed positions and a slow 55°–125° servo sweep
│   └── test_servo_sweep.py       Fast 30°–150° servo sweep, repeated 5 times
├── connections-and-instructions/
│   ├── WIRING.txt                Wiring reference and component test status
│   ├── Flame Detector Kablolama Semasi-1.pdf   Wiring diagram
│   └── Buzzer Basit Baglanti.pdf               Passive buzzer breadboard layout
└── pics/                         Screenshots used in this README
```

## Setup – Raspberry Pi

1. Install the system packages:

   ```bash
   sudo apt update
   sudo apt install python3-gpiozero python3-lgpio python3-venv python3-pip git mosquitto mosquitto-clients
   ```

2. Clone the repository and create a virtual environment that can see the system GPIO libraries:

   ```bash
   git clone https://github.com/XFGQ/Flame-Detector.git
   cd Flame-Detector
   python3 -m venv --system-site-packages venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. Check that a pin factory can be opened:

   ```bash
   python -c "import pins; print('Factory:', pins.setup())"
   ```

4. Create the `.env` file from the template and set the MQTT password:

   ```bash
   cp .env.example .env
   nano .env
   ```

   | Variable | Default | Meaning |
   |---|---|---|
   | `MQTT_HOST` | `localhost` | Broker address |
   | `MQTT_PORT` | `1883` | Broker port |
   | `MQTT_USER` | `flame` | Broker user name |
   | `MQTT_PASSWORD` | (empty) | Broker password; set the same one you create in the next step |
   | `DEVICE_ID` | `xfgq-pi` | Value of the `device` field in every message |

   `.env` is listed in `.gitignore` and must never be committed.

5. Configure Mosquitto. The provided config listens on port 1883 on all interfaces and only accepts clients with a user name and password:

   ```bash
   sudo cp config/mosquitto/flamedetector.conf /etc/mosquitto/conf.d/
   sudo mosquitto_passwd -c /etc/mosquitto/passwd flame
   sudo chown mosquitto: /etc/mosquitto/passwd
   sudo chmod 0700 /etc/mosquitto/passwd
   sudo systemctl restart mosquitto
   ```

   `mosquitto_passwd` asks for the password interactively. The `-c` flag creates a new file and overwrites an existing one, so leave it out when you add more users later.

## Setup – Laptop (Node-RED)

1. Install [Node.js](https://nodejs.org/) (LTS), then install and start Node-RED:

   ```bash
   sudo npm install -g --unsafe-perm node-red
   node-red
   ```

2. Open the editor at <http://localhost:1880>. Go to **Menu → Manage palette → Install**, then search for and install `@flowfuse/node-red-dashboard`.
3. Go to **Menu → Import**, select `node-red/flame-dashboard.json` and import it.
4. Double-click the **Pi sensor data** node and edit the `xfgq-pi` broker:
   - **Connection:** the server is `xfgq-pi.local`, port `1883`. Change it to your Pi's hostname or IP address if it differs.
   - **Security:** enter the Mosquitto user name (`flame`) and password. Credentials are not stored in the exported flow file, so you have to enter them after every import.
5. Click **Deploy**. The MQTT node should show `connected`.
6. Open the dashboard at <http://localhost:1880/dashboard>.

## Usage

Run the scripts on the Pi from the repository root with the virtual environment activated (`source venv/bin/activate`). Stop them with `Ctrl+C`.

Servo scan with the buzzer and LED alarm:

```bash
python main.py
```

MQTT publisher:

```bash
python mqtt_publisher.py
```

> **Warning:** `main.py` and `mqtt_publisher.py` use the same GPIO pins (the sensor on GPIO17 and the LED on GPIO22). Do not run them at the same time: the second one fails with a "GPIO busy" error.

To check the MQTT messages on the Pi without Node-RED, use `mosquitto_sub` (replace `<password>` with the broker password):

```bash
mosquitto_sub -h localhost -p 1883 -u flame -P '<password>' -t 'flamedetector/#' -v
```

## MQTT topics & payload

| Topic | QoS | Retained | Payload |
|---|---|---|---|
| `flamedetector/data` | 0 | no | JSON sensor reading, every 0.5 s |
| `flamedetector/status` | 1 | yes | `online` on connect, `offline` on shutdown (also set as the last will) |

Example `flamedetector/data` payload:

```json
{"device": "xfgq-pi", "timestamp": "2026-12-07T15:29:55+00:00", "flame": 1}
```

- `device`: `DEVICE_ID` from `.env`
- `timestamp`: UTC time in ISO 8601 format, to the second
- `flame`: `1` if a flame is detected, `0` otherwise

## Hardware tests

The scripts in `tests/` check each component on its own. Run them from the repository root on the Pi:

```bash
python tests/test_sensor.py              # prints every change of the sensor output D0 for 25 s
python tests/test_led.py                 # blinks the LED 5 times (0.5 s on / 0.5 s off)
python tests/test_buzzer.py              # 5 beeps at 2500 Hz
python tests/test_buzzer.py 1500 3500    # 5 beeps at each given frequency
python tests/test_buzzer.py all          # 5 beeps each at 2500, 1500 and 3500 Hz
python tests/test_servo.py               # 90° → 55° → 125° → 90°, then a slow 55°–125° sweep
python tests/test_servo_sweep.py         # 30°–150° sweep, 1 s per direction, 5 times
```

Do not run a test while `main.py` or `mqtt_publisher.py` is running, because they use the same pins.

## Roadmap

- [x] Hardware setup (Raspberry Pi 5, OS, Python environment, GPIO)
- [x] Component tests (flame sensor, LED, passive buzzer, servo)
- [x] Servo scan with buzzer and LED alarm
- [x] MQTT publisher
- [x] Node-RED dashboard
- [ ] Publish the flame direction (servo angle) over MQTT (optional)
- [ ] Verify detections with a camera (optional)

## Authors

- Furkan Duman ([XFGQ](https://github.com/XFGQ))
- Ömer Faruk Yaşar
