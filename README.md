# AI-Based Intrusion and Restricted Area Detection System

## 1. Project Title and Overview
**AI-Based Intrusion and Restricted Area Detection System** is an end-to-end computer vision pipeline that monitors a camera feed, detects people, identifies whether they are authorized, evaluates their presence inside restricted zones, logs all events, and triggers alarms in real time.

**Problem addressed:** Many academic labs, offices, and secure facilities require continuous monitoring of restricted areas. Manual monitoring is error-prone, expensive, and non-scalable.

**Core objective:** Provide a standalone, real-time AI system that detects intrusions, distinguishes authorized vs unauthorized individuals, and records verifiable evidence for security and compliance.

**Feature summary:**
- Real-time person detection with YOLOv8
- Persistent tracking across frames
- Face authorization with DeepFace
- Polygon-based restricted zone detection
- Rule-based intrusion evaluation
- JSON and SQLite event logging
- Local alarm notification
- On-screen visualization and zone drawing

---

## 2. System Architecture
The system executes a deterministic pipeline from camera input to alert output. Each stage is modular and testable.

**End-to-end flow:**
Detection -> Tracking -> Face Recognition -> Zone Engine -> Rule Engine -> Logging -> Alerts

**Data flow (high level):**
1. Frames are captured from the camera.
2. YOLOv8 detects people and returns bounding boxes.
3. Tracker associates detections across frames to produce stable IDs.
4. DeepFace recognizes if the tracked person matches authorized identities.
5. Zone engine checks if a person is inside restricted polygons.
6. Rule engine evaluates event severity and cooldown policy.
7. Events are stored in JSON and SQLite.
8. Alerts are triggered for critical intrusions.

**Architecture diagram (ASCII):**
```
[Camera]
   |
   v
[YOLOv8 Detector] -> [Tracker] -> [Face Auth (DeepFace)]
   |                          |
   v                          v
[Zone Manager] ----------> [Rule Engine]
   |                          |
   v                          v
[Event Logger (JSON)]    [SQLite DB]
   |
   v
[Alert Engine + Local Visualization]
```

---

## 3. Features
- **Real-time human detection (YOLOv8):** Detects people per frame with high accuracy.
- **Face authorization (DeepFace):** Matches faces against known authorized identities.
- **Restricted zone detection (polygon):** Supports multiple custom polygon zones.
- **Intrusion detection logic:** Identifies unauthorized persons inside restricted areas.
- **Alarm system:** Triggers a local audio alert for critical intrusions.
- **JSON event logging:** Every event is written to a structured JSONL file.
- **SQLite database logging:** Events are persisted in a queryable database.
- **Authorized vs unauthorized status:** Clear labeling in runtime visualization.
- **Zone drawing interface:** Draw zones interactively using mouse + keyboard.
- **Cooldown & event control:** Prevents redundant event spam using time-based rules.

---

## 4. Technologies Used
| Technology | Purpose | Why It Is Used |
|---|---|---|
| Python | Core language | Rapid development and ecosystem support for CV/AI |
| OpenCV | Video I/O and visualization | Real-time frame capture, drawing, and GUI |
| Ultralytics YOLOv8 | Person detection | High-accuracy, real-time object detection |
| DeepFace | Face authorization | Robust face recognition and embedding management |
| NumPy | Numeric operations | Efficient matrix operations on images and geometry |
| SQLite | Persistent storage | Lightweight, embedded database for event logs |
| Pygame | Alarm audio | Simple, reliable local audio playback |
| JSON | Event interchange | Human-readable event records for auditability |
| Threading | (Optional) concurrency | May be used for future multi-camera / async tasks |

---

## 5. Project Structure
```
core_engine/
  main.py
  detector.py
  tracker.py
  face_auth.py
  zone_manager.py
  rule_engine.py
  event_logger.py
  database.py
  alert_engine.py
  config.py
  authorized_faces/
  zones/
  events/
  db/
```

**Module purpose:**
- `main.py`: Orchestrates the full runtime pipeline and UI loop.
- `detector.py`: YOLOv8 person detection wrapper.
- `tracker.py`: Maintains IDs across frames.
- `face_auth.py`: Face recognition and authorization logic.
- `zone_manager.py`: Polygon zone creation, persistence, and zone checks.
- `rule_engine.py`: Intrusion rules, severity, and cooldown evaluation.
- `event_logger.py`: JSONL event logging.
- `database.py`: SQLite storage interface for events.
- `alert_engine.py`: Alarm sound trigger and control.
- `config.py`: Central configuration for model path, camera ID, and tuning.
- `authorized_faces/`: Face images for known authorized identities.
- `zones/`: Stored zone definitions in JSON.
- `events/`: Generated event files (if configured).
- `db/`: SQLite database files.

---

## 6. How the System Works (Step-by-step)
1. **Camera capture:** The system reads frames continuously from the camera device.
2. **Detection:** YOLOv8 detects people in the current frame.
3. **Tracking:** Bounding boxes are associated across frames to assign stable IDs.
4. **Face recognition:** DeepFace checks each tracked person periodically.
5. **Zone check:** Each tracked person is evaluated against polygon zones.
6. **Rule evaluation:** The rule engine generates event types and severity.
7. **Event logging:** Events are written to JSONL and SQLite.
8. **Alarm trigger:** Alarms activate for critical intrusions.
9. **Visualization:** The frame displays boxes, labels, and zones in real time.

---

## 7. Installation Guide
**Prerequisites:**
- Python 3.9+ recommended

**Setup:**
1. Create and activate a virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Ensure model file is available:
   - `yolov8n.pt` should be present in `core_engine/` or referenced in `config.py`.
4. Ensure the following folders exist (they will also be created at runtime):
   - `authorized_faces/`
   - `zones/`
   - `events/`
   - `db/`

---

## 8. How to Run
From the project root:
1. Create the virtual environment (first time only):
   ```bash
   python -m venv venv
   ```
2. Activate it:
   ```bash
   venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the project:
   ```bash
   python main.py
   ```

**Runtime interaction:**
- Press `z` to enter zone drawing mode.
- Click to place polygon points, press `s` to save, `Esc` to cancel.
- Authorized users are recognized automatically from `authorized_faces/`.
- Alarm triggers when an unknown person enters a restricted zone.
- Events are stored in JSONL and SQLite.

---

## 9. Event Logging Format
**JSONL format:** Each event is a JSON object per line.

**Example event:**
```json
{
  "timestamp": "2026-02-08T16:31:12",
  "camera_id": "CAM_01",
  "track_id": 7,
  "identity": "unknown",
  "zone": "RESTRICTED_A",
  "severity": "CRITICAL"
}
```

**SQLite storage:**
- Events are inserted into a table for fast querying and audit trails.
- Typical fields: timestamp, camera_id, track_id, identity, zone, severity.

---

## 10. Intrusion Detection Logic
| Condition | Result |
|---|---|
| Authorized in zone | SAFE |
| Unknown in restricted | CRITICAL |
| Unknown in warning | WARNING |

---

## 11. How to Add Authorized Users
1. Add clear face images into `authorized_faces/`.
2. Use consistent naming for identity labels (e.g., `Alice_01.jpg`).
3. Restart the system so DeepFace loads the updated gallery.

---

## 12. Performance
- **CPU usage:** Designed for CPU-only execution; usage depends on hardware.
- **Frame skipping:** Configurable via `config.FRAME_SKIP` to balance speed.
- **Expected FPS:** Typically 5–20 FPS on a modern CPU (varies by resolution).
- **Limitations:** Face recognition and detection are the main bottlenecks.

---

## 13. Limitations
- Single-camera runtime (standalone).
- CPU-only by default.
- Accuracy depends on lighting and camera angle.
- Face recognition can be unreliable under occlusion or low resolution.
- Zone precision depends on careful calibration.

---

## 14. Future Improvements
- Multi-camera support.
- Web dashboard and remote monitoring.
- Email/SMS alerts.
- GPU acceleration for higher FPS.
- Analytics dashboard and historical summaries.
- Real-time mobile notifications.

---

## 15. Real-World Applications
- Restricted lab monitoring.
- Secure office and data center access control.
- Surveillance automation in academic campuses.
- Smart campus intrusion detection.
- Industrial safety and perimeter monitoring.

---

## 16. Conclusion
This project delivers a robust, standalone AI intrusion detection system that integrates modern detection, tracking, face recognition, zone reasoning, and event logging in a single pipeline. It is suitable for academic evaluation and practical deployment, and provides a strong foundation for future expansion into multi-camera and remote monitoring systems.
