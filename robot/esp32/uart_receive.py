# uart_receive.py
from machine import UART


UART_ID = 2
UART_BAUDRATE = 115200

# ESP32 UART2 기본 핀:
# TX = GPIO17
# RX = GPIO16


class UARTReceiver:
    def __init__(self):
        self.uart = UART(
            UART_ID,
            baudrate=UART_BAUDRATE
        )

        self.receive_buffer = ""

    def read_command(self):
        """
        Raspberry Pi 명령 형식:
            left,right\n

        반환:
            (left, right)
        또는
            None
        """

        # 새 바이트가 있으면 먼저 버퍼에 채워 넣는다.
        # (uart.any()가 False라도 이전에 남은 줄이 버퍼에
        #  있을 수 있으므로, 아래 파싱 단계는 항상 실행한다.)
        if self.uart.any():
            raw = self.uart.read()

            if raw is not None:
                self.receive_buffer += raw.decode(
                    "utf-8",
                    "ignore"
                )

        if "\n" not in self.receive_buffer:
            return None

        try:
            line, self.receive_buffer = (
                self.receive_buffer.split("\n", 1)
            )

            line = line.strip()

            if not line:
                return None

            parts = line.split(",")

            if len(parts) != 2:
                self.send_error()
                return None

            left = int(float(parts[0].strip()))
            right = int(float(parts[1].strip()))

            return left, right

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
        """
        Raspberry Pi teleop.py가 기대하는 형식:
            OK,left,right,m1_pps,m2_pps\n
        """

        message = (
            "OK,{},{},{:.1f},{:.1f}\n"
            .format(
                command_left,
                command_right,
                speed_left,
                speed_right
            )
        )

        self.uart.write(message)

    def send_error(self):
        self.uart.write("ERR\n")

