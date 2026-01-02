import time
import json
import serial
import logging
import sys
import os
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))
from sensors import SensorManager
from actuators import ActuatorManager
from data_manager import DatabaseManager
from controller import Controller
from ai_model import AIModelManager

def load_json(path):
    with open(os.path.join(os.path.dirname(__file__), path), 'r') as f:
        return json.load(f)

def setup_logging():
    log_dir = os.path.join(os.path.dirname(__file__), '../logs')
    os.makedirs(log_dir, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(message)s', # 시간과 메시지만 깔끔하게 출력
        datefmt='%H:%M:%S',
        handlers=[logging.StreamHandler()] # 화면 출력만 (파일 저장 원하면 FileHandler 추가)
    )

def main():
    setup_logging()
    logging.info("=== 🌿 스마트팜 모니터링 시스템 시작 ===")

    try:
        sys_config = load_json('../config/system_config.json')
        hw_config = load_json('../config/hardware_pins.json')
        growth_stages = load_json('../config/growth_stages.json')
        
        # 아두이노 연결 시도
        arduino_ser = None
        try:
            arduino_ser = serial.Serial('/dev/ttyACM0', 9600, timeout=1)
            time.sleep(2)
            logging.info("✅ 아두이노 연결됨 (ACM0)")
        except:
            try: 
                arduino_ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
                time.sleep(2)
                logging.info("✅ 아두이노 연결됨 (USB0)")
            except: 
                logging.error("❌ 아두이노 연결 실패")

        # 모듈 초기화
        sensors = SensorManager(hw_config, arduino_ser)
        actuators = ActuatorManager(hw_config['actuators'], arduino_ser)
        ai_manager = AIModelManager(sys_config['ai_model'])
        db_manager = DatabaseManager(os.path.join(os.path.dirname(__file__), sys_config['database']['path']))
        
        # 초기 컨트롤러 설정
        controller = Controller(sys_config['thresholds'], sensors, actuators)
        
        # 시작하자마자 기본 설정값 적용 (config에 있는 active_growth_stage 기준)
        initial_stage = sys_config['general']['active_growth_stage']
        if initial_stage in growth_stages:
            stage_info = growth_stages[initial_stage]
            controller.update_thresholds(stage_info['stage_name'], stage_info['thresholds'])

        last_sensor_time = 0
        last_ai_time = 0

        while True:
            current_time = time.time()
            
            # --- [AI 체크 주기] ---
            if current_time - last_ai_time > sys_config['intervals']['ai_check']:
                last_ai_time = current_time
                logging.info("\n📸 [AI] 식물 상태 분석 중...")
                
                image_path = sensors.take_picture()
                if image_path:
                    result = ai_manager.predict(image_path)
                    
                    if result:
                        class_key = result['class'] # 예: "growing"
                        conf = result['confidence'] * 100
                        
                        if class_key in growth_stages:
                            stage_data = growth_stages[class_key]
                            stage_name = stage_data['stage_name']
                            
                            logging.info(f"👉 결과: '{stage_name}' ({conf:.1f}%)")
                            
                            # 컨트롤러에 정보 업데이트 (단계 이름 + 임계값)
                            controller.update_thresholds(stage_name, stage_data['thresholds'])
                        else:
                            logging.warning(f"알 수 없는 클래스: {class_key}")

            # --- [센서 및 제어 주기] ---
            if current_time - last_sensor_time > sys_config['intervals']['sensor_read']:
                last_sensor_time = current_time
                
                # 제어 로직 실행 (로그 출력 포함)
                sensor_data = controller.run_control_logic()
                
                # DB 저장
                if sensor_data:
                    sensor_data['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    db_manager.insert_sensor_data(sensor_data)

            time.sleep(1)

    except KeyboardInterrupt:
        logging.info("시스템 종료")
    finally:
        if 'actuators' in locals(): actuators.cleanup()

if __name__ == "__main__":
    main()
