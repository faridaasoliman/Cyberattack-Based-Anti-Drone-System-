"""Monitoring module: telemetry consistency e(k) and anomaly detection."""
import numpy as np


class Monitor:
    THRESH, HOLD, MAX_AGE = 25.0, 1.0, 3.0

    def __init__(self):
        self.e, self.hi, self.det_time, self.scheduled = 0.0, 0.0, None, None

    def schedule(self, t):
        """Used for command-level events (rejected/accepted unauthorized command)."""
        self.scheduled = t

    def update(self, t, reported, reference, age, dt):
        """e(k)=||p_reported-p_reference||. Returns True on first detection."""
        self.e = float(np.linalg.norm(reported - reference))
        self.hi = self.hi + dt if self.e > self.THRESH else 0.0
        trig = (self.hi >= self.HOLD or age > self.MAX_AGE
                or (self.scheduled is not None and t >= self.scheduled))
        if self.det_time is None and trig:
            self.det_time = t
            return True
        return False
