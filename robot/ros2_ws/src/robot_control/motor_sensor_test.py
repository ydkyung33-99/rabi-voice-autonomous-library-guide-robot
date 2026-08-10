import time
import motor

print("모터 + 센서 수신 테스트 시작")
print("종료: Ctrl+C")

try:
    while True:
        # ESP32가 OK와 SENSOR를 보내도록 정지 명령을 반복 전송
        motor.send_motor(0, 0)

        distance, pir, age = motor.get_sensor_data()

        print(
            f"\n[TEST] distance={distance}, "
            f"pir={pir}, age={age:.2f}s"
        )

        time.sleep(0.2)

except KeyboardInterrupt:
    print("\n테스트 종료")

finally:
    motor.close_motor()
