import time
import motor

TEST_SPEED = 220
TEST_TIME = 5.0
SEND_INTERVAL = 0.05

try:
    print("3초 후 기존 제자리 회전 시작")
    time.sleep(3.0)

    start_time = time.time()

    while time.time() - start_time < TEST_TIME:
        motor.send_motor(-TEST_SPEED, TEST_SPEED)
        time.sleep(SEND_INTERVAL)

finally:
    motor.send_motor(0, 0)
