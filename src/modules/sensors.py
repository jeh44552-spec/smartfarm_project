import logging
class SensorManager:
    def __init__(self, serial_obj):
        self.ser = serial_obj

    def read_tds(self):
        if not self.ser or not self.ser.is_open: return None
        try:
            self.ser.reset_input_buffer()
            self.ser.write(b"GET_TDS\n") # 아두이노에 요청
            line = self.ser.readline()
            if line:
                return round(float(line.decode().strip()), 1)
        except Exception as e:
            logging.error(f"TDS 읽기 오류: {e}")
        return None

    def read_all(self):
        # DHT11은 이번 로직의 핵심이 아니므로 생략하거나 더미값
        tds = self.read_tds()
        logging.info(f"현재 TDS: {tds} ppm")
        return {'tds': tds, 'temperature': 0, 'humidity': 0}
