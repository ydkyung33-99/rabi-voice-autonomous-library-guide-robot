import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/soyeon/M_J_T/robot/ros2_ws/install/robot_navigation'
