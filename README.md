# 🛡️ Cyberattack-Based Anti-Drone Simulator



---

## 📌 Overview

The **Cyberattack-Based Anti-Drone Simulator** is a cybersecurity simulation project designed to demonstrate how cyberattacks can affect Unmanned Aerial Vehicles (UAVs) and how defensive mechanisms can detect and respond to suspicious behavior.

The system provides a controlled virtual environment where different attack scenarios are simulated against a drone performing a predefined mission. It combines attack simulation, real-time monitoring, defensive decision-making, and performance evaluation.

**The project operates entirely in a simulated environment. It does not interact with real drones, GPS/GNSS devices, radio systems, or external infrastructure.**

## 🎯 Objectives

- Simulate common cyber threats targeting UAV systems.
- Analyze the impact of attacks on drone navigation, communication, and commands.
- Detect abnormal behavior through continuous monitoring.
- Demonstrate defensive responses to detected threats.
- Enforce safety restrictions during simulation.
- Evaluate system performance using measurable metrics.

## ⚔️ Simulated Attack Scenarios

The simulator implements four attack scenarios:

| Attack                         | Description                                                   | Potential Impact                                |
| ------------------------------ | ------------------------------------------------------------- | ----------------------------------------------- |
| 📍 GNSS Spoofing               | Introduces false navigation information into the simulation.  | Position manipulation and navigation deviation. |
| 📡 Communication DoS / Jamming | Simulates disruption of the drone's communication link.       | Delayed updates and communication loss.         |
| 🔁 Replay Attack               | Reuses previously recorded information or commands.           | Outdated information and inconsistent behavior. |
| 🚫 Unauthorized Command        | Simulates attempts to execute commands without authorization. | Unintended actions and mission deviation.       |

## 🏗️ System Architecture

The system consists of six main components:

| Component                           | Responsibility                                                                                        |
| ----------------------------------- | ----------------------------------------------------------------------------------------------------- |
| 🚁 **Target UAV Simulator**         | Models drone movement, position, autopilot, and communication-link failsafe behavior.                 |
| ⚡ **Cyberattack-Effect Simulator**  | Applies simulated GNSS spoofing, communication DoS/jamming, replay, and unauthorized-command effects. |
| 🔍 **Monitoring Module**            | Observes drone behavior, compares reported and reference positions, and detects anomalies.            |
| 🛡️ **Counter-UAV Decision Module** | Evaluates detected threats and applies authorization and safety checks before selecting a response.   |
| ⚖️ **Safety & Evaluation Module**   | Enforces public-area and boundary restrictions and evaluates safety violations.                       |
| ⚙️ **Simulation Engine**            | Coordinates simulation execution, records events, and assesses mission outcomes.                      |

### Simulation Workflow

```mermaid
flowchart TD
    A[Initialize Simulation] --> B[Target UAV Mission]
    B --> C[Select Attack Scenario]
    C --> D[Apply Simulated Attack Effects]
    D --> E[Monitoring Module]
    E --> F{Suspicious Behavior Detected?}
    F -->|Yes| G[Counter-UAV Decision]
    F -->|No| H[Continue Monitoring]
    G --> I[Authorization and Safety Checks]
    H --> I
    I --> J[Safety Mechanisms]
    J --> K[Record Events and Metrics]
    K --> L[Simulation Evaluation]
```

## 🔄 Example Mission: Refinery Site Alpha

The primary case study models a hostile drone approaching a refinery tank farm.

### Mission Scenario

- The drone must fly toward the refinery tank farm.
- It must capture **five valid photographs** to complete its mission.
- A photograph is considered valid only when the drone is hovering inside the predefined **25-meter photo zone**.
- The defense initiates a simulated cyber effect at a configurable time, referred to as **Attack Start**.
- The objective is to prevent mission completion by reducing the number of valid photographs below five, without allowing the drone to enter the public area.

### Mission Evaluation

The mission outcome depends on the drone's performance and the timing of the simulated effect.

- **Mission Completed:** The drone successfully captures all five valid photographs.
- **Mission Delayed:** The mission takes longer than expected.
- **Mission Diverted:** The drone moves away from its intended mission path.
- **Mission Aborted:** The mission is terminated.
- **Mission Interrupted:** The mission is disrupted before successful completion.

An important part of the evaluation is attack timing. If the simulated effect starts after all five photographs have already been captured, it cannot prevent the mission from succeeding.

## 🔍 Monitoring & Detection

The Monitoring Module continuously evaluates the simulated UAV's operational state.

Key monitoring indicators include:

- **Position Consistency:** Compares reported drone position with the reference or radar position.
- **Communication Freshness:** Checks communication-link age to identify delayed or stale updates.
- **Anomaly Detection:** Identifies suspicious deviations from expected operational behavior.

The position error is represented by:

[
e(k)=|p\_{\text{reported}}-p\_{\text{reference}}|
]

Where:

- (e(k)) represents the position error at simulation step (k).
- (p\_{\text{reported}}) represents the reported drone position.
- (p\_{\text{reference}}) represents the reference position.

A significant difference between the two positions may indicate suspicious navigation behavior.

## 🛡️ Defensive & Safety Mechanisms

The simulator incorporates defensive logic to reduce the impact of simulated attacks.

- **Threat Detection:** Identifies suspicious navigation and communication conditions.
- **Authorization Checks:** Prevents unauthorized commands from being accepted.
- **Safety Validation:** Checks whether a proposed effect is permitted under the current simulation conditions.
- **Defensive Decision-Making:** Uses monitoring results to determine appropriate responses.
- **Safety Interlock:** Withdraws simulated attack effects when the drone approaches a public area or moves outside permitted boundaries.
- **Controlled Simulation:** Keeps all attack effects restricted to virtual data and simulated operations.

## 📊 Evaluation & Performance Metrics

The project supports batch evaluation to measure the effectiveness of its monitoring and defensive mechanisms across multiple simulation trials.

| Metric                  | Purpose                                                                           |
| ----------------------- | --------------------------------------------------------------------------------- |
| Mission Completion Rate | Measures how often the drone successfully completes its mission.                  |
| Mission Disruption Rate | Measures how often a simulated attack prevents successful mission completion.     |
| Detection Rate / Recall | Measures the system's ability to identify simulated attacks.                      |
| Precision               | Measures how accurately detected alerts represent actual simulated threats.       |
| Detection Delay         | Measures the time between the start of an attack and its detection.               |
| Path Deviation          | Measures how far the drone moves from its expected route.                         |
| Confusion Matrix        | Summarizes detection outcomes, including true and false positives and negatives.  |
| Safety Violations       | Tracks breaches of predefined simulation boundaries and public-area restrictions. |

Batch results can be exported to CSV files for further analysis and comparison.

## 🖥️ Technology Stack

| Technology         | Usage                                 |
| ------------------ | ------------------------------------- |
| 🐍 Python 3.10+    | Core development and simulation logic |
| 🖼️ PySide6        | Graphical User Interface              |
| 🔢 NumPy           | Numerical operations and calculations |
| 📄 CSV             | Simulation metrics and result storage |
| 🧪 Python Unittest | Automated testing                     |

## 🚀 Setup & Installation

### Prerequisites

- Python **3.10 or later**
- pip package manager

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-folder>
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs the required dependencies, including NumPy and PySide6.

### 3. Run the Graphical Interface

```bash
python main.py
```

The GUI provides:

- Live simulation.
- Interactive simulation controls.
- Batch evaluation.

### 4. Run Headless Batch Evaluation

```bash
python main.py --batch 30 --csv results.csv
```

This executes 30 simulation trials without opening the graphical interface and exports the results to `results.csv`.

### 5. Run Automated Tests

```bash
python -m unittest discover -s tests
```

This discovers and executes the automated tests located in the `tests` directory.

## 📁 Project Structure

The project is organized into modules corresponding to the main system components.

| File                     | Module / Responsibility                                                                                                       |
| ------------------------ | ----------------------------------------------------------------------------------------------------------------------------- |
| `antidrone/uav.py`       | **Target UAV Simulator:** Position, operating mode, autopilot, and communication-link failsafe.                               |
| `antidrone/attacks.py`   | **Cyberattack-Effect Simulator:** GNSS spoofing, communication DoS/jamming, replay, and unauthorized commands.                |
| `antidrone/monitor.py`   | **Monitoring Module:** Position-error calculation and anomaly detection.                                                      |
| `antidrone/decision.py`  | **Counter-UAV Decision Module:** Threat identification, authorization and safety checks, and effect selection.                |
| `antidrone/safety.py`    | **Safety & Evaluation:** Public-area and boundary-breach checks, including the safety interlock.                              |
| `antidrone/simulator.py` | **Simulation Engine:** Simulation execution, event logging, and outcome assessment.                                           |
| `antidrone/batch.py`     | **Batch Evaluation:** Trials, mission completion and disruption rates, detection delay, path deviation, and confusion matrix. |
| `qt_app.py`              | **Graphical Interface:** Qt-based user interface with a live map and batch evaluation tab.                                    |
| `main.py`                | **Entry Point:** Launches the GUI or starts headless batch evaluation.                                                        |
| `requirements.txt`       | Project dependencies.                                                                                                         |
| `tests/`                 | Automated test suite.                                                                                                         |

## 🔁 Reproducibility

The project supports repeatable evaluation through batch simulation and structured result collection.

For reproducible experiments:

1. Use the same mission scenario and environment configuration.
2. Keep attack parameters and attack start times consistent when comparing trials.
3. Run the same number of trials for each experiment.
4. Export results using the CSV option.
5. Compare mission outcomes, detection performance, path deviation, and safety metrics.

Example:

```bash
python main.py --batch 30 --csv results.csv
```

The exported CSV file provides a record of the batch evaluation results for further analysis.

## 🚧 Limitations & Future Improvements

### Current Limitations

- The simulator models UAV behavior rather than controlling physical drones.
- Attack scenarios represent simulated effects, not real-world attack execution.
- Detection is based on the indicators and conditions implemented in the simulation.
- Results depend on the configured scenarios and simulation parameters.

### Future Improvements

- Introduce additional UAV cyberattack scenarios.
- Improve anomaly detection and monitoring accuracy.
- Expand the simulated environment and mission types.
- Add more configurable defensive strategies.
- Improve visualization and reporting capabilities.
- Support more extensive batch testing and comparative analysis.

## 🔐 Ethical Use & Safety

This project was developed for **educational, research, and cybersecurity simulation purposes**.

All attacks are represented through controlled changes to simulated data. The system does not perform real-world interference, unauthorized access, or attacks against physical UAVs or communication infrastructure.

The safety interlock is an essential part of the simulation and is designed to prevent simulated effects from violating predefined public-area and operational boundaries.

---

