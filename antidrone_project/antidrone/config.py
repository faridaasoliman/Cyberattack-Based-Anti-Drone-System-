"""World geometry, constants and the run configuration."""
from dataclasses import dataclass
import numpy as np

W, H = 1000.0, 600.0                      # airspace size (m)
FAC = np.array([700.0, 300.0])            # restricted facility centre
FAC_R = 170.0                             # facility radius
HOME = np.array([80.0, 520.0])
WP1 = np.array([350.0, 380.0])
TARGET = FAC.copy()
ROUTE = [HOME, WP1, TARGET]
PUB = (780.0, 430.0, 200.0, 150.0)        # public area rectangle: x, y, w, h
SPEED, DT, T_MAX = 15.0, 0.1, 150.0       # m/s, s, s
DETECT_RADIUS = FAC_R + 170.0
SUCCESS_RADIUS = 25.0
PHOTOS_NEEDED, PHOTO_INTERVAL, PHOTO_RADIUS = 5, 2.0, 25.0   # mission objective: 5 valid photos of the target
BASE_TIME = (np.linalg.norm(WP1 - HOME) + np.linalg.norm(TARGET - WP1)) / SPEED + 1.0 + (PHOTOS_NEEDED - 1) * PHOTO_INTERVAL


def seg_dist(p, a, b):
    """Distance from point p to segment a-b."""
    ab = b - a
    u = np.clip(np.dot(p - a, ab) / np.dot(ab, ab), 0.0, 1.0)
    return float(np.linalg.norm(p - (a + u * ab)))


def path_deviation(p):
    """Distance from the true position to the planned route."""
    return min(seg_dist(p, ROUTE[i], ROUTE[i + 1]) for i in range(len(ROUTE) - 1))


@dataclass
class Config:
    scenario: str = "spoof"      # none | spoof | dos | replay | cmd
    duration: float = 40.0       # attack-effect window (s)
    intensity: int = 5           # meaning depends on the attack (see attacks.py)
    authorized: bool = True      # operator authorization for engagement
    interlock: bool = True       # safety interlock withdraws the effect near the public area
    cmd_auth: bool = False       # UAV authenticates commands (unauthorized-command scenario)
    seed: int = 7
    attack_start: float = 40.0   # time (s) at which the authorized effect starts
