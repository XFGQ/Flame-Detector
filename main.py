import pins

pins.setup()

import time

from gpiozero import LED, AngularServo, DigitalInputDevice, PWMOutputDevice

FLAME_SENSOR_PIN = 17
SERVO_PIN = 18
BUZZER_PIN = 27
LED_PIN = 22

START_ANGLE = 30
END_ANGLE = 150
SWEEP_TIME = 1.2
STEP = 3
POLL = 0.005
ALARM_HOLD = 1.0
BUZZER_FREQUENCY = 2500

sensor = DigitalInputDevice(FLAME_SENSOR_PIN, pull_up=None, active_state=True)
servo = AngularServo(
    SERVO_PIN,
    min_angle=0,
    max_angle=180,
    min_pulse_width=0.0005,
    max_pulse_width=0.0024,
)
buzzer = PWMOutputDevice(BUZZER_PIN, frequency=BUZZER_FREQUENCY, initial_value=0)
led = LED(LED_PIN)

last_flame = None
alarm_on = False


def set_alarm(on, angle):
    global alarm_on
    if on == alarm_on:
        return
    alarm_on = on
    if on:
        buzzer.value = 0.5
        led.on()
        print(f"{time.strftime('%H:%M:%S')}  ALEV ALGILANDI  aci: {angle}")
    else:
        buzzer.value = 0
        led.off()
        print(f"{time.strftime('%H:%M:%S')}  alarm bitti")


def listen(duration, angle):
    global last_flame
    end = time.monotonic() + duration
    while True:
        now = time.monotonic()
        if sensor.value:
            last_flame = now
        set_alarm(last_flame is not None and now - last_flame < ALARM_HOLD, angle)
        if now >= end:
            break
        time.sleep(POLL)


def sweep(start, end):
    direction = 1 if end > start else -1
    angles = list(range(start, end, direction * STEP)) + [end]
    step_time = SWEEP_TIME / len(angles)
    for angle in angles:
        servo.angle = angle
        listen(step_time, angle)


def main():
    print("Tarama basladi. Durdurmak icin Ctrl+C.")
    servo.angle = START_ANGLE
    listen(0.5, START_ANGLE)
    while True:
        sweep(START_ANGLE, END_ANGLE)
        sweep(END_ANGLE, START_ANGLE)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nDurduruldu.")
    finally:
        buzzer.value = 0
        led.off()
        servo.detach()
        for device in (sensor, servo, buzzer, led):
            device.close()
