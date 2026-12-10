# 라비 로봇 실행 방법

순서: **① 맵핑 → ② 맵 저장 → ③ 자율주행 → ④ 서가 좌표 저장 → ⑤ 앱 연동**

- **SSH** = 노트북에서 라즈베리파이에 SSH로 접속한 터미널
- **노트북** = 노트북 자체 터미널
- 터미널마다 명령을 위에서부터 차례로 입력하고, 실행한 창은 닫지 않습니다.

## 0. 공통 준비

모든 터미널(SSH, 노트북 둘 다)에서 맨 먼저 입력합니다.

```bash
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=30
```

> `ROS_DOMAIN_ID`가 라즈베리파이와 노트북에서 다르면 RViz에 아무것도 안 보입니다.
> 매번 치기 귀찮으면 두 줄을 `~/.bashrc`에 한 번만 추가해 두면 됩니다.
> ```bash
> echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
> echo "export ROS_DOMAIN_ID=30" >> ~/.bashrc
> ```

아래 각 단계에는 0번 두 줄 **외에** 추가로 입력할 것만 적었습니다.

---

## ① 맵핑 (지도 만들기)

| 터미널 | 위치 | 하는 일 |
|---|---|---|
| 1 | SSH | LiDAR 실행 |
| 2 | SSH | LiDAR 좌우 반전 보정 (`/scan` → `/scan_fixed`) |
| 3 | SSH | 기둥 필터 (`/scan_fixed` → `/scan_filtered`) |
| 4 | SSH | 로봇 URDF / TF |
| 5 | SSH | LiDAR 디버그 마커 |
| 6 | SSH | SLAM Toolbox |
| 7 | SSH | 키보드 조종 (Teleop + 오도메트리) |
| 8 | 노트북 | RViz |

**터미널 1 — LiDAR (SSH)**
```bash
source ~/ydlidar_ws/install/setup.bash
ros2 launch ydlidar_ros2_driver ydlidar_launch.py \
  params_file:=/home/soyeon/ydlidar_ws/src/ydlidar_ros2_driver/params/X4-Pro.yaml
```

**터미널 2 — 좌우 반전 보정 (SSH)**
```bash
source ~/ydlidar_ws/install/setup.bash
cd ~/M_J_T/robot/ros2_ws/src/robot_control
python3 scan_mirror_fix.py
```

**터미널 3 — 기둥 필터 (SSH)**
```bash
python3 ~/M_J_T/robot/ros2_ws/src/robot_control/pillar_filter_node.py
```

**터미널 4 — 로봇 URDF / TF (SSH)**
```bash
ros2 run robot_state_publisher robot_state_publisher --ros-args \
  -p robot_description:="$(cat ~/M_J_T/robot/description/urdf/robot.urdf)"
```

**터미널 5 — LiDAR 디버그 마커 (SSH)**
```bash
source ~/ydlidar_ws/install/setup.bash
cd ~/M_J_T/robot/ros2_ws/src/robot_slam
python3 lidar_debug_marker.py
```

**터미널 6 — SLAM Toolbox (SSH)**
```bash
ros2 run slam_toolbox async_slam_toolbox_node --ros-args \
  --params-file ~/M_J_T/robot/ros2_ws/src/robot_slam/mapper_params_online_async.yaml \
  -p scan_topic:=/scan_filtered
```

**터미널 7 — 키보드 조종 (SSH)**
```bash
cd ~/M_J_T/robot/ros2_ws/src/robot_control
python3 teleop.py
```
> teleop.py가 모터 조종과 오도메트리(`/odom`, TF) 발행을 같이 합니다. 맵핑 때는 cmd_vel_to_motor를 따로 켜지 않습니다.
> 시작할 때 IMU 보정을 하므로 **로봇을 움직이지 말고** 기다리세요.

**터미널 8 — RViz (노트북)**
```bash
rviz2
```

---

## ② 맵 저장

맵핑이 끝나면 **새 SSH 터미널**에서 (맵핑 터미널들은 켜 둔 채로):

```bash
mkdir -p ~/M_J_T/robot/maps                                    # 처음 한 번만
ros2 run nav2_map_server map_saver_cli -f ~/M_J_T/robot/maps/test2   # test2 → 원하는 맵 이름
ls -al ~/M_J_T/robot/maps/                                     # test2.pgm, test2.yaml 생겼는지 확인
```

저장이 끝나면 맵핑 터미널들은 모두 `Ctrl+C`로 끕니다.

---

## ③ 자율주행

| 터미널 | 위치 | 하는 일 |
|---|---|---|
| 1 | SSH | LiDAR 실행 |
| 2 | SSH | 좌우 반전 보정 |
| 3 | SSH | 기둥 필터 |
| 4 | SSH | 로봇 URDF / TF |
| 5 | SSH | 모터 명령 변환 (+ 오도메트리, 이용자 이탈 감지) |
| 6 | SSH | Navigation2 |
| 7 | 노트북 | RViz |

**터미널 1~4**: ① 맵핑의 터미널 1~4와 똑같이 실행합니다.

**터미널 5 — 모터 명령 변환 (SSH)**
```bash
source ~/M_J_T/robot/ros2_ws/install/setup.bash
export PI_API_KEY='<API 키>'        # 실제 키는 이 파일에 적지 말 것
cd ~/M_J_T/robot/ros2_ws/src/robot_control
python3 cmd_vel_to_motor.py
```
> 이 노드 하나가 `cmd_vel_to_motor` + `odom_publisher` + `follower_safety_node` 세 개를 같이 실행합니다.
> 이것도 시작할 때 IMU 보정을 하니 **로봇을 움직이지 마세요.**

**터미널 6 — Navigation2 (SSH)**
```bash
source ~/M_J_T/robot/ros2_ws/install/setup.bash
ros2 launch robot_navigation navigation.launch.py \
  map:=/home/soyeon/M_J_T/robot/maps/test2.yaml      # test2 → 불러올 맵 이름
```

**터미널 7 — RViz (노트북)**
```bash
rviz2
```
> RViz에서 **2D Pose Estimate**로 로봇의 실제 위치와 방향을 먼저 지정한 뒤 주행을 시작합니다.

---

## ④ 서가 좌표 저장

③ 자율주행이 켜진 상태에서 진행합니다.

**1) 좌표 기록 (노트북)**
```bash
cd ~/turtlebot_test
python3 record_book_coords.py
```

**2) 라즈베리파이로 복사 (노트북)**
```bash
scp ~/turtlebot_test/book_locations.json soyeon@<라즈베리파이 IP>:~/turtlebot_test/book_locations.json
```

**3) 확인**
```bash
cat ~/turtlebot_test/book_locations.json   # 노트북에서
cat ~/turtlebot_test/book_locations.json   # 라즈베리파이(SSH)에서 — 같은 내용이면 정상
```

> `book_locations.json` 형식: `"도서ID": [x, y, yaw(도)]`. 복귀 위치는 `"0000"`.
> app_nav_bridge는 **노트북**의 `~/turtlebot_test/book_locations.json`을 읽습니다.
> 맵을 새로 만들었다면 좌표도 다시 기록해야 합니다.

---

## ⑤ 앱 연동

③ 자율주행이 켜진 상태에서 **노트북**에 터미널 3개를 추가로 엽니다.

**터미널 A — rosbridge (노트북)**
```bash
ros2 launch rosbridge_server rosbridge_websocket_launch.xml
```

**터미널 B — 앱/Nav2 브리지 (노트북)**
```bash
cd ~/turtlebot_test
python3 app_nav_bridge.py
```

**터미널 C — ngrok (노트북)**
```bash
ngrok http 9090
```
> ngrok이 출력하는 주소를 앱의 WebSocket 주소로 넣습니다. ngrok을 다시 켜면 주소가 바뀌니 앱 설정도 다시 바꿔야 합니다.

---

## 부록: 상태 확인용 명령어

```bash
ros2 topic list                          # 토픽 목록
ros2 topic hz /scan                      # LiDAR 주기 확인
ros2 topic echo /scan_filtered --once    # 필터된 스캔 한 번 출력
ros2 topic echo /odom                    # 오도메트리
ros2 run tf2_ros tf2_echo base_link laser_frame
ros2 run tf2_ros tf2_echo odom base_link
ros2 topic echo /app/nav_status          # 앱으로 가는 주행 상태
ros2 topic echo /app/emergency_stop      # 이용자 이탈 정지 신호
```

LiDAR 포트 권한 오류가 날 때:
```bash
sudo chmod 666 /dev/ttyUSB*
```

RViz에서 LiDAR가 안 보일 때:
- Fixed Frame → `map` (맵핑·주행 중) 또는 `laser_frame` (LiDAR만 켰을 때)
- LaserScan → Topic `/scan_filtered`, Reliability Policy → **Best Effort**
