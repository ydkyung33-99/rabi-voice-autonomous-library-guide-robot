# odom_publisher.py

import math

import rclpy
from rclpy.node import Node

from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster

import motor


# =========================================================
# 로봇 및 엔코더 스펙
# =========================================================

# 바퀴 지름
WHEEL_DIAMETER = 0.130

# 바퀴 둘레
WHEEL_CIRCUMFERENCE = (
    math.pi * WHEEL_DIAMETER
)

# 좌우 바퀴 중심 사이 거리
TRACK_WIDTH = 0.378

# 실제 바퀴 1회전 실측값
#
# 측정 결과:
# 왼쪽 바퀴 1회전 ≈ 3793 count
#
# 이론값:
# 11 × 169 × 2 = 3718
#
# 우선 실측값을 사용한다.
PULSES_PER_REV = 3793.0


# =========================================================
# 오도메트리 설정
# =========================================================

# 오도메트리 발행 주기: 20Hz
ODOM_UPDATE_PERIOD = 0.05

# 이 시간보다 UART 데이터가 오래되면 속도 0 처리
ENCODER_DATA_TIMEOUT = 0.5

# 디버그 출력
ODOM_DEBUG = True

# 디버그 출력 주기
ODOM_DEBUG_INTERVAL = 0.5


# =========================================================
# OdomPublisher
# =========================================================

class OdomPublisher(Node):

    def __init__(self):
        super().__init__("odom_publisher")

        # -------------------------------------------------
        # /odom publisher
        # -------------------------------------------------

        self.odom_pub = self.create_publisher(
            Odometry,
            "/odom",
            10
        )

        # -------------------------------------------------
        # TF broadcaster
        # -------------------------------------------------

        self.tf_broadcaster = (
            TransformBroadcaster(self)
        )

        # -------------------------------------------------
        # 로봇 위치 상태
        # -------------------------------------------------

        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0

        # -------------------------------------------------
        # 시간 상태
        # -------------------------------------------------

        self.last_time = (
            self.get_clock().now()
        )

        self.last_debug_time = (
            self.get_clock().now()
        )

        # -------------------------------------------------
        # 20Hz timer
        # -------------------------------------------------

        self.timer = self.create_timer(
            ODOM_UPDATE_PERIOD,
            self.update_odom
        )

        self.get_logger().info(
            "Odom Publisher Started"
        )

        self.get_logger().info(
            f"Wheel diameter="
            f"{WHEEL_DIAMETER:.3f} m, "
            f"wheel circumference="
            f"{WHEEL_CIRCUMFERENCE:.4f} m, "
            f"track width="
            f"{TRACK_WIDTH:.3f} m, "
            f"pulses/rev="
            f"{PULSES_PER_REV:.1f}"
        )


    # =====================================================
    # 오도메트리 업데이트
    # =====================================================

    def update_odom(self):
        now = self.get_clock().now()

        dt = (
            now - self.last_time
        ).nanoseconds / 1e9

        self.last_time = now

        if dt <= 0.0:
            return

        # 비정상적으로 긴 주기가 발생하면
        # 큰 거리 점프를 방지한다.
        if dt > 0.2:
            dt = ODOM_UPDATE_PERIOD

        # -------------------------------------------------
        # 엔코더 PPS 가져오기
        # -------------------------------------------------

        left_pps, right_pps = (
            motor.get_signed_encoder_speed()
        )

        response_age = (
            motor.get_last_response_age()
        )

        # UART 데이터가 오래되었다면 정지 상태로 처리
        if response_age > ENCODER_DATA_TIMEOUT:
            left_pps = 0.0
            right_pps = 0.0

        # -------------------------------------------------
        # PPS -> 바퀴 선속도 변환
        # -------------------------------------------------

        v_left = (
            left_pps
            / PULSES_PER_REV
            * WHEEL_CIRCUMFERENCE
        )

        v_right = (
            right_pps
            / PULSES_PER_REV
            * WHEEL_CIRCUMFERENCE
        )

        # -------------------------------------------------
        # Differential Drive 운동학
        # -------------------------------------------------

        linear_velocity = (
            v_left + v_right
        ) / 2.0

        angular_velocity = (
            v_right - v_left
        ) / TRACK_WIDTH

        # -------------------------------------------------
        # 위치 적분
        # -------------------------------------------------

        delta_theta = (
            angular_velocity * dt
        )

        # 적분 구간 중앙 각도 사용
        middle_theta = (
            self.theta
            + delta_theta / 2.0
        )

        delta_distance = (
            linear_velocity * dt
        )

        delta_x = (
            delta_distance
            * math.cos(middle_theta)
        )

        delta_y = (
            delta_distance
            * math.sin(middle_theta)
        )

        self.x += delta_x
        self.y += delta_y
        self.theta += delta_theta

        # theta를 -pi ~ +pi로 정규화
        self.theta = math.atan2(
            math.sin(self.theta),
            math.cos(self.theta)
        )

        # -------------------------------------------------
        # Quaternion 계산
        # -------------------------------------------------

        quaternion_z = math.sin(
            self.theta / 2.0
        )

        quaternion_w = math.cos(
            self.theta / 2.0
        )

        # -------------------------------------------------
        # TF: odom -> base_link
        # -------------------------------------------------

        transform = TransformStamped()

        transform.header.stamp = (
            now.to_msg()
        )

        transform.header.frame_id = (
            "odom"
        )

        transform.child_frame_id = (
            "base_link"
        )

        transform.transform.translation.x = (
            self.x
        )

        transform.transform.translation.y = (
            self.y
        )

        transform.transform.translation.z = (
            0.0
        )

        transform.transform.rotation.x = 0.0
        transform.transform.rotation.y = 0.0

        transform.transform.rotation.z = (
            quaternion_z
        )

        transform.transform.rotation.w = (
            quaternion_w
        )

        self.tf_broadcaster.sendTransform(
            transform
        )

        # -------------------------------------------------
        # /odom 메시지 생성
        # -------------------------------------------------

        odom = Odometry()

        odom.header.stamp = now.to_msg()
        odom.header.frame_id = "odom"
        odom.child_frame_id = "base_link"

        # 위치
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.position.z = 0.0

        # 방향
        odom.pose.pose.orientation.x = 0.0
        odom.pose.pose.orientation.y = 0.0

        odom.pose.pose.orientation.z = (
            quaternion_z
        )

        odom.pose.pose.orientation.w = (
            quaternion_w
        )

        # 속도
        odom.twist.twist.linear.x = (
            linear_velocity
        )

        odom.twist.twist.linear.y = 0.0

        odom.twist.twist.angular.z = (
            angular_velocity
        )

        # -------------------------------------------------
        # Covariance
        # -------------------------------------------------

        odom.pose.covariance[0] = 0.02
        odom.pose.covariance[7] = 0.02
        odom.pose.covariance[35] = 0.05

        odom.twist.covariance[0] = 0.02
        odom.twist.covariance[7] = 0.02
        odom.twist.covariance[35] = 0.05

        self.odom_pub.publish(odom)

        # -------------------------------------------------
        # 디버그 출력
        # -------------------------------------------------

        if ODOM_DEBUG:
            debug_elapsed = (
                now - self.last_debug_time
            ).nanoseconds / 1e9

            if (
                debug_elapsed
                >= ODOM_DEBUG_INTERVAL
            ):
                left_cmd, right_cmd = (
                    motor.get_last_command()
                )

                print(
                    "\n"
                    f"[ODOM] "
                    f"CMD=({left_cmd}, "
                    f"{right_cmd}) | "
                    f"PPS=({left_pps:.1f}, "
                    f"{right_pps:.1f}) | "
                    f"VEL=({v_left:.3f}, "
                    f"{v_right:.3f}) m/s | "
                    f"v={linear_velocity:.3f} m/s | "
                    f"w={angular_velocity:.3f} rad/s | "
                    f"x={self.x:.3f}, "
                    f"y={self.y:.3f}, "
                    f"theta="
                    f"{math.degrees(self.theta):.2f} deg | "
                    f"UART age="
                    f"{response_age:.3f}s"
                )

                self.last_debug_time = now


# =========================================================
# main
# =========================================================

def main(args=None):
    rclpy.init(args=args)

    node = OdomPublisher()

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

