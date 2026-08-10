# follower_safety_node.py

import time
import requests

import rclpy
from rclpy.node import Node

from std_msgs.msg import Bool

import motor


# =========================================================
# 안전 감지 설정
# =========================================================

DROPOUT_THRESHOLD_CM = 80.0

RECOVERY_CONFIRM_COUNT = 3

SENSOR_DATA_TIMEOUT = 3.0

CHECK_PERIOD = 0.1

ESTOP_REPUBLISH_INTERVAL = 1.0

PI_API_KEY = "SuperSecretRobotKey2026!"
ALERT_URL = "https://what-small-smart-3-1.onrender.com/alert"

ALERT_COOLDOWN_SEC = 3.0

class FollowerSafetyNode(Node):
    """
    앱 안내가 활성화된 동안에만 센서값을 확인한다.

    /app/sensor_power = True
        센서 안전 감시 활성화

    /app/sensor_power = False
        센서 안전 감시 비활성화
    """

    def __init__(self):
        super().__init__("follower_safety_node")

        self.estop_pub = self.create_publisher(
            Bool,
            "/app/emergency_stop",
            10
        )

        self.sensor_power_sub = self.create_subscription(
            Bool,
            "/app/sensor_power",
            self.sensor_power_callback,
            10
        )

        self.timer = self.create_timer(
            CHECK_PERIOD,
            self.check_sensor
        )

        self.sensing_enabled = False
        self.is_dropped_out = False
        self.recovery_streak = 0

        self.last_processed_sample_time = None
        self.last_stale_log_time = 0.0
        self.last_estop_publish_time = 0.0
        self.last_alert_sent_at = 0.0

        self.get_logger().info(
            "Follower Safety Node Started"
        )

        self.get_logger().info(
            f"거리 기준: "
            f"{DROPOUT_THRESHOLD_CM:.1f}cm"
        )

        self.get_logger().info(
            "/app/sensor_power 대기 중"
        )


    def sensor_power_callback(self, msg):
        enabled = bool(msg.data)

        self.sensing_enabled = enabled

        if enabled:
            # ESP32 센서 측정 시작
            start_ok = motor.send_sensor_start()

            if start_ok:
                self.get_logger().info(
                    "센서 안전 감시 활성화"
                )
            else:
                self.get_logger().error(
                    "ESP32 센서 START 명령 전송 실패"
                )

            # 이전 이탈 상태 초기화
            self.is_dropped_out = False
            self.recovery_streak = 0
            self.last_processed_sample_time = None
            self.last_stale_log_time = 0.0
            self.last_estop_publish_time = 0.0

        else:
            # ESP32 센서 측정 정지
            stop_ok = motor.send_sensor_stop()

            if stop_ok:
                self.get_logger().info(
                    "센서 안전 감시 비활성화"
                )
            else:
                self.get_logger().error(
                    "ESP32 센서 STOP 명령 전송 실패"
                )

            # 이탈 상태 초기화
            self.is_dropped_out = False
            self.recovery_streak = 0
            self.last_processed_sample_time = None
            self.last_stale_log_time = 0.0
            self.last_estop_publish_time = 0.0

            # 센서 감시를 끌 때 긴급정지도 해제
            self.publish_estop(False)

    def publish_estop(self, value):
        msg = Bool()
        msg.data = bool(value)

        self.estop_pub.publish(msg)

        self.last_estop_publish_time = time.monotonic()

        self.get_logger().warn(
            f"/app/emergency_stop = {msg.data}"
        )

    def publish_estop(self, value):
        msg = Bool()
        msg.data = bool(value)

        self.estop_pub.publish(msg)

        self.last_estop_publish_time = time.monotonic()

        self.get_logger().warn(
            f"/app/emergency_stop = {msg.data}"
        )

    def send_alert(self, distance_cm, pir_value):
        now = time.time()

        if (
            now - self.last_alert_sent_at
            < ALERT_COOLDOWN_SEC
        ):
            return

        self.last_alert_sent_at = now

        try:
            response = requests.post(
                ALERT_URL,
                json={
                    "distance": distance_cm,
                    "pir": int(pir_value),
                    "api_key": PI_API_KEY
                },
                timeout=5.0
            )

            if response.ok:
                self.get_logger().info(
                    "Render 알림 전송 완료"
                )
            else:
                self.get_logger().warning(
                    f"Render 알림 전송 실패: "
                    f"status={response.status_code}, "
                    f"body={response.text}"
                )

        except requests.RequestException as error:
            self.get_logger().error(
                f"Render 알림 요청 오류: {error}"
            )

    def check_sensor(self):
        if not self.sensing_enabled:
            return

        distance_cm, pir_value, age_sec = (
            motor.get_sensor_data()
        )

        if age_sec == float("inf"):
            return

        if age_sec > SENSOR_DATA_TIMEOUT:
            now = time.monotonic()

            if (
                now - self.last_stale_log_time
                >= 1.0
            ):
                self.last_stale_log_time = now

                self.get_logger().warning(
                    f"센서 데이터가 오래되었습니다: "
                    f"age={age_sec:.2f}s"
                )

            return

        sample_time = (
            time.monotonic()
            - age_sec
        )

        if self.last_processed_sample_time is not None:
            sample_difference = abs(
                sample_time
                - self.last_processed_sample_time
            )

            if sample_difference < 0.05:
                return

        self.last_processed_sample_time = sample_time

        if distance_cm is None:
            self.get_logger().warning(
                "초음파 거리 측정 실패"
            )
            return

        self.get_logger().info(
            f"distance={distance_cm:.2f}cm, "
            f"PIR={pir_value}"
        )

        dropout_detected = (
            distance_cm > DROPOUT_THRESHOLD_CM
        )

        if dropout_detected:
            self.recovery_streak = 0

            if not self.is_dropped_out:
                self.is_dropped_out = True

                self.get_logger().error(
                    f"추종자 이탈 감지: "
                    f"거리 초과 "
                    f"({distance_cm:.1f}cm)"
                )

                self.publish_estop(True)

                self.send_alert(
                    distance_cm,
                    pir_value
                )

            else:
                now = time.monotonic()

                if (
                    now - self.last_estop_publish_time
                    >= ESTOP_REPUBLISH_INTERVAL
                ):
                    self.publish_estop(True)

            return

        if self.is_dropped_out:
            self.recovery_streak += 1

            self.get_logger().info(
                f"복귀 확인 "
                f"{self.recovery_streak}/"
                f"{RECOVERY_CONFIRM_COUNT}"
            )

            if (
                self.recovery_streak
                >= RECOVERY_CONFIRM_COUNT
            ):
                self.is_dropped_out = False
                self.recovery_streak = 0

                self.get_logger().info(
                    "추종자 정상 복귀 확인"
                )

                self.publish_estop(False)

        else:
            self.recovery_streak = 0


def main(args=None):
    rclpy.init(args=args)

    node = FollowerSafetyNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
