from deepface import DeepFace
import os
import cv2
import numpy as np

class FaceAuth:
    def __init__(self, folder="authorized_faces"):
        self.db = folder
        os.makedirs(self.db, exist_ok=True)

    def recognize(self, frame, box):
        x1, y1, x2, y2 = map(int, box)
        face_crop = frame[y1:y2, x1:x2]

        if face_crop.size == 0:
            return "unknown"

        try:
            result = DeepFace.find(
                img_path=face_crop,
                db_path=self.db,
                model_name="Facenet512",
                enforce_detection=False,
                silent=True
            )

            if len(result[0]) > 0:
                identity_path = result[0].iloc[0]["identity"]
                return os.path.splitext(os.path.basename(identity_path))[0]

        except:
            pass

        return "unknown"
