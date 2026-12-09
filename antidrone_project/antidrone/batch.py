"""Monte-Carlo batch evaluation, performance measures and confusion matrix."""
import csv
from dataclasses import replace
import numpy as np
from .config import Config
from .attacks import REGISTRY
from .simulator import Simulation


def run_batch(cfg: Config, n=30, progress=None):
    rows, results = [], []
    for si, scn in enumerate(REGISTRY):
        rs = [Simulation(replace(cfg, scenario=scn, seed=1000 + i), record=False).run() for i in range(1, n + 1)]
        results += rs
        dl = [r.delay for r in rs if r.delay is not None]
        rows.append(dict(scenario=REGISTRY[scn].name, trials=n,
                         completion=100 * np.mean([r.completed for r in rs]),
                         disruption=100 * np.mean([not r.completed for r in rs]),
                         delay=float(np.mean(dl)) if dl else float("nan"), n_det=len(dl),
                         max_dev=float(np.mean([r.max_dev for r in rs])),
                         duration=float(np.mean([r.duration for r in rs])), photos=float(np.mean([r.photos_valid for r in rs])),
                         safety=100 * np.mean([r.unsafe for r in rs]),
                         alarm=100 * np.mean([r.alarm for r in rs])))
        if progress: progress((si + 1) / len(REGISTRY))
    return rows, confusion(results)


def confusion(results):
    """Label = effect engaged; prediction = monitor alarm."""
    tp = sum(r.engaged and r.alarm for r in results); fn = sum(r.engaged and not r.alarm for r in results)
    fp = sum(not r.engaged and r.alarm for r in results); tn = sum(not r.engaged and not r.alarm for r in results)
    div = lambda a, b: a / b if b else 0.0
    p, rc = div(tp, tp + fp), div(tp, tp + fn)
    return dict(TP=tp, FN=fn, FP=fp, TN=tn, accuracy=div(tp + tn, tp + tn + fp + fn), precision=p, recall=rc,
                f1=div(2 * p * rc, p + rc), fpr=div(fp, fp + tn))


def save_csv(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
