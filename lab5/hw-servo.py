# CS326 Lab 5
# Servo using a hardware PWM
import os
import time

# Constants
PWM_CHIP = '/sys/class/pwm/pwmchip0'    # Hardware PWM controller
PWM = PWM_CHIP + '/pwm0'                # PWM channel 0 is routed to BCM 18
PERIOD_NS = 20_000_000                  # 20ms period (50Hz) in nanoseconds
DELAY = 2

def pwm_write(path, value):
    ''' Write a value to a PWM sysfs file
    '''
    with open(path, 'w') as f:
        f.write(str(value))

def set_pulse_width(width_us):
    ''' Set the servo pulse width in microseconds
    '''
    pwm_write(f'{PWM}/duty_cycle', width_us * 1000)   # convert us to ns

# Export PWM channel 0 so it appears in sysfs (only needed once)
if not os.path.exists(PWM):
    pwm_write(f'{PWM_CHIP}/export', 0)
    time.sleep(0.5)     # allow time for the sysfs files to be created

pwm_write(f'{PWM}/period', PERIOD_NS)   # Set PWM frequency to 50Hz
set_pulse_width(1500)
pwm_write(f'{PWM}/enable', 1)           # Start the PWM

try:
    while True:
        print('setting angle = -72 degrees')
        set_pulse_width(1100)
        time.sleep(DELAY)
        print('setting angle = 0 degrees')
        set_pulse_width(1500)
        time.sleep(DELAY)
        print('setting angle = 72 degrees')
        set_pulse_width(1900)
        time.sleep(DELAY)
except KeyboardInterrupt:
    pwm_write(f'{PWM}/enable', 0)   # turn pulses off
