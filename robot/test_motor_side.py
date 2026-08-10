#!/usr/bin/env python3

import time
import serial

PORT = "/dev/serial0"
BAUDRATE = 115200
TEST_COMMAND = 100
TEST_TIME = 2.0


def send_command(ser, left, right):
    command = f"{left},{right}\n"
    ser.write(command.encode("utf-8"))
    ser.flush()
    print(f"TX: left={left}, right={right}")


def main():
    try:
        with serial.Serial(
            PORT,
            BAUDRATE,
            timeout=0.1
        ) as ser:

            time.sleep(1.0)

            print("\n[TEST 1] Raspberry Pi LEFT command only")
            print("어느 실제 바퀴가 도는지 확인하세요.")

            start = time.monotonic()

            while time.monotonic() - start < TEST_TIME:
                send_command(ser, TEST_COMMAND, 0)
                time.sleep(0.05)

            send_command(ser, 0, 0)
            time.sleep(2.0)

            print("\n[TEST 2] Raspberry Pi RIGHT command only")
            print("어느 실제 바퀴가 도는지 확인하세요.")

            start = time.monotonic()

            while time.monotonic() - start < TEST_TIME:
                send_command(ser, 0, TEST_COMMAND)
                time.sleep(0.05)

            send_command(ser, 0, 0)

            print("\n테스트 완료")

    except serial.SerialException as error:
        print(f"UART 오류: {error}")

    except KeyboardInterrupt:
        print("\n테스트 중단")


if __name__ == "__main__":
    main()
