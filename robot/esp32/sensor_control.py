from machine import Pin, time_pulse_us
import time


ULTRASONIC_TRIG_PIN = 23
ULTRASONIC_ECHO_PIN = 19


SENSOR_INTERVAL = 0.10

ECHO_TIMEOUT_US = 30000

SOUND_SPEED_CM_PER_US = 0.0343


class SensorController:

    def __init__(self):


        self.trig = Pin(
            ULTRASONIC_TRIG_PIN,
            Pin.OUT
        )

        self.echo = Pin(
            ULTRASONIC_ECHO_PIN,
            Pin.IN
        )


        self.enabled = False
        self.last_measurement_ms = None

        self.trig.value(0)


    def start(self):

        self.enabled = True

        self.last_measurement_ms = None


    def stop(self):

        self.enabled = False
        self.last_measurement_ms = None

        self.trig.value(0)


    def is_enabled(self):
        return self.enabled


    def read_distance_cm(self):

        try:

            self.trig.value(0)
            time.sleep_us(2)

            self.trig.value(1)
            time.sleep_us(10)
            self.trig.value(0)

            pulse_us = time_pulse_us(
                self.echo,
                1,
                ECHO_TIMEOUT_US
            )


            if pulse_us < 0:
                return None

            distance_cm = (
                pulse_us
                * SOUND_SPEED_CM_PER_US
                / 2.0
            )

            return distance_cm

        except Exception:
            return None


    def update(self):

        if not self.enabled:
            return None

        now_ms = time.ticks_ms()

        if self.last_measurement_ms is not None:

            elapsed_ms = time.ticks_diff(
                now_ms,
                self.last_measurement_ms
            )

            if elapsed_ms < int(
                SENSOR_INTERVAL * 1000
            ):
                return None

        self.last_measurement_ms = now_ms

        distance_cm = (
            self.read_distance_cm()
        )

        return distance_cm
