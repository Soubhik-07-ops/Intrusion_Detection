import os
import json

class EventLogger:
    def __init__(self, filename="events.jsonl"):
        # Always save inside core_engine/events/
        base_dir = os.path.dirname(os.path.abspath(__file__))
        events_dir = os.path.join(base_dir, "events")
        os.makedirs(events_dir, exist_ok=True)

        self.path = os.path.join(events_dir, filename)
        print("Event log path:", self.path)

    def log(self, event):
        try:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(event, ensure_ascii=False) + "\n")
                f.flush()                 # Force write to disk
                os.fsync(f.fileno())      # Force OS sync (Windows fix)
        except Exception as e:
            print("LOGGER ERROR:", e)

