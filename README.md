# 라비: 음성인식 자율주행 도서관 안내로봇

안양대학교 2026 캡스톤 디자인 51분반 · 팀 **먼작똑** (정보전기전자공학과 윤도경, 유소연, 오주희)

## 1. 주제 설명

도서관에서는 책을 검색한 뒤에도 이용자가 직접 서가를 찾아가야 합니다. **라비**는 앱이나 음성으로 책을 검색하면 해당 서가까지 자율주행으로 안내하는 로봇입니다.

### 동작 흐름

1. 앱에서 도서 검색 (제목, 저자, 청구기호, 음성)
2. 서가 좌표를 로봇에 전송
3. Nav2로 경로를 계산해 서가까지 자율주행
4. 도착하면 안내 완료, 이후 출발 위치로 자동 복귀

주행 중에는 장애물을 피해 이동하고, 이용자가 80cm보다 멀어지면 멈추고 알림을 보냅니다. 다시 가까워지면 주행을 재개합니다.

### 주요 기능

| 기능 | 내용 |
|---|---|
| 도서 검색 | 웹 앱 검색과 음성 검색 |
| 지도 작성 | LiDAR + SLAM Toolbox |
| 자율주행 | AMCL 위치 추정 + Navigation2 |
| 장애물 회피 | LiDAR |
| 이용자 이탈 감지 | 초음파 거리 측정 |
| 앱 연동 | 주행 상태, 안내 메시지, 이탈 알림 |
| 자동 복귀 | 안내 종료 후 일정 시간이 지나면 출발 위치로 이동 |

## 2. 시스템 구성

```
[웹 앱 / 서버]  ──WebSocket──  [Raspberry Pi 4]  ──UART──  [ESP32]  ──DIR/PWM──  [MDD10A + DC 모터 2개]
 React, Vosk                    ROS2 Humble                 속도 제어
 Node.js, MongoDB               SLAM, AMCL, Nav2            엔코더, 초음파
                                LiDAR X4 Pro, IMU
```

- 구동 방식: 차동구동
- 전원: 14.8V 배터리 2개 (제어부용 5V 강압, 모터용)

> 웹 앱과 서버 코드는 이 저장소에 포함되어 있지 않습니다.

## 3. 파일 구조 (변경 시 이야기해 주기)

```
M_J_T/
├── robot/
│   ├── esp32/                  # 모터·초음파 제어 (MicroPython)
│   ├── ros2_ws/src/
│   │   ├── robot_control/      # 주행 제어, 오도메트리, 이탈 감지, 키보드 조작
│   │   ├── robot_navigation/   # Nav2 설정, 목적지 이동
│   │   ├── robot_slam/         # SLAM 설정, 디버그 마커
│   │   ├── launch/             # robot_state_publisher 실행
│   │   └── test/               # IMU, 직진·회전, UART 실험 코드
│   ├── description/            # 로봇 URDF
│   ├── debug/                  # TF 트리 기록
│   └── README.md               # 터미널별 실행 메모
├── hardware/
│   ├── bom/                    # 구매·정산 내역
│   ├── schematic/              # 회로도 (Altium, PDF)
│   └── pcb/                    # PCB 설계, Gerber·드릴 파일
├── docs/                       # 최종 발표자료, 결과보고서
├── firmware/                   # backend/frontend 자리표시 폴더 (코드 없음)
└── data/                       # logs/maps/raw 자리표시 폴더 (데이터 없음)
```

### 주요 코드

| 파일 | 역할 |
|---|---|
| `esp32/main.py` | 메인 루프, 명령이 0.5초 끊기면 모터 정지 |
| `esp32/motor_control.py` | PWM 출력, 엔코더, 속도 제어 |
| `esp32/uart_receive.py` | UART 명령 파싱과 응답 |
| `esp32/sensor_control.py` | 초음파 거리 측정 |
| `robot_control/cmd_vel_to_motor.py` | `/cmd_vel`을 모터 명령으로 변환. 오도메트리, 이탈 감지 노드도 함께 실행 |
| `robot_control/motor.py` | ESP32와 UART 통신 |
| `robot_control/odom_publisher.py` | 엔코더 + MPU6050으로 `/odom`, TF 발행 |
| `robot_control/follower_safety_node.py` | 이용자 이탈 감지와 비상정지 |
| `robot_control/teleop.py` | 키보드 수동 조작 (지도 작성용) |
| `robot_navigation/goto_pose.py` | 책 ID의 좌표로 이동, 비상정지 시 일시정지 후 재개 |

## 4. UART 프로토콜 (115200 baud)

| 방향 | 메시지 | 의미 |
|---|---|---|
| Pi → ESP32 | `left,right` | 모터 명령 (-500 ~ 500) |
| Pi → ESP32 | `START` / `STOP` | 초음파 측정 켜기/끄기 |
| ESP32 → Pi | `OK,left,right,m1_pps,m2_pps` | 모터 상태 |
| ESP32 → Pi | `SENSOR,distance_cm` | 초음파 거리 |

### ESP32 핀

| 장치 | 핀 |
|---|---|
| M1 (오른쪽 바퀴) | PWM 25, DIR 26, 엔코더 14 / 13 |
| M2 (왼쪽 바퀴) | PWM 21, DIR 22, 엔코더 34 / 35 |
| 초음파 | TRIG 23, ECHO 19 |
| UART2 | TX 17, RX 16 |

GPIO 34, 35는 내부 풀업이 없어 외부 풀업이 필요합니다.

## 5. 실행 방법

환경: Ubuntu + ROS2 Humble, `ydlidar_ros2_driver`, slam_toolbox, Navigation2. Python 패키지는 `pyserial`, `mpu6050`, `requests`를 사용합니다.

ESP32에는 `robot/esp32/`의 파일 4개를 올립니다.

각 명령은 별도 터미널에서 실행합니다. 터미널마다 `source /opt/ros/humble/setup.bash`를 먼저 실행하세요.

```bash
# LiDAR
source ~/ydlidar_ws/install/setup.bash
ros2 launch ydlidar_ros2_driver ydlidar_launch.py

# 주행 제어 + 오도메트리 + 이탈 감지
cd robot/ros2_ws/src/robot_control
python3 cmd_vel_to_motor.py
```

**지도 작성**

```bash
ros2 run slam_toolbox async_slam_toolbox_node --ros-args --params-file robot/ros2_ws/src/robot_slam/config/mapper_params_online_async.yaml

cd robot/ros2_ws/src/robot_control
python3 teleop.py
```

`teleop.py`는 모터 UART를 직접 사용하므로 `cmd_vel_to_motor.py`와 동시에 실행하지 마세요.

**자율주행**

```bash
ros2 launch robot/ros2_ws/src/robot_navigation/launch/navigation.launch.py map:=<지도.yaml 전체 경로>

cd robot/ros2_ws/src/robot_navigation
python3 goto_pose.py <책 ID>
```

### 실행 전 확인

- `navigation.launch.py`와 `bringup_launch.py`에 `/home/soyeon/M_J_T/...` 경로가 고정되어 있어 환경에 맞게 수정해야 합니다.
- `goto_pose.py`가 읽는 `book_locations.json`(책 ID별 좌표)과 지도 파일은 저장소에 없습니다.
- 이탈 감지는 `/app/follower_check_enable` 신호가 들어올 때만 켜집니다. 이 신호를 보내는 앱 연동 브리지는 저장소에 없습니다.
- 이탈 알림을 보내려면 환경변수 `PI_API_KEY`를 설정해야 합니다.

## 6. 문서

- [최종 발표자료](docs/라비_캡스톤디자인_최종발표.pdf)
- [결과보고서](docs/캡스톤%20디자인%20결과보고서_먼작똑.hwp)
- [회로도 PDF](hardware/schematic/Lib_Guide_Robot.pdf)
