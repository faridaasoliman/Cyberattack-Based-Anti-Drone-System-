"""Safety and evaluation module: boundary / public-area violations and the interlock."""
import numpy as np
from .config import PUB, W, H


class SafetyModule:
    MARGIN = 40.0

    def __init__(self, interlock):
        self.interlock, self.unsafe_time, self.unsafe, self.dist = interlock, 0.0, False, 1e9

    def assess(self, pos, dt):
        x, y, w, h = PUB
        dx, dy = max(x - pos[0], 0, pos[0] - x - w), max(y - pos[1], 0, pos[1] - y - h)
        self.dist = float(np.hypot(dx, dy))
        self.out = not (0 <= pos[0] <= W and 0 <= pos[1] <= H)
        was, self.unsafe = self.unsafe, self.dist == 0 or self.out
        if self.unsafe:
            self.unsafe_time += dt
        return self.unsafe and not was      # True when a new breach starts

    def must_withdraw(self, effect_on):
        return self.interlock and effect_on and (self.dist < self.MARGIN or self.out)
