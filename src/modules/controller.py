import logging
import time

class Controller:
    def __init__(self, thresholds, sensors, actuators):
        self.thresholds = thresholds
        self.sensors = sensors
        self.actuators = actuators
        # 현재 성장 단계 이름 저장용 (기본값)
        self.current_stage_name = "초기화_대기중" 

    def update_thresholds(self, stage_name, new_thresholds):
        """AI 판단 결과에 따라 설정 업데이트"""
        self.current_stage_name = stage_name
        # 딕셔너리 업데이트 (기존 값 유지하며 새 값 덮어쓰기)
        for key, value in new_thresholds.items():
            self.thresholds[key] = value
        
        target = self.thresholds.get('tds_target_min', 0)
        logging.info(f"🔄 [설정 변경] 단계: {stage_name} -> 목표 TDS: {target} ppm")

    def run_control_logic(self):
        # 1. 센서 데이터 읽기
        data = self.sensors.read_all()
        current_tds = data.get('tds')
        
        # 데이터가 없으면(센서 에러 등) 로그 남기고 리턴
        if current_tds is None:
            logging.warning("⚠️ TDS 센서 데이터 없음 (Arduino 연결 확인)")
            return data

        # 2. 목표값 가져오기
        target_tds = self.thresholds.get('tds_target_min', 800.0)
        dosing_time = self.thresholds.get('pump_dosing_time', 2.0)
        
        # 3. 상태 요약 메시지 생성
        status_msg = f"📊 [상태] 단계:{self.current_stage_name} | TDS:{current_tds}/{target_tds}ppm"

        # 4. 제어 로직 (펄스 도싱)
        if current_tds < target_tds:
            logging.warning(f"{status_msg} | 📉 부족 -> 펌프 {dosing_time}초 투입")
            
            self.actuators.control('nutrient_pump', True)
            time.sleep(dosing_time)
            self.actuators.control('nutrient_pump', False)
            
            logging.info("   L 펌프 정지. 확산 대기.")
        else:
            logging.info(f"{status_msg} | 👌 정상 (대기)")
            
        return data
