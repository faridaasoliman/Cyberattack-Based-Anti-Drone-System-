# 🛡️ Cyberattack-Based Anti-Drone Simulator

\<p align="center">   \<strong>A Python-based simulation platform for analyzing cyber threats against UAV systems and evaluating defensive mechanisms.\</strong> \</p>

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

| Attack                  | Description                                                   | Potential Impact                                |
| ----------------------- | ------------------------------------------------------------- | ----------------------------------------------- |
| 📍 GNSS Spoofing        | Introduces false navigation information into the simulation.  | Position manipulation and navigation deviation. |
| 📡 Communication DoS    | Simulates disruption of the drone's communication link.       | Delayed updates and communication loss.         |
| 🔁 Replay Attack        | Reuses previously recorded information or commands.           | Outdated information and inconsistent behavior. |
| 🚫 Unauthorized Command | Simulates attempts to execute commands without authorization. | Unintended actions and mission deviation.       |

## 🏗️ System Architecture

The system consists of six main components:

| Component                           | Responsibility                                                           |
| ----------------------------------- | ------------------------------------------------------------------------ |
| 🚁 **Target UAV Simulator**         | Models drone movement, navigation, communication, and mission execution. |
| ⚡ **Cyberattack-Effect Simulator**  | Applies simulated attack effects to the virtual environment.             |
| 🔍 **Monitoring Module**            | Observes drone behavior and identifies suspicious conditions.            |
| 🛡️ **Counter-UAV Decision Module** | Evaluates detected threats and determines defensive responses.           |
| ⚖️ **Safety & Evaluation Module**   | Enforces safety restrictions and collects performance metrics.           |
| ⚙️ **Simulation Engine**            | Coordinates all modules and manages simulation execution.                |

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
    G --> I[Safety Mechanisms]
    H --> I
    I --> J[Record Metrics and Results]
    J --> K[Simulation Evaluation]
```

## 🔄 Simulation Environment

### Refinery Site Alpha

The primary case study models a drone approaching a restricted refinery facility.

**Mission scenario:**

- The drone approaches the simulated facility.
- It attempts to capture five valid photographs.
- A photograph is considered valid only when captured inside the predefined target zone.
- Different attack scenarios are introduced to evaluate their impact on mission execution.
- Monitoring and defensive mechanisms observe and respond to abnormal behavior.

This scenario provides a consistent environment for comparing normal drone operations with attack-affected operations.

## 🔍 Monitoring & Detection

The Monitoring Module continuously evaluates the simulated UAV's operational state.

Key monitoring indicators include:

- **Position Consistency:** Compares reported drone position with the reference or radar position.
- **Communication Freshness:** Checks communication-link age to identify delayed or stale updates.
- **Command Authorization:** Ensures that only authorized simulated commands are accepted.
- **Behavioral Anomalies:** Identifies suspicious deviations from expected operational behavior.

## 🛡️ Defensive & Safety Mechanisms

The simulator incorporates defensive logic to reduce the impact of simulated attacks.

- **Threat Detection:** Identifies suspicious navigation and communication conditions.
- **Command Validation:** Rejects unauthorized commands.
- **Defensive Decision-Making:** Uses monitoring results to determine appropriate responses.
- **Safety Interlock:** Withdraws simulated attack effects when the drone approaches a public area or moves outside permitted boundaries.
- **Controlled Simulation:** Keeps all attack effects restricted to virtual data and simulated operations.

## 📊 Evaluation & Performance Metrics

The project uses simulation results to assess the effectiveness of its monitoring and defensive mechanisms.

Evaluation focuses on:

| Metric                       | Purpose                                                                     |
| ---------------------------- | --------------------------------------------------------------------------- |
| Detection Rate / Recall      | Measures the system's ability to identify simulated attacks.                |
| Precision                    | Measures how accurately detected alerts represent actual simulated threats. |
| False Positive Rate          | Evaluates incorrect alerts during normal operation.                         |
| Mission Success Rate         | Measures whether the drone completes its assigned mission.                  |
| Mission Failure / Abort Rate | Measures how often a mission is interrupted or prevented.                   |
| Safety Violations            | Tracks breaches of predefined simulation boundaries.                        |

The simulator also supports batch evaluation and CSV-based result collection for comparing different scenarios.

## 🖥️ Technology Stack

| Technology           | Usage                                     |
| -------------------- | ----------------------------------------- |
| 🐍 Python            | Core development and simulation logic     |
| 🖼️ PySide6          | Graphical User Interface                  |
| 📄 CSV               | Simulation metrics and result storage     |
| 🧪 Automated Testing | Testing and validation of system behavior |

## 📁 Main Capabilities

- Interactive simulation through a graphical interface.
- Multiple configurable cyberattack scenarios.
- Continuous UAV state monitoring.
- Defensive decision-making and safety enforcement.
- Batch simulation and evaluation.
- CSV-based performance reporting.
- Automated testing.

## ⚙️ Simulation Timing

The Simulation Engine operates using a **0.1-second simulation tick**, coordinating drone behavior, attack effects, monitoring, and defensive responses.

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

## 🚀 Project Purpose

The project demonstrates the importance of cybersecurity in UAV environments by connecting attack simulation, threat monitoring, defensive decision-making, and safety evaluation within one integrated platform.

---

\<p align="center">
&#x20; \<strong>🛡️ Cybersecurity • UAV Simulation • Threat Detection • Defensive Systems\</strong>
\</p>
