import json
import os
import signal
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt
from dotenv import load_dotenv

import pins

pins.setup()
from gpiozero import LED, DigitalInputDevice

load_dotenv()
HOST = os.getenv("MQTT_HOST", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
USER = os.getenv("MQTT_USER")
PASSWORD = os.getenv("MQTT_PASSWORD")
DEVICE = os.getenv("DEVICE_ID", "xfgq-pi")

TOPIC_DATA = "flamedetector/data"
TOPIC_STATUS = "flamedetector/status"
INTERVAL = 0.5

FLAME_ACTIVE_LOW = False

sensor = DigitalInputDevice(17)
led = LED(22)
running = True


def flame_detected():
    raw = sensor.value
    return raw == 0 if FLAME_ACTIVE_LOW else raw == 1


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"[MQTT] Bağlantı reddedildi: {reason_code}")
    else:
        print(f"[MQTT] {HOST}:{PORT} adresine bağlandı")
        client.publish(TOPIC_STATUS, "online", qos=1, retain=True)


def on_disconnect(client, userdata, flags, reason_code, properties):
    print(f"[MQTT] Bağlantı koptu: {reason_code}")


def stop(*_):
    global running
    running = False


def main():
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"{DEVICE}-publisher")
    client.username_pw_set(USER, PASSWORD)
    client.will_set(TOPIC_STATUS, "offline", qos=1, retain=True)
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.connect(HOST, PORT, keepalive=30)
    client.loop_start()

    previous = None
    try:
        while running:
            flame = flame_detected()
            led.value = 1 if flame else 0
            payload = {
                "device": DEVICE,
                "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "flame": 1 if flame else 0,
            }
            client.publish(TOPIC_DATA, json.dumps(payload), qos=0)
            if flame != previous:
                print(f"{payload['timestamp']}  {'ALEV VAR' if flame else 'alev yok'}")
                previous = flame
            time.sleep(INTERVAL)
    finally:
        client.publish(TOPIC_STATUS, "offline", qos=1, retain=True).wait_for_publish(timeout=2)
        client.loop_stop()
        client.disconnect()
        led.off()
        led.close()
        sensor.close()
        print("Kapatıldı.")


if __name__ == "__main__":
    main()
