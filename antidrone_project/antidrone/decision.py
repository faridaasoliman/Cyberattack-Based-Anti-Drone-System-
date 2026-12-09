"""Counter-UAV decision module: threat ID -> authorization/safety check -> effect selection."""
import numpy as np
from .config import FAC, DETECT_RADIUS


class Decision:
    def __init__(self, cfg):
        self.cfg, self.stage, self.t_threat = cfg, "MONITOR", 0.0

    @property
    def blocked(self):
        return self.stage == "BLOCKED"

    def update(self, t, pos):
        """Returns an action string or None."""
        if self.cfg.scenario == "none" or self.stage in ("ENGAGED", "BLOCKED"):
            return None
        if self.stage == "MONITOR" and np.linalg.norm(pos - FAC) < DETECT_RADIUS:
            self.stage, self.t_threat = "THREAT", t
            return "threat"
        if self.stage == "THREAT" and t > self.t_threat + 1.0:
            self.stage = "AUTH" if self.cfg.authorized else "BLOCKED"
            return "authorized" if self.cfg.authorized else "blocked"
        if self.stage == "AUTH" and t >= self.cfg.attack_start:   # effect is timed, e.g. when the UAV reaches the target
            self.stage = "ENGAGED"
            return "engage"
        return None
