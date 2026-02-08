import cv2
import json
import os
import numpy as np

class ZoneManager:
    def __init__(self, path="zones/zones.json"):
        self.path = path
        self.zones = []  # [{"name": str, "points": [[x,y],...]}]
        self._load()

    def _load(self):
        if os.path.exists(self.path):
            with open(self.path, "r") as f:
                self.zones = json.load(f)

    def _save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w") as f:
            json.dump(self.zones, f, indent=2)

    def draw_new_zone(self, frame):
        points = []

        def click(event, x, y, flags, param):
            if event == cv2.EVENT_LBUTTONDOWN:
                points.append([x, y])

        cv2.namedWindow("Draw Zone")
        cv2.setMouseCallback("Draw Zone", click)

        while True:
            temp = frame.copy()
            for p in points:
                cv2.circle(temp, tuple(p), 4, (0, 255, 0), -1)
            if len(points) > 1:
                cv2.polylines(temp, [np.array(points, np.int32)], False, (0, 255, 0), 1)
            cv2.imshow("Draw Zone", temp)
            k = cv2.waitKey(1) & 0xFF
            if k == ord("s") and len(points) >= 3:
                break
            if k == 27:  # ESC cancel
                cv2.destroyWindow("Draw Zone")
                return

        cv2.destroyWindow("Draw Zone")
        name = input("Enter zone name (e.g., RESTRICTED_A): ").strip() or "ZONE"
        self.zones.append({"name": name, "points": points})
        self._save()
        print(f"[ZoneManager] Saved zone: {name}")

    def point_in_zone(self, cx, cy, zone):
        poly = np.array(zone["points"], dtype="int32")
        return cv2.pointPolygonTest(poly, (cx, cy), False) >= 0

    def zones_for_box(self, box):
        x1, y1, x2, y2 = map(int, box)
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        inside = []
        for z in self.zones:
            if self.point_in_zone(cx, cy, z):
                inside.append(z["name"])
        return inside

    def draw_zones(self, frame):
        for z in self.zones:
            pts = np.array(z["points"], np.int32)
            cv2.polylines(frame, [pts], True, (255, 0, 0), 2)
            # label at first point
            x, y = pts[0]
            cv2.putText(frame, z["name"], (x, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
