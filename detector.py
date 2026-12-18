from ultralytics import YOLO
from threading import Lock

model = YOLO("models/yolov8n.pt")
lock = Lock()


def detect_objects(image, confidence=0.25, iou=0.45):

    with lock:
        result = model.predict(
            source=image,
            conf=confidence,
            iou=iou,
            verbose=False
        )[0]

    annotated_image = result.plot()

    detections = []

    for box in result.boxes:

        class_id = int(box.cls.item())
        score = float(box.conf.item())

        detections.append({
            "Object": model.names[class_id],
            "Confidence": round(score * 100, 2)
        })

    return annotated_image, detections