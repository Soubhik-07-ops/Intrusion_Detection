import time
import uuid
from datetime import datetime


class RuleEngine:
    def __init__(self, cooldown_sec=2.0):
        self.cooldown = cooldown_sec
        self.last = {}  # (track_id, zone) -> time

    def _cooldown_ok(self, track_id, zone):
        now = time.time()
        key = (track_id, zone)

        if key in self.last and (now - self.last[key] < self.cooldown):
            return False

        self.last[key] = now
        return True

    def evaluate(self, camera_id, track_id, identity, zones):
        events = []

        for zone in zones:
            z = zone.lower()

            # ---------------- AUTHORIZED ACCESS ----------------
            if identity != "unknown":
                if self._cooldown_ok(track_id, zone):
                    events.append(self._make_event(
                        camera_id, track_id, identity, zone,
                        "AUTHORIZED_ACCESS", "SAFE"
                    ))
                continue

            # ---------------- UNAUTHORIZED INTRUSION ----------------
            if z.startswith("no") or z.startswith("restricted"):
                if self._cooldown_ok(track_id, zone):
                    events.append(self._make_event(
                        camera_id, track_id, identity, zone,
                        "UNAUTHORIZED_INTRUSION", "CRITICAL"
                    ))

            # ---------------- WARNING ZONE ----------------
            elif z.startswith("warning"):
                if self._cooldown_ok(track_id, zone):
                    events.append(self._make_event(
                        camera_id, track_id, identity, zone,
                        "UNAUTHORIZED_PRESENCE", "WARNING"
                    ))

        return events

    def _make_event(self, camera_id, track_id, identity, zone, etype, severity):
        return {
            "event_id": str(uuid.uuid4()),
            "camera_id": camera_id,
            "track_id": str(track_id),
            "identity": identity,
            "zone": zone,
            "event_type": etype,
            "severity": severity,
            "timestamp": datetime.utcnow().isoformat()
        }
