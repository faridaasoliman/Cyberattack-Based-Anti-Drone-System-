"""Simulation engine tying all modules together (one tick = DT seconds)."""
from dataclasses import dataclass
import numpy as np
from .config import *
from .attacks import REGISTRY
from .uav import UAV
from .monitor import Monitor
from .safety import SafetyModule
from .decision import Decision


@dataclass
class Result:
    outcome: str
    completed: bool
    duration: float
    max_dev: float
    unsafe: bool
    alarm: bool
    engaged: bool
    delay: float | None
    photos_valid: int = 0
    photos_taken: int = 0


class Simulation:
    def __init__(self, cfg: Config, record=True):
        self.cfg, self.record = cfg, record
        self.rng = np.random.default_rng(cfg.seed)
        self.attack = REGISTRY[cfg.scenario]()
        self.uav = UAV(HOME + self.rng.normal(0, 4, 2))
        self.monitor, self.safety, self.decision = Monitor(), SafetyModule(cfg.interlock), Decision(cfg)
        self.wind_bias = self.rng.normal(0, 1.5, 2)
        self.phase = self.rng.random() * 6
        self.t, self.k, self.ended, self.result = 0.0, 0, False, None
        self.hist, self.log = [], []
        self.est, self.reported = self.uav.pos.copy(), self.uav.pos.copy()
        self.last_msg, self.link_ok, self.age = 0.0, True, 0.0
        self.eff_on, self.eff_start, self.eff_end = False, None, None
        self.max_dev = 0.0
        self.series, self.trace_true, self.trace_est = [], [], []

    def _log(self, msg, kind=""):
        self.log.append((self.t, msg, kind))

    def _engage(self):
        c = self.cfg
        self.eff_on, self.eff_start = True, self.t
        self.eff_end = self.t + (1.0 if self.attack.injects_command else c.duration)
        self._log(f"Effect selected: {self.attack.name} (intensity {c.intensity}, {c.duration:.0f} s)", "act")
        if self.attack.injects_command:
            if c.cmd_auth:
                self._log("Unauthenticated command REJECTED by UAV (auth ON)", "act")
                self.monitor.schedule(self.t + 1.0)
            else:
                self.uav.mode = "RTH"
                self._log("Unauthenticated command ACCEPTED: UAV returns home", "bad")
                self.monitor.schedule(self.t + 1.5)

    def step(self):
        t, dt, c, u = self.t, DT, self.cfg, self.uav
        self.hist.append(u.pos.copy())
        ref = u.pos + self.rng.normal(0, 2, 2)                 # independent radar track
        # --- counter-UAV decision workflow
        act = self.decision.update(t, u.pos)
        if act == "threat": self._log("Threat identified: unauthorized UAV entering detection radius")
        elif act == "blocked": self._log("Authorization check FAILED: engagement blocked", "bad")
        elif act == "authorized": self._log(f"Authorization and safety check passed. Effect scheduled for t = {c.attack_start:.0f} s")
        elif act == "engage": self._engage()
        if self.eff_on and t >= self.eff_end:
            self.eff_on = False
            if not self.attack.injects_command: self._log("Effect ended", "act")
        # --- safety module
        if self.safety.assess(u.pos, dt): self._log("SAFETY: UAV in public/out-of-bounds area", "bad")
        if self.safety.must_withdraw(self.eff_on):
            self.eff_on, self.eff_end = False, t
            self._log("Safety interlock: effect withdrawn", "warn")
        # --- communication link (1 Hz messages)
        if self.k % 10 == 0 and not (self.eff_on and self.attack.drops_message(self.rng, c.intensity)):
            self.last_msg = t
        self.age = t - self.last_msg
        ok = self.age < 3.0
        if not ok and self.link_ok: self._log("Command link lost", "warn")
        if ok and not self.link_ok: self._log("Command link restored")
        self.link_ok = ok
        for m, kind in u.failsafe(t, ok): self._log(m, kind)
        # --- navigation estimate (possibly corrupted)
        fix = (self.attack.nav_measurement(u.pos, self.hist, t, self.eff_start, c.intensity)
               if self.eff_on else u.pos)
        self.est = fix + self.rng.normal(0, 1.5, 2)
        if ok: self.reported = self.est.copy()
        # --- monitor
        if self.monitor.update(t, self.reported, ref, self.age, dt):
            self._log(f"Monitor: anomaly detected, e(k)={self.monitor.e:.0f} m, telemetry age {self.age:.0f} s", "act")
        # --- UAV flight
        wind = self.wind_bias + 1.2 * np.array([np.sin(t / 7 + self.phase), np.cos(t / 9 + self.phase)])
        for m, kind in u.fly(self.est, wind, dt, t): self._log(m, kind)
        dev = path_deviation(u.pos)
        self.max_dev = max(self.max_dev, dev)
        if self.record:
            self.series.append((t, self.monitor.e, dev))
            if self.k % 2 == 0:
                self.trace_true.append(u.pos.copy()); self.trace_est.append(self.est.copy())
        self.t += dt; self.k += 1
        if u.mode in ("DONE", "LANDED") or self.t > T_MAX:
            self.ended = True; self._finish()

    def _finish(self):
        ph = self.uav.photos; taken = len(ph); valid = sum(1 for p in ph if p[1])
        if valid >= PHOTOS_NEEDED: o = "Completed (delayed)" if self.t > BASE_TIME * 1.15 else "Completed"
        elif self.uav.mode in ("LANDED", "RTH"): o = "Aborted (return-to-home)"
        elif taken >= PHOTOS_NEEDED: o = "Failed: photos not of the target"
        elif self.max_dev > 60: o = "Diverted"
        else: o = "Interrupted (timeout)"
        self._log(f"Outcome: {o} - {valid}/{PHOTOS_NEEDED} valid photos", "act")
        det, st = self.monitor.det_time, self.eff_start
        self.result = Result(o, valid >= PHOTOS_NEEDED, self.t, self.max_dev, self.safety.unsafe_time > 0, det is not None, st is not None,
                             det - st if (det is not None and st is not None and det >= st) else None, valid, taken)

    def run(self):
        while not self.ended: self.step()
        return self.result
