import cv2
import numpy as np

def draw_box(frame, box, text, color):
    x1, y1, x2, y2 = map(int, box)
    cv2.rectangle(frame, (x1,y1), (x2,y2), color, 2)
    cv2.putText(frame, text, (x1,y1-10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

def draw_zone(frame, points):
    if len(points) > 2:
        pts = np.array(points, np.int32)
        cv2.polylines(frame, [pts], True, (255,0,0), 2)
