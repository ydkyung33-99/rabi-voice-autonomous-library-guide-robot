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

source /opt/ros/humble/setup.bash
ros2 topic echo /odom
