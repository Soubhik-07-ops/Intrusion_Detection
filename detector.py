from ultralytics import YOLO

class Detector:
    def __init__(self, model_path):
        self.model = YOLO(model_path)

    def detect(self, frame):
        results = self.model(frame, conf=0.4, iou=0.4, verbose=False)[0]
        boxes = []

        for box, cls in zip(results.boxes.xyxy, results.boxes.cls):
            if int(cls) == 0:  # person only
                boxes.append(box.tolist())

        return boxes
