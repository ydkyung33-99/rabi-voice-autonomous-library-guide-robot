from machine import UART


UART_ID = 2
UART_BAUDRATE = 115200


COMMAND_MOTOR = "MOTOR"

COMMAND_SENSOR_START = (
    "SENSOR_START"
)

COMMAND_SENSOR_STOP = (
    "SENSOR_STOP"
)


class UARTReceiver:

    def __init__(self):

        self.uart = UART(
            UART_ID,
            baudrate=UART_BAUDRATE
        )

        self.receive_buffer = ""


    def read_command(self):


        if self.uart.any():

            raw = self.uart.read()

            if raw is not None:

                self.receive_buffer += (
                    raw.decode(
                        "utf-8",
                        "ignore"
                    )
                )

        if "\n" not in self.receive_buffer:
            return None

        try:

            line, self.receive_buffer = (
                self.receive_buffer.split(
                    "\n",
                    1
                )
            )

            line = line.strip()

            if not line:
                return None


            upper_line = line.upper()

            if upper_line == "START":

                return (
                    COMMAND_SENSOR_START,
                )

            if upper_line == "STOP":

                return (
                    COMMAND_SENSOR_STOP,
                )


            parts = line.split(",")

            if len(parts) != 2:

                self.send_error()

                return None

            left = int(
                float(
                    parts[0].strip()
                )
            )

            right = int(
                float(
                    parts[1].strip()
                )
            )

            return (
                COMMAND_MOTOR,
                left,
                right
            )

        except Exception:

            self.send_error()

            return None


    def send_status(
        self,
        command_left,
        command_right,
        speed_left,
        speed_right
    ):

        message = (
            "OK,{},{},{:.1f},{:.1f}\n"
            .format(
                command_left,
                command_right,
                speed_left,
                speed_right
            )
        )

        self.uart.write(
            message
        )


    def send_sensor_started(self):

        self.uart.write(
            "SENSOR_STARTED\n"
        )


    def send_sensor_stopped(self):

        self.uart.write(
            "SENSOR_STOPPED\n"
        )


    def send_sensor_data(
        self,
        distance_cm
    ):

        if distance_cm is None:

            message = (
                "SENSOR,NA\n"
            )

        else:

            message = (
                "SENSOR,{:.2f}\n"
                .format(
                    distance_cm
                )
            )

        self.uart.write(
            message
        )


    def send_error(self):

        self.uart.write(
            "ERR\n"
        )
