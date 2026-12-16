# CS326 Lab 10
# Detect a cell phone with the Raspberry Pi camera using the YOLO26 model

import os
import time
from picamera2 import Picamera2
from ultralytics import YOLO

MODEL = "yolo26n_ncnn_model"   # YOLO26 "nano" model in NCNN format
TARGET = "cell phone"          # name of the object to look for (any of the 80 COCO classes)
CONFIDENCE = 0.5               # ignore detections the model is less than 50% sure about

# Make the NCNN model if it does not exist yet
if not os.path.exists(MODEL):
    print("Exporting YOLO26 model to NCNN format (this only happens once)...")
    YOLO("yolo26n.pt").export(format="ncnn")

# Load the NCNN model
model = YOLO(MODEL, task="detect")

# Look up the class number for our target object (e.g. 'cell phone' is class 67)
target_id = [id for id, name in model.names.items() if name == TARGET][0]
print(f"Looking for '{TARGET}' (class {target_id})")

# Start the camera. We ask for small 640x480 frames (the model shrinks images
# to 640 pixels anyway) in "RGB888" format, which is the BGR pixel order
# that OpenCV and YOLO expect.
print("Initializing camera...")
picam2 = Picamera2()
config = picam2.create_preview_configuration(main={"size": (640, 480), "format": "RGB888"})
picam2.configure(config)
picam2.start()
time.sleep(1)    # give the camera a moment to adjust its exposure

try:
    while True:
        # Grab a frame from the camera
        frame = picam2.capture_array()

        # Run the model on the frame, keeping only our target class
        start = time.time()
        result = model(frame, classes=[target_id], conf=CONFIDENCE, verbose=False)[0]
        elapsed = time.time() - start

        # Report each object found (or that nothing was found)
        if len(result.boxes) > 0:
            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                print(f"{TARGET} detected! confidence={float(box.conf):.2f} "
                      f"box=({x1:.0f},{y1:.0f})-({x2:.0f},{y2:.0f}) [{elapsed:.2f} s]")
            # Save the latest frame with boxes drawn around the detections
            result.save("detection.jpg")
        else:
            print(f"No {TARGET} [{elapsed:.2f} s]")

except KeyboardInterrupt:
    picam2.stop()
    print("Done")
