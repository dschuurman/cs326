# CS326 Lab 10
# Test the YOLO26 install: export the model to NCNN format (first time only),
# then run object detection on a sample image and print what was found.

import os
from ultralytics import YOLO

MODEL = "yolo26n_ncnn_model"

# Convert the PyTorch model to NCNN format if we have not done so already.
# This downloads yolo26n.pt (about 5 MB) and creates the yolo26n_ncnn_model/ folder.
if not os.path.exists(MODEL):
    print("Exporting YOLO26 model to NCNN format (this only happens once)...")
    YOLO("yolo26n.pt").export(format="ncnn")

# Load the NCNN model
model = YOLO(MODEL, task="detect")

# List every object the model can recognize
print("The YOLO26 model can recognize the following objects:")
for number, name in model.names.items():
    print(number, name)

# Run inference on a sample image (downloaded from the web)
print("Testing inference on the image https://ultralytics.com/images/bus.jpg")
results = model("https://ultralytics.com/images/bus.jpg")
result = results[0]

# Print each object found, its confidence, and its bounding box
for box in result.boxes:
    name = model.names[int(box.cls)]
    x1, y1, x2, y2 = box.xyxy[0].tolist()
    print(f"{name:12s} confidence={float(box.conf):.2f} box=({x1:.0f},{y1:.0f})-({x2:.0f},{y2:.0f})")

# Save a copy of the image with the detections drawn on it
result.save("bus-detections.jpg")
print("Saved annotated image to bus-detections.jpg")
