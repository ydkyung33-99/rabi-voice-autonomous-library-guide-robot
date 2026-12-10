# 라비: 음성인식 자율주행 도서관 안내로봇

안양대학교 2026 캡스톤 디자인 51분반 · 팀 **먼작똑** (정보전기전자공학과 윤도경, 유소연, 오주희)

## 1. 주제 설명

**라비**는 앱이나 음성으로 책을 검색하면 해당 서가까지 자율주행으로 안내하는 로봇입니다.

### 동작 흐름

1. 웹 앱에서 도서 검색 (제목, 저자, 청구기호, ISBN 또는 음성)
2. 책 상세 화면에서 **로봇으로 안내받기**를 누르면 책 ID가 로봇에 전달됨
3. 로봇이 책 ID에 해당하는 서가 좌표로 Nav2 자율주행
4. 도착하면 앱에 안내 완료 표시, 이후 복귀 위치(ID `0000`)로 이동

주행 중에는 LiDAR로 장애물을 피하고, 초음파로 이용자와의 거리를 확인합니다. 이용자가 80cm보다 멀어지면 멈추고 앱에 알림을 보내며, 다시 가까워지면 주행을 재개합니다.

### 주요 기능

| 기능 | 내용 |
|---|---|
| 도서 검색 | 제목·저자·청구기호·ISBN 검색, 브라우저 음성 인식 + AI 키워드 추출 |
| 지도 작성 | LiDAR + SLAM Toolbox |
| 자율주행 | AMCL 위치 추정 + Navigation2 |
| 장애물 회피 | LiDAR |
| 이용자 이탈 감지 | 초음파 거리 측정, 비상정지 후 재개 |
| 앱 연동 | 주행 상태 실시간 표시, 이탈 경고 알림 |
| 자동 복귀 | 안내 종료 후 일정 시간이 지나면 복귀 위치로 이동 |

## 2. 시스템 구성

```
[웹 앱]  ──HTTP / WebSocket──  [Node.js 서버]  ──WebSocket──  [rosbridge]  ──  [Raspberry Pi 4]  ──UART──  [ESP32]  ──  [MDD10A + DC 모터 2개]
 React                          도서 API, MongoDB                              ROS2 Humble                속도 제어
 음성 검색                       /ros 중계, 이탈 알림                            SLAM, AMCL, Nav2           엔코더, 초음파
                                                                              LiDAR X4 Pro, IMU
```

### 앱과 로봇 사이의 ROS2 토픽

| 토픽 | 방향 | 내용 |
|---|---|---|
| `/app/book_request` | 앱 → 로봇 | 책 ID (`"0001"`, 복귀는 `"0000"`) |
| `/app/nav_status` | 로봇 → 앱 | `navigating:0001`, `succeeded:0001` 등 상태 |
| `/app/emergency_stop` | 로봇 내부 | 이용자 이탈 시 `True`, 주행 중단 |

상태 코드: `idle`, `navigating`, `succeeded`, `failed`, `canceled`, `busy`, `not_found`, `invalid_request`

### 하드웨어

- 구동: 차동구동 (DC 기어드 모터 2개, MDD10A 드라이버)
- 센서: YDLiDAR X4 Pro, MPU-6050, 초음파 센서, 모터 엔코더
- 전원: 14.8V 배터리 → 5V 강압 회로 (자체 제작 PCB)

## 3. 파일 구조 (변경 시 이야기해 주기)

```
M_J_T/
├── firmware/
│   ├── frontend/               # 웹 앱 (React + Vite + Tailwind, Vercel 배포)
│   └── backend/                # 서버 (Node.js + Express + MongoDB)
├── robot/
│   ├── app_nav_bridge.py       # 앱 요청 → goto_pose.py 실행, 상태 발행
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
└── data/                       # logs/maps/raw 자리표시 폴더 (데이터 없음)
```

### 웹 앱 (`firmware/frontend`)

| 경로 / 파일 | 역할 |
|---|---|
| `/` (`pages/Home.jsx`) | 도서 검색, 상세 보기, 안내 요청, 도착 후 자동 복귀 |
| `/buzzer` (`pages/BuzzerMonitor.jsx`) | 이용자 이탈 경고 실시간 모니터 (소리 + 이력) |
| `/admin-robot` (`pages/AdminRobot.jsx`) | 로봇 상태 확인, 수동 복귀 명령 |
| `hooks/useRosbridge.js` | 서버 `/ros`로 로봇 연결, 책 요청 발행, 상태 구독 |
| `hooks/useVoiceSearch.js` | 브라우저 음성 인식 → 서버 키워드 추출 |
| `hooks/useAlertSocket.js` | 서버 `/alerts-ws`에서 이탈 경고 수신 |
| `components/ui/` | shadcn/ui 공통 컴포넌트 |

### 서버 (`firmware/backend`)

| 파일 | 역할 |
|---|---|
| `index.js` | 메인 서버 (아래 API) |
| `books.json` | 샘플 도서 데이터, DB가 비어 있으면 자동 등록 |
| `app.py` | 이전 버전의 Flask 서버 (현재 구조에서는 사용하지 않음) |

| API | 내용 |
|---|---|
| `GET /books?search=` | 도서 검색 |
| `GET /books/:id` | 도서 상세 |
| `GET /robot-status` | 마지막 로봇 상태 |
| `POST /extract-keyword` | 음성 문장에서 검색어 추출 (Groq, 실패 시 정규식) |
| `POST /alert` | 로봇의 이탈 경고 수신 (`PI_API_KEY` 인증) |
| `GET /alerts` | 경고 이력 |
| `WS /ros` | 앱 ↔ rosbridge 중계 |
| `WS /alerts-ws` | 이탈 경고 실시간 전달 |

### 로봇 (`robot`)

| 파일 | 역할 |
|---|---|
| `app_nav_bridge.py` | `/app/book_request` 수신 → `goto_pose.py` 실행 → `/app/nav_status` 발행 |
| `robot_navigation/goto_pose.py` | 책 ID의 좌표로 이동, 비상정지 시 일시정지 후 재개 |
| `robot_control/cmd_vel_to_motor.py` | `/cmd_vel`을 모터 명령으로 변환. 오도메트리, 이탈 감지 노드도 함께 실행 |
| `robot_control/motor.py` | ESP32와 UART 통신 |
| `robot_control/odom_publisher.py` | 엔코더 + MPU6050으로 `/odom`, TF 발행 |
| `robot_control/follower_safety_node.py` | 이용자 이탈 감지, 비상정지, 서버로 경고 전송 |
| `robot_control/teleop.py` | 키보드 수동 조작 (지도 작성용) |
| `esp32/main.py` | 메인 루프, 명령이 0.5초 끊기면 모터 정지 |
| `esp32/motor_control.py` | PWM 출력, 엔코더, 속도 제어 |
| `esp32/uart_receive.py` | UART 명령 파싱과 응답 |
| `esp32/sensor_control.py` | 초음파 거리 측정 |

## 4. ESP32 UART 프로토콜 (115200 baud)

| 방향 | 메시지 | 의미 |
|---|---|---|
| Pi → ESP32 | `left,right` | 모터 명령 (-500 ~ 500) |
| Pi → ESP32 | `START` / `STOP` | 초음파 측정 켜기/끄기 |
| ESP32 → Pi | `OK,left,right,m1_pps,m2_pps` | 모터 상태 |
| ESP32 → Pi | `SENSOR,distance_cm` | 초음파 거리 |

| 장치 | ESP32 핀 |
|---|---|
| M1 (오른쪽 바퀴) | PWM 25, DIR 26, 엔코더 14 / 13 |
| M2 (왼쪽 바퀴) | PWM 21, DIR 22, 엔코더 34 / 35 |
| 초음파 | TRIG 23, ECHO 19 |
| UART2 | TX 17, RX 16 |

GPIO 34, 35는 내부 풀업이 없어 외부 풀업이 필요합니다.

## 5. 실행 방법

### 서버

```bash
cd firmware/backend
npm install
npm install mongoose        # package.json에 빠져 있음
MONGODB_URI=<MongoDB 주소> ROSBRIDGE_URL=ws://<로봇 IP>:9090 npm start
```

| 환경변수 | 내용 |
|---|---|
| `MONGODB_URI` | 필수. MongoDB 연결 주소 |
| `ROSBRIDGE_URL` | 로봇 rosbridge 주소 |
| `PORT` | 기본 3000 |
| `GROQ_API_KEY`, `GROQ_MODEL` | 음성 키워드 추출 (없으면 정규식으로 대체) |
| `PI_API_KEY` | 로봇 이탈 경고 인증 (로봇과 같은 값) |

### 웹 앱

```bash
cd firmware/frontend
npm install
npm run dev
```

`.env`에 `VITE_API_BASE_URL=http://localhost:3000`을 설정합니다. 로봇 WebSocket 주소는 여기서 자동으로 `/ros`로 만들어지고, 직접 지정하려면 `VITE_ROS_WS_URL`을 씁니다.

### 로봇 (Raspberry Pi, Ubuntu + ROS2 Humble)

ESP32에는 `robot/esp32/`의 파일 4개를 올립니다. 아래 명령은 각각 별도 터미널에서 실행하고, 터미널마다 `source /opt/ros/humble/setup.bash`를 먼저 실행하세요.

```bash
# LiDAR
source ~/ydlidar_ws/install/setup.bash
ros2 launch ydlidar_ros2_driver ydlidar_launch.py

# 주행 제어 + 오도메트리 + 이탈 감지 (PI_API_KEY 환경변수 필요)
cd robot/ros2_ws/src/robot_control
python3 cmd_vel_to_motor.py

# Nav2
ros2 launch robot/ros2_ws/src/robot_navigation/launch/navigation.launch.py map:=<지도.yaml 전체 경로>

# 앱 연결
ros2 launch rosbridge_server rosbridge_websocket_launch.xml
python3 app_nav_bridge.py      # goto_pose.py와 같은 폴더에서 실행
```

**지도 작성 시**에는 `cmd_vel_to_motor.py` 대신 아래를 실행합니다. 둘 다 모터 UART를 쓰므로 동시에 실행하지 마세요.

```bash
ros2 run slam_toolbox async_slam_toolbox_node --ros-args --params-file robot/ros2_ws/src/robot_slam/config/mapper_params_online_async.yaml
python3 robot/ros2_ws/src/robot_control/teleop.py
```

### 실행 전 확인

- `app_nav_bridge.py`는 **같은 폴더의** `goto_pose.py`를 실행합니다. 지금은 두 파일이 다른 폴더에 있어서, 실행할 때 한 폴더에 모아야 합니다.
- `goto_pose.py`가 읽는 `book_locations.json`(책 ID별 좌표, 복귀 위치 `0000` 포함)과 지도 파일은 저장소에 없습니다.
- `navigation.launch.py`와 `bringup_launch.py`에 `/home/soyeon/M_J_T/...` 경로가 고정되어 있습니다.
- 웹 앱의 소스 폴더 이름이 `src`가 아니라 앞에 공백이 붙은 `" src"`입니다. Vite 설정은 `./src`를 가리키므로 폴더 이름을 고쳐야 빌드됩니다.
- 이탈 감지 노드는 `/app/follower_check_enable` 신호를 기다리는데, `goto_pose.py`는 `/app/sensor_power`를 발행합니다. 이 저장소 코드만으로는 이탈 감지가 켜지지 않으니 토픽 이름을 맞춰야 합니다.

## 6. 문서

- [최종 발표자료](docs/라비_캡스톤디자인_최종발표.pdf)
- [결과보고서](docs/캡스톤%20디자인%20결과보고서_먼작똑.hwp)
- [회로도 PDF](hardware/schematic/Lib_Guide_Robot.pdf)
