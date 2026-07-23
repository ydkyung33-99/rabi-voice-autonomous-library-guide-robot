# M_J_T
안양대학교 2026 캡스톤 디자인 51반 먼작똑 

1. 주제설명

2. 파일 구조(변경시 이야기 해주기)
smart-robot/
│
├── README.md
├── LICENSE
├── .gitignore
│
├── backend/                # 백엔드
│   ├── api/
│   ├── auth/
│   ├── database/
│   ├── websocket/
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/               # 웹/앱
│   ├── src/
│   ├── public/
│   ├── assets/
│   ├── package.json
│   └── vite.config.js
│
├── robot/                  # ROS2
│   ├── ros2_ws/
│   │   └── src/
│   │       ├── robot_control/
│   │       ├── robot_navigation/
│   │       ├── robot_description/
│   │       ├── robot_slam/
│   │       └── robot_bringup/
│   │
│   ├── launch/
│   ├── config/
│   ├── maps/
│   └── rviz/
│
├── firmware/               # ESP32
│   └── esp32/
│       ├── boot.py
│       ├── main.py
│       ├── motor_control.py
│       └── uart_receive.py
│
├── ai/                     # AI 모델
│   ├── model/
│   ├── training/
│   ├── inference/
│   └── notebooks/
│
├── data/                   # 데이터
│   ├── raw/
│   ├── processed/
│   ├── maps/
│   └── logs/
│
├── hardware/               # 하드웨어
│   ├── altium/
│   ├── pcb/
│   ├── schematic/
│   ├── bom/
│   └── datasheet/
│
├── docs/                   # 문서
│   ├── architecture/
│   ├── api/
│   ├── meeting/
│   ├── manual/
│   └── images/
│
├── scripts/                # 빌드/배포 스크립트
│
├── docker/                 # Docker 설정
│
└── .github/                # GitHub Actions
