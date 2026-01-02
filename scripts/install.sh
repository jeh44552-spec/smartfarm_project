#!/bin/bash

# 에러 발생 시 중단
set -e

echo "===== 스마트팜 설치 및 가상환경 설정 ====="

# 1. 시스템 패키지 설치
echo "[1/3] 시스템 패키지 업데이트 및 설치..."
sudo apt-get update
# python3-full이 있어야 가상환경(venv)을 만들 수 있음
sudo apt-get install -y python3-full python3-pip python3-dev

# 2. 가상환경(Virtual Environment) 생성
echo "[2/3] 가상환경(venv) 생성 중..."
# ~/smartfarm/venv 폴더에 가상환경을 만듭니다.
python3 -m venv ~/smartfarm/venv

# 3. 라이브러리 설치
echo "[3/3] 가상환경에 파이썬 라이브러리 설치 중..."
# 시스템 pip가 아니라, 방금 만든 가상환경 내부의 pip를 사용합니다.
~/smartfarm/venv/bin/pip install --upgrade pip
~/smartfarm/venv/bin/pip install pyserial adafruit-circuitpython-dht board RPi.GPIO pandas

# 실행 권한 부여
chmod +x ~/smartfarm/scripts/*.sh

echo "✅ 설치 완료! 가상환경이 '~/smartfarm/venv'에 생성되었습니다."
