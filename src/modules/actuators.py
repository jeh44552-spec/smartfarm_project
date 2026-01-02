import logging
class ActuatorManager:
    def __init__(self, serial_obj):
        self.ser = serial_obj
        
    def control(self, device, state):
        if device == "nutrient_pump":
            cmd = "PUMP:ON\n" if state else "PUMP:OFF\n"
            if self.ser and self.ser.is_open:
                self.ser.write(cmd.encode())
            else:
                logging.warning("아두이노 연결 끊김")
    
    def cleanup(self):
        self.control("nutrient_pump", False)
