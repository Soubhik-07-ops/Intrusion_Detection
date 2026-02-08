import cv2
import config

from detector import Detector
from tracker import Tracker
from face_auth import FaceAuth
from zone_manager import ZoneManager
from rule_engine import RuleEngine
from event_logger import EventLogger
from database import EventDB
from alert_engine import AlertEngine
from camera_manager import Camera
from utils import draw_box


def main():

    # ---------------- Camera ----------------
    cam = Camera(0)  # Change to RTSP / video if needed

    # ---------------- Core Engines ----------------
    detector = Detector(config.MODEL_PATH)
    tracker = Tracker()
    face = FaceAuth()
    zones = ZoneManager()
    rules = RuleEngine(cooldown_sec=config.EVENT_COOLDOWN)

    # ---------------- Logging / DB / Alerts ----------------
    logger = EventLogger("events.jsonl")
    db = EventDB()
    alert = AlertEngine("alert.mp3")

    print("System started...")

    frame_id = 0
    identities = {}

    try:
        while True:
            ret, frame = cam.read()
            if not ret:
                print("Camera disconnected / End of stream")
                break

            frame_id += 1

            # Skip frames for performance
            if frame_id % config.FRAME_SKIP != 0:
                continue

            boxes = detector.detect(frame)
            tracked = tracker.update(boxes)

            # ---------------- Alarm Logic Reset ----------------
            intruder_present = False

            for tid, box in tracked.items():

                # Run face recognition periodically
                if frame_id % 5 == 0:
                    identities[tid] = face.recognize(frame, box)

                identity = identities.get(tid, "unknown")

                # Check zones
                inside_zones = zones.zones_for_box(box)

                # ---------------- Intruder Detection ----------------
                if inside_zones and identity == "unknown":
                    intruder_present = True

                # ---------------- Rule Engine ----------------
                events = rules.evaluate(
                    config.CAMERA_ID,
                    tid,
                    identity,
                    inside_zones
                )

                for ev in events:
                    logger.log(ev)
                    db.insert(ev)
                    print("EVENT:", ev)

                # ---------------- Visualization ----------------
                if inside_zones:
                    if identity == "unknown":
                        label = f"ID {tid} INTRUDER [{','.join(inside_zones)}]"
                        color = (0, 0, 255)
                    else:
                        label = f"{identity} AUTHORIZED [{','.join(inside_zones)}]"
                        color = (0, 255, 0)
                else:
                    label = f"ID {tid}"
                    color = (255, 255, 0)

                draw_box(frame, box, label, color)

            # ---------------- Alert Control ----------------
            if intruder_present:
                alert.trigger()
            else:
                alert.stop()

            # Draw zones
            zones.draw_zones(frame)

            cv2.imshow("AI Surveillance Core - Phase 4", frame)

            key = cv2.waitKey(1) & 0xFF
            if key in (27, ord('q')):
                break
            if key == ord('z'):
                zones.draw_new_zone(frame)

    except KeyboardInterrupt:
        print("Stopping system...")

    finally:
        cam.release()
        cv2.destroyAllWindows()
        alert.stop()
        print("System shutdown complete.")


if __name__ == "__main__":
    main()
