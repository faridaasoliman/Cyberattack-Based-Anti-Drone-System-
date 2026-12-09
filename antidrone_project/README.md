# Cyberattack-Based Anti-Drone Simulator (CCY4301)

**Software simulation only.** No real UAV, radio link or GNSS signal is used or transmitted. Attacks are abstract
transformations of simulated data. All numbers are simulated, not real-world performance claims.

## Setup
```
pip install -r requirements.txt     # Python 3.10+  (installs numpy and PySide6)
python main.py                      # GUI (live simulation + batch evaluation tabs)
python main.py --batch 30 --csv results.csv   # headless batch evaluation
python -m unittest discover -s tests          # tests
```

## Example mission
A hostile drone must fly to a refinery tank farm and take **5 photos** while hovering inside a 25 m photo zone. The defence starts a
simulated cyber effect at a chosen time (*Attack start*) to make the mission fail (fewer than 5 valid photos) without pushing the drone
into the public area. An effect that starts after the photos are taken fails to stop the mission.

## Structure (maps to the required modules)
| File | Required module |
|---|---|
| `antidrone/uav.py` | Target UAV simulator (position, mode, autopilot, link failsafe) |
| `antidrone/attacks.py` | Cyberattack-effect simulator: GNSS spoofing, comm DoS/jamming, replay, unauthorized command |
| `antidrone/monitor.py` | Monitoring module: e(k)=‖p_reported−p_reference‖, anomaly detection |
| `antidrone/decision.py` | Counter-UAV decision module: threat ID → authorization/safety check → effect selection |
| `antidrone/safety.py` | Safety & evaluation: public-area / boundary breaches, safety interlock |
| `antidrone/simulator.py` | Engine + event log + outcome assessment (completed / delayed / diverted / aborted / interrupted) |
| `antidrone/batch.py` | Trials, mission completion & disruption rate, detection delay, path deviation, confusion matrix |
| `qt_app.py`, `main.py` | Qt user interface (large live map, batch tab) and entry point |

## Reproducibility
Live runs use seed 7; batch trial *i* uses seed 1000+i for every scenario (comparable starting conditions).
The no-action baseline is always included.

## Report notes
Limitations: 2-D point-mass UAV, simple wind, abstract effects, rule-based monitor (no ML). Unintended-risk discussion:
spoofing can push the UAV toward the public area (see the interlock option); command acceptance without authentication
lets an attacker redirect the UAV.
