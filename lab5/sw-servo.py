# CS326 Lab 5
# Software PWM control of micro-servo motor position

import lgpio
import time

# Constants
SERVO = 18      # Connect servomotor to BCM 18
FREQ = 50       # Servo pulse frequency (Hz)
DELAY = 2

# Open the GPIO chip and claim the servo pin as an output
handle = lgpio.gpiochip_open(0)
lgpio.gpio_claim_output(handle, SERVO)

try:
    while True:
        print('setting angle = -72 degrees')
        lgpio.tx_servo(handle, SERVO, 1100, FREQ)   # 1.1ms = 5.5% duty cycle
        time.sleep(DELAY)

        print('setting angle = 0 degrees')
        lgpio.tx_servo(handle, SERVO, 1500, FREQ)   # 1.5ms = 7.5% duty cycle
        time.sleep(DELAY)

        print('setting angle = 72 degrees')
        lgpio.tx_servo(handle, SERVO, 1900, FREQ)   # 1.9ms = 9.5% duty cycle
        time.sleep(DELAY)

except KeyboardInterrupt:
    # return to 0 degrees position before exiting
    print('Reset angle...')
    lgpio.tx_servo(handle, SERVO, 1500, FREQ)
    time.sleep(0.5)
    lgpio.tx_servo(handle, SERVO, 0)        # stop sending pulses
    lgpio.gpio_write(handle, SERVO, 0)      # leave the pin low
    lgpio.gpiochip_close(handle)
