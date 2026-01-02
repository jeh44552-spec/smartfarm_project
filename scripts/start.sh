#!/bin/bash

# 프로젝트 경로 설정
BASE_DIR="$HOME/smartfarm"
VENV_PYTHON="$BASE_DIR/venv/bin/python3"
MAIN_SCRIPT="$BASE_DIR/src/main_system.py"

echo "===== 스마트팜 시스템 시작 ====="

# 가상환경의 파이썬으로 메인 스크립트 실행
# nohup을 사용하여 터미널이 꺼져도 백그라운드에서 계속 돌게 함
nohup $VENV_PYTHON $MAIN_SCRIPT > /dev/null 2>&1 &

echo "✅ 시스템이 백그라운드에서 시작되었습니다."
