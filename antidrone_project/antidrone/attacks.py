"""Abstract cyber-effect models. They only transform *simulated* data; no real signals exist."""
import numpy as np
from .config import DT


class Attack:
    name = "No-action baseline"
    desc = "Reference run, no intervention"
    param_label = "Intensity (not used)"
    injects_command = False

    def nav_measurement(self, true_pos, hist, t, t0, intensity):
        """Navigation fix the UAV receives (before sensor noise)."""
        return true_pos

    def drops_message(self, rng, intensity):
        return False


class GNSSSpoof(Attack):
    name = "GNSS spoofing effect"
    desc = "Synthetic fix drifting away from the truth"
    param_label = "Drift rate (m/s)"

    def nav_measurement(self, true_pos, hist, t, t0, intensity):
        return true_pos + intensity * (t - t0) * np.array([-0.5, -0.85])


class CommDoS(Attack):
    name = "Comm DoS / jamming effect"
    desc = "Simulated message loss, failsafe behaviour"
    param_label = "Message-loss probability (x10 %)"

    def drops_message(self, rng, intensity):
        return rng.random() < intensity / 10.0


class Replay(Attack):
    name = "Replay attack"
    desc = "Old recorded state fed back to the UAV"
    param_label = "Replay lag (x2 s)"

    def nav_measurement(self, true_pos, hist, t, t0, intensity):
        lag = int(round(intensity * 2.0 / DT))
        return hist[max(0, len(hist) - 1 - lag)]


class UnauthCommand(Attack):
    name = "Unauthorized command"
    desc = "Unauthenticated return-to-home command"
    injects_command = True


REGISTRY = {"none": Attack, "spoof": GNSSSpoof, "dos": CommDoS,
            "replay": Replay, "cmd": UnauthCommand}
