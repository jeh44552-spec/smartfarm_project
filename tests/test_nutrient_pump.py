import RPi.GPIO as GPIO
import time
NUTRIENT_PUMP_PIN = 27
print("양액 펌프 테스트 시작 (GPIO 27)")
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(NUTRIENT_PUMP_PIN, GPIO.OUT, initial=GPIO.LOW)
try:
    print("펌프 ON (5초)")
    GPIO.output(NUTRIENT_PUMP_PIN, GPIO.HIGH)
    time.sleep(5)
    print("펌프 OFF")
    GPIO.output(NUTRIENT_PUMP_PIN, GPIO.LOW)
finally:
    GPIO.cleanup()
