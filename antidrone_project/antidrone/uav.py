"""Target UAV model: autopilot, link failsafe and the mission objective (photograph the target)."""
import numpy as np
from .config import ROUTE, HOME, TARGET, SPEED, PHOTOS_NEEDED, PHOTO_INTERVAL, PHOTO_RADIUS


class UAV:
    def __init__(self, start):
        self.pos = np.array(start, dtype=float)
        self.mode = "MISSION"        # MISSION | SURVEY | LOITER | RTH | DONE | LANDED
        self.wp, self.lost_since, self.resume = 1, 0.0, "MISSION"
        self.photos, self.next_photo = [], 0.0   # each photo: (time, on_target, true_distance, true_position)

    def failsafe(self, t, link_ok):
        """Contingency logic when the command link drops. Returns event tuples."""
        ev = []
        if not link_ok and self.mode in ("MISSION", "SURVEY"):
            self.resume, self.mode, self.lost_since = self.mode, "LOITER", t
            ev.append(("Failsafe: LOITER (mission paused)", "warn"))
        if self.mode == "LOITER" and not link_ok and t - self.lost_since > 10:
            self.mode = "RTH"
            ev.append(("Failsafe: RETURN-TO-HOME (mission aborted)", "warn"))
        if self.mode == "LOITER" and link_ok:
            self.mode = self.resume
            ev.append(("Link back: mission resumed", ""))
        return ev

    def fly(self, est, wind, dt, t):
        """Steer using the *estimated* position (which an attack can corrupt)."""
        ev, vel = [], np.zeros(2)
        if self.mode in ("MISSION", "RTH"):
            goal = HOME if self.mode == "RTH" else ROUTE[self.wp]
            d = goal - est
            dist = float(np.linalg.norm(d))
            if dist < 12:
                if self.mode == "RTH":
                    self.mode = "LANDED"; ev.append(("Return-to-home complete", ""))
                else:
                    self.wp += 1
                    if self.wp >= len(ROUTE):
                        self.mode, self.next_photo = "SURVEY", t + 1.0
                        ev.append(("UAV believes it reached the target: starting photo survey", "warn"))
            else:
                vel = d / dist * SPEED
        elif self.mode == "SURVEY":          # hold over the (believed) target and take photos
            d = TARGET - est
            dist = float(np.linalg.norm(d))
            if dist > 2: vel = d / dist * min(SPEED, dist * 1.5)
            if dist < 15 and t >= self.next_photo:
                true_d = float(np.linalg.norm(self.pos - TARGET)); ok = true_d <= PHOTO_RADIUS
                self.photos.append((t, ok, true_d, self.pos.copy())); self.next_photo = t + PHOTO_INTERVAL
                n = len(self.photos)
                ev.append((f"Photo {n}/{PHOTOS_NEEDED} taken: " + ("ON TARGET" if ok else f"OFF TARGET ({true_d:.0f} m away)"), "" if ok else "bad"))
                if n >= PHOTOS_NEEDED:
                    self.mode = "DONE"; ev.append(("UAV believes the photo mission is complete", "warn"))
        self.pos = self.pos + (vel + wind) * dt
        return ev
