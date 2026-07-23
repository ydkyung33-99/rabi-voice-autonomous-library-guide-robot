터미널 1 - ydlidar 실행
cd ~/robot_drive
source /opt/ros/humble/setup.bash
source ~/ydlidar_ws/install/setup.bash
ros2 launch ydlidar_ros2_driver ydlidar_launch.py

터미널2 - rviz2 debug marker 실행
source /opt/ros/humble/setup.bash
cd ~/robot_drive
python3 lidar_debug_marker.py

터미널3 - rviz2 로봇 외형 생성
source /opt/ros/humble/setup.bash
ros2 run robot_state_publisher robot_state_publisher --ros-args -p robot_description:="$(cat ~/robot_drive/robot.urdf)"

터미널6
source /opt/ros/humble/setup.bash
rviz2

터미널7 - rviz2 상에서 좌우 반전 수정
cd ~/robot_drive
source /opt/ros/humble/setup.bash
python3 ~/robot_drive/scan_mirror_fix.py

터미널8 - SLAM toolbox
source /opt/ros/humble/setup.bash
ros2 run slam_toolbox async_slam_toolbox_node --ros-args --params-file ~/robot_drive/config/mapper_params_online_async.yaml

터미널9 - 매핑시 키보드조작 코드
cd ~/robot_drive
source /opt/ros/humble/setup.bash
python3 teleop.py

그 외 값 테스트 코드
source /opt/ros/humble/setup.bash
ros2 topic echo /scan --once

source /opt/ros/humble/setup.bash
ros2 run tf2_ros tf2_echo base_link laser_frame

source /opt/ros/humble/setup.bash
ros2 run tf2_ros tf2_echo odom base_link

source /opt/ros/humble/setup.bash
ros2 topic hz /scan



--------------------------------지우긴 그렇고 언젠가 쓰겠지 싶은것들-------------------------------
Lidar 실행하는법

cd ~/ydlidar_ws
colcon build --symlink-install
source /opt/ros/humble/setup.bash
source ~/ydlidar_ws/install/setup.bash

ros2 pkg list | grep ydlidar

ros2 launch ydlidar_ros2_driver ydlidar_launch.py

데이터가 실제로 들어오는지 확인
ros2 topic echo /scan
# 또는 사진 속 안내대로라면 아래 명령어를 시도합니다.
ros2 topic echo /point_cloud

하드웨어 및 포트 권한 점검
sudo chmod 666 /dev/ttyUSB*

ROS2 환경 변수 불러오기
# 1. ROS2 기본 환경 로드
source /opt/ros/humble/setup.bash

# 2. YDLIDAR 워크스페이스 환경 로드
source ~/ydlidar_ws/install/setup.bash

# 3. 그 다음 데이터 확인 명령어 실행
ros2 topic echo /scan

단축용
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
echo "source ~/ydlidar_ws/install/setup.bash" >> ~/.bashrc
source ~/.bashrc

이후 ros2 topic echo /scan 입력하면 바로들어감

터미널 1 LiDAR 실행
source /opt/ros/humble/setup.bash
source ~/ydlidar_ws/install/setup.bash
ros2 launch ydlidar_ros2_driver ydlidar_launch.py

터미널2 토픽 확인
source /opt/ros/humble/setup.bash
source ~/ydlidar_ws/install/setup.bash
ros2 topic list

Rviz2실행

RViz에서:
Fixed Frame → laser_frame
Add → LaserScan 또는 PointCloud
Topic → /scan 또는 /point_cloud
LaserScan -> Reliability Policy -> Best Effort


source /opt/ros/humble/setup.bash
source ~/ydlidar_ws/install/setup.bash
ros2 launch ydlidar_ros2_driver ydlidar_launch.py

source /opt/ros/humble/setup.bash
source ~/ydlidar_ws/install/setup.bash
cd ~/robot_drive
python3 main.py

robot_drive
├── main.py          ← 메인 루프
├── motor.py         ← UART + 주행 함수
├── lidar.py         ← Front/Left/Right 계산
├── imu.py           ← MPU6050
├── navigation.py    ← 장애물 판단
└── 

esp32
   │ UART 수신                    │
      │ 속도제어 PI                  │
      │ 엔코더                       │
      │ PWM 출력                     │
      │ 모터제어    

라이다 진입할때
source /opt/ros/humble/setup.bash
source ~/ydlidar_ws/install/setup.bash
ros2 launch ydlidar_ros2_driver ydlidar_launch.py

로봇범위크기감지
source /opt/ros/humble/setup.bash
cd ~/robot_drive
python3 lidar_debug_marker.py

로봇 외형 (rviz2) 만들기
mkdir -p ~/robot_description
nano ~/robot_description/robot.urdf
nano display_robot.py

외형 실행시
source /opt/ros/humble/setup.bash
ros2 run robot_state_publisher robot_state_publisher ~/robot_description/robot.urdf

파일 진입시
cd ~/robot_drive
__pycache__       lidar.py               main.py   navigation.py
display_robot.py  lidar_debug_marker.py  motor.py  robot.urdf



ros2 topic echo /odom
