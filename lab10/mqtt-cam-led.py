# CS326 Lab 10
# Web-of-Things cell phone detector and LED controller using MQTT

import os
import time
import paho.mqtt.client as mqtt
from gpiozero import LED
from picamera2 import Picamera2
from ultralytics import YOLO

# Constants
PORT = 8883
QOS = 0
CERTS = '/etc/ssl/certs/ca-certificates.crt'
MODEL = 'yolo26n_ncnn_model'
TARGET = 'cell phone'     # name of the object to look for
CONFIDENCE = 0.5          # minimum confidence for a detection

# Set hostname for MQTT broker
BROKER = ''

# Note: these constants must be set for broker authentication
USERNAME = ''   # broker authentication username
PASSWORD = ''   # broker authentication password

# Set this to your own username so your topics are unique
USER = 'jcalvin'
PHONE_TOPIC = f'{USER}/phone'
LED_TOPIC = f'{USER}/LED'

# define LED on BCM 18
led = LED(18)

def on_publish(client, userdata, mid, reason_code, properties):
    ''' Callback when an MQTT message is published
    '''
    print("MQTT data published")

def on_connect(client, userdata, flags, reason_code, properties):
    ''' Callback when connecting to the MQTT broker
    '''
    if reason_code == 0:
        print(f'Connected to {BROKER}')
        # (Re)subscribe to the LED topic every time we connect
        client.subscribe(LED_TOPIC, qos=QOS)
    else:
        print(f'Connection to {BROKER} failed. Return code={reason_code}')
        os._exit(1)

def on_message(client, userdata, msg):
    ''' Callback when client receives a subscribed message from the broker
        If LED message received, set LED on or off
    '''
    if msg.topic == LED_TOPIC:
        print(f'Received message: LED = {msg.payload}')
        if msg.payload == b'1':
            led.on()
        elif msg.payload == b'0':
            led.off()

# Make the NCNN model if it does not exist, then load it
if not os.path.exists(MODEL):
    print("Exporting YOLO26 model to NCNN format (this only happens once)...")
    YOLO('yolo26n.pt').export(format='ncnn')
model = YOLO(MODEL, task='detect')
target_id = [id for id, name in model.names.items() if name == TARGET][0]

# Initialize camera
print("Initializing camera...")
picam2 = Picamera2()
config = picam2.create_preview_configuration(main={"size": (640, 480), "format": "RGB888"})
picam2.configure(config)
picam2.start()
time.sleep(1)

# Setup MQTT client and callbacks
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set(USERNAME, password=PASSWORD) # remove for anonymous access
client.tls_set(CERTS)
client.on_connect = on_connect
client.on_message = on_message
client.on_publish = on_publish

# Connect to MQTT broker; the LED topic is subscribed in on_connect()
client.connect(BROKER, PORT, 60)
client.loop_start()

# Remember the last message we published so we only publish when it changes
phone_state = ''

try:
    while True:
        # grab a new frame from the camera
        frame = picam2.capture_array()

        # Detect any cell phones in the frame
        result = model(frame, classes=[target_id], conf=CONFIDENCE, verbose=False)[0]
        count = len(result.boxes)

        # Build a status message describing what was seen
        if count == 0:
            message = f'No {TARGET} detected'
        else:
            best = max(float(box.conf) for box in result.boxes)
            print(f'{count} {TARGET}(s) detected, best confidence={best:.2f}')
            message = f'{count} {TARGET}(s) detected'

        # If the state has changed, publish an update
        if message != phone_state:
            print(message)
            client.publish(PHONE_TOPIC, message, qos=QOS)
            phone_state = message

except KeyboardInterrupt:
    client.loop_stop()
    client.disconnect()
    picam2.stop()
    print('Done')
