import time
import serial

PORT = "/dev/serial0"
BAUDRATE = 115200

ser = serial.Serial(
    port=PORT,
    baudrate=BAUDRATE,
    timeout=0.1,
    write_timeout=0.1
)

print(f"[OPEN] {PORT} @ {BAUDRATE}")
print("ESP32 UART 감시 시작. 종료: Ctrl+C")

try:
    # 센서 시작 명령
    ser.write(b"START\n")
    ser.flush()

    while True:
        raw = ser.readline()

        if not raw:
            continue

        line = raw.decode(
            "utf-8",
            errors="replace"
        ).strip()

        print(f"[RX] {line}")

except KeyboardInterrupt:
    print("\n테스트 종료")

finally:
    try:
        ser.write(b"0,0\n")
        ser.write(b"STOP\n")
        ser.flush()
        time.sleep(0.1)
    except Exception:
        pass

    ser.close()
