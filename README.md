# Adaptive Continuous Authentication & Account-Takeover Detection

[![Course](https://img.shields.io/badge/Course-UCS503P%20Software%20Engineering%20Project-crimson?style=flat-square)](https://www.thapar.edu/)
[![Institution](https://img.shields.io/badge/Institution-TIET%20Patiala-blue?style=flat-square)](https://www.thapar.edu/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/Framework-Flask%203.0%2B-black?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![ML Model](https://img.shields.io/badge/ML%20Engine-Isolation%20Forest%20(Scikit--Learn)-orange?style=flat-square&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Privacy](https://img.shields.io/badge/Privacy-HMAC--SHA256%20Zero--Logging-success?style=flat-square)](https://en.wikipedia.org/wiki/HMAC)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)](LICENSE)

> **Real-Time Keystroke Dynamics & Behavioral Anomaly Detection for Zero-Trust Continuous Session Security**

---

## 📌 Executive Overview

Traditional identity and access management (IAM) models rely on **point-in-time perimeter authentication**—passwords, SMS one-time codes, or hardware tokens verified exclusively at the moment of login. Once granted, a session token inherits full, perpetual trust until explicit expiration or manual sign-out. This paradigm introduces critical security vulnerabilities:

1. **Unattended Workstation Takeovers:** An authenticated workstation left physically unlocked can be hijacked by an unauthorized actor within seconds.
2. **Post-Authentication Session Hijacking:** Stolen browser cookies or hijacked bearer tokens allow an adversary to operate with full privileges without ever encountering login credentials.
3. **Binary Trust Blindness:** Traditional systems are oblivious to mid-session risk; they cannot modulate access dynamically as suspicious behavioral anomalies emerge.

**Adaptive Continuous Authentication (ACA)** resolves this fundamental gap by establishing a **Zero-Trust behavioral verification engine**. By passively monitoring user keystroke dynamics—dwell time, flight duration, typing cadence, and hesitation frequencies—ACA computes a rolling **Trust Score (0–100%)** updated every 10-second evaluation window. 

When typing behavior matches the enrolled baseline, the session remains uninterrupted. The instant an uncharacteristic typing rhythm is detected (such as an imposter taking over the keyboard), the system throttles trust and executes real-time defensive countermeasures: prompting step-up re-authentication or immediately terminating the session.

---

## ✨ Key Features

- **⏱️ Non-Intrusive Continuous Verification:** Evaluates user identity passively across sliding 10-second behavioral windows without disrupting user workflow or requiring cumbersome re-prompting.
- **🛡️ Privacy-by-Design Zero-Keystroke Logging:** Actual typed alphanumeric characters are **never stored or transmitted**. Raw key events are irreversibly transformed on the client using **HMAC-SHA256** with ephemeral session keys; only relative timing intervals and non-invertible hashes leave the client.
- **🧠 Scikit-Learn Anomaly Detection Pipeline:** Utilizes an unsupervised **Isolation Forest** (100 isolation trees) preceded by median imputation and z-score feature standardization, allowing accurate anomaly detection without requiring negative imposter training samples.
- **⚖️ 3-Tier Dynamic Policy Decision Engine:**
  - **`TRUSTED` (Score 70–100%):** Typing behavior matches legitimate baseline; transparent access (`ALLOW`).
  - **`VERIFY` (Score 40–69%):** Marginal anomaly detected; flags suspicious activity and recommends step-up MFA (`PROMPT_REAUTH`).
  - **`REJECT` (Score 0–39%):** Critical behavioral divergence; restricts access and locks session (`LOCK_SESSION`).
- **⏸️ Inactive Window Leniency Policy:** Implements an intelligent holding policy where windows with $< 5$ keystrokes enter `HOLD/INACTIVE` state, ensuring idle users are never penalized for reading, thinking, or stepping away.
- **📊 Dual Real-Time Interfaces (Web SOC + Native Windows Desktop App):**
  - **Flask SOC Web Dashboard:** Responsive dark-mode cockpit featuring an animated SVG radial trust gauge, rolling 40-window score graph, biometric telemetry cards, and accelerated Replay Mode.
  - **Local Windows Desktop Monitor (`desktop_app.py`):** One-click standalone laptop app (`run_local_monitor.bat`) with lazy ML loading (`0.245 s` startup), startup choice between **Background Profile Training** (learn your rhythm while working normally in any app) and **Live Verification**, plus native Windows Toast & popup mismatch alerts.

---

## 🏗️ System Architecture

The ACA platform decouples low-level biometric capture, cryptographic normalization, behavioral windowing, machine learning inference, and presentation:

```mermaid
flowchart TD
    subgraph Client["Client-Side Layer (Browser / OS Collector)"]
        User(["👤 User Typing"]) --> Listener["Hardware / DOM Keystroke Listener"]
        Listener --> Hasher["HMAC-SHA256 Key Anonymizer\n(Zero Plaintext Persisted)"]
        Hasher --> Batcher["10-Second Window Aggregator\n(Min. 5 Characters Active Gate)"]
    end

    subgraph API["Backend Service Gateway (Flask REST API)"]
        Batcher -->|"POST /api/window"| Endpoints["REST Controller (/api/start, /api/window, /api/state)"]
        Endpoints --> Adapter["Engine Adapter & Validator"]
    end

    subgraph FeatureEngineering["Biometric Feature Extraction Engine"]
        Adapter --> Timings["Key Timing Processor"]
        Timings --> Dwell["Dwell / Hold Time (ms)\n[Release - Press]"]
        Timings --> Flight["Flight Time (ms)\n[Next Press - Prev Release]"]
        Timings --> Metrics["Cadence (Chars/sec)\nHold Jitter (Std Dev)\nPause Count (>500ms)"]
    end

    subgraph MLEngine["ML Anomaly & Trust Scoring Pipeline"]
        Dwell & Flight & Metrics --> Imputer["SimpleImputer (Strategy: Median)"]
        Imputer --> Scaler["StandardScaler (Z-Score Normalization)"]
        Scaler --> Model["IsolationForest (100 Decision Trees)\nAnomaly Score [-0.10, +0.10]"]
        Model --> Scorer["Clipped Linear Trust Mapping\n[0 - 100% Continuous Trust Score]"]
    end

    subgraph PolicyEngine["Zero-Trust Security Decision Layer"]
        Scorer --> Policy{"Trust Threshold Check"}
        Policy -->|"Trust >= 70"| Allow["🟢 Status: TRUSTED\nAction: ALLOW"]
        Policy -->|"40 <= Trust < 70"| Verify["🟡 Status: VERIFY\nAction: PROMPT_REAUTH"]
        Policy -->|"Trust < 40"| Reject["🔴 Status: REJECT\nAction: LOCK_SESSION"]
        Adapter -.->|"Chars < 5"| Hold["⚪ Status: INACTIVE\nAction: HOLD (Score Maintained)"]
    end

    subgraph Dashboard["Security Operations Center (Web UI)"]
        Allow & Verify & Reject & Hold --> StateSync["Session State Synchronizer"]
        StateSync --> RadialGauge["Dynamic SVG Radial Trust Gauge"]
        StateSync --> Timeline["Rolling SVG Score Timeline Graph"]
        StateSync --> TelemetryCards["Live Biometric Telemetry Cards"]
    end
```

---

## 📊 Performance Specifications & Engineering Benchmarks

| Metric | Target Specification | Measured Prototype Benchmark | Verification Scope & Notes |
| :--- | :--- | :--- | :--- |
| **Model Inference Latency** | $\le 5.0\text{ ms}$ | **$0.42 - 0.88\text{ ms}$** | Scikit-learn pipeline inference per 10s window |
| **End-to-End API Response** | $\le 50.0\text{ ms}$ | **$12.3 - 24.1\text{ ms}$** | Client POST to evaluated trust score returned |
| **Evaluation Window Size** | $10.0\text{ s}$ | **$10.0\text{ s}$** | Sliding time slice capturing stable cadence |
| **Active Typing Threshold** | $\ge 5\text{ chars}$ | **$5\text{ character presses}$** | Windows below threshold hold trust (no penalty) |
| **Cryptographic Hash Overhead** | $\le 1.0\text{ ms}$ | **$0.08\text{ ms / key}$** | Client-side HMAC-SHA256 key pseudonymization |
| **Desktop GUI Startup Latency** | $\le 1.0\text{ s}$ | **$0.245\text{ s}$** | Native Tkinter monitor with lazy ML preloading |
| **Memory Footprint** | $\le 100\text{ MB}$ | **$38.4\text{ MB}$** | Flask server + serialized pipeline in memory |
| **Automated Test Suite** | $100\%$ Pass Rate | **16 / 16 Passed (100%)** | Collector, Flask API/CSRF & Desktop Monitor unit tests |
| **Formal V&V Test Matrix** | $100\%$ Pass Rate | **15 / 15 Passed (100%)** | Positive, negative, boundary, privacy & security cases |

---

## 📂 Repository Structure

```text
ucs503_project/
├── .github/workflows/deploy-docs.yml       # GitHub Actions CI/CD for MkDocs GitHub Pages
├── assets/                                 # TIET branding, logos, and MkDocs styling
│   ├── stylesheets/extra.css               # Material MkDocs CSS overrides
│   ├── favicon.png                         # Project favicon
│   └── tiet-logo.svg                       # Thapar Institute of Engineering & Technology logo
├── code/                                   # Complete Application Source Code
│   ├── collectors/
│   │   └── keyboard_logger.py              # OS-level pynput collector with HMAC-SHA256 hashing
│   ├── data/processed/
│   │   └── keyboard_window_features.csv    # Benchmark 10s behavioral feature windows
│   ├── models/
│   │   └── anomaly_model.pkl               # Serialized Isolation Forest pipeline artifact
│   ├── src/
│   │   ├── authentication/decision.py      # 3-tier policy mapper (ALLOW, PROMPT_REAUTH, LOCK_SESSION)
│   │   ├── authentication/engine.py        # Stateful continuous authentication orchestrator
│   │   ├── features/keystroke_features.py  # Dwell time, flight time & 10s window extractor
│   │   ├── models/config.py                # ML feature contract & hyperparameters
│   │   ├── models/predict.py               # Low-latency anomaly model inference wrapper
│   │   ├── models/train_model.py           # Scikit-Learn training & serialization pipeline
│   │   └── scoring/trust_score.py          # Clipped linear trust calibration (0–100%)
│   ├── static/                             # Frontend client assets (dashboard.js, style.css, favicon.svg)
│   ├── templates/                          # Jinja2 views (dashboard.html, login.html, icons.html)
│   ├── tests/                              # Automated unit & integration tests (16 tests)
│   │   ├── test_collector.py               # HMAC hashing & path-traversal security tests
│   │   ├── test_dashboard.py               # End-to-end Flask API, CSRF & replay tests
│   │   └── test_desktop_monitor.py         # Desktop cooldown alerts & background trainer tests
│   ├── auth.py                             # Web session authentication helpers
│   ├── desktop_app.py                      # Native Windows Tkinter GUI (Train / Verify modes)
│   ├── desktop_monitor.py                  # Background pynput engine, ProfileTrainer & Windows alerts
│   ├── engine_adapter.py                   # Streaming & replay adapter with @lru_cache model lookup
│   ├── main.py                             # Flask REST API gateway & web server entrypoint
│   └── requirements.txt                    # Python dependencies
├── docs/                                   # Formal UML/DFD/ER diagrams, Gantt, V&V tests & MkDocs
│   ├── Diagrams/                           # All 8 standardized diagram categories (individual folders)
│   │   ├── ACA_ER_Diagram/                 # Chen ER schema PDF
│   │   ├── ACA_Swimlane/                   # 4-lane UML Swimlane Activity PDF
│   │   ├── Class_Diagram_ACA/              # UML Class Diagram PDF
│   │   ├── CollaborationDiagram_ACA/       # UML Collaboration Diagram PDF
│   │   ├── DataFlowDiagram_ACA/            # Balanced DFD Level 0, Level 1 & Level 2 PDF
│   │   ├── DeploymentDiagram_ACA/          # UML Physical Deployment Diagram PDF
│   │   ├── SequenceDiagram_ACA/            # UML Sequence Diagram PDF
│   │   └── UseCaseDiagram_ACA/             # UML Use Case Diagram PDF
│   ├── ACA_Gantt_Chart.pdf                 # 16-Week Master Project Gantt Schedule (25 tasks)
│   ├── ACA_Test_Cases.pdf                  # Formal 15-Scenario Verification & Validation Test Suite
│   └── index.md                            # MkDocs documentation homepage
├── journals/                               # Individual engineering work journals (W1–W16)
│   ├── 1024030456-yatharth/journal.md      # Yatharth Kansal engineering journal
│   ├── 1024030457-anjali/journal.md        # Anjali Kumari engineering journal
│   └── 1024030464-ridhi/journal.md         # Ridhi Batra engineering journal
├── project-proposal/                       # Proposal LaTeX, PDF & Presentation PDF
├── project-report-prototype-stage/         # Prototype Report LaTeX, PDF & Presentation PDF
├── project-report-final/                   # Final Report LaTeX, PDF & Final Presentation PDF
├── Makefile                                # Automation helpers (docs, run, test)
├── mkdocs.yml                              # Material MkDocs configuration
├── run_local_monitor.bat                   # One-click Windows launcher for native Desktop Monitor
└── README.md                               # Project master documentation
```

---

## Contributor and code review guide

For a quick technical review, start with the following implementation areas. This is a team project; the individual engineering journals distinguish ownership from shared work.

| Area | Source | Contributor journal |
| :--- | :--- | :--- |
| ML pipeline and trust scoring | [Feature extraction](code/src/features/keystroke_features.py) · [Inference](code/src/models/predict.py) · [Trust score](code/src/scoring/trust_score.py) | [Yatharth Kansal](journals/1024030456-yatharth/journal.md) |
| API, browser telemetry and dashboard | [Flask gateway](code/main.py) · [Session authentication](code/auth.py) · [Browser dashboard](code/static/dashboard.js) · [API tests](code/tests/test_dashboard.py) | [Anjali Kumari](journals/1024030457-anjali/journal.md) |
| Verification and engineering documentation | [Test suite](code/tests/) · [Diagrams](docs/Diagrams/) · [V&V test cases](docs/ACA_Test_Cases.pdf) | [Ridhi Batra](journals/1024030464-ridhi/journal.md) |

The benchmarks in this README are prototype measurements and should not be interpreted as independent production security certification.

---

## 📐 Formal Software Engineering Deliverables

* 🌐 **Live Project Documentation Site (GitHub Pages):** **[https://anjalikumari990.github.io/ucs503_project/](https://anjalikumari990.github.io/ucs503_project/)**

| Deliverable | Description | Format & Access Link |
| :--- | :--- | :--- |
| **Project Proposal** | Formal LaTeX proposal & pitch slides covering Zero-Trust motivation, scope, and timeline | [Report PDF](project-proposal/Adaptive_Continuous_Auth_Proposal.pdf) • [LaTeX](project-proposal/Adaptive_Continuous_Auth_Proposal.tex) • [Presentation PDF](project-proposal/Adaptive_Continuous_Auth_Proposal_ppt.pdf) |
| **Prototype Stage Report** | Mid-semester prototype evaluation report & presentation with initial benchmarks | [Report PDF](project-report-prototype-stage/Adaptive_Continuous_Auth_Report_Prototype.pdf) • [LaTeX](project-report-prototype-stage/Adaptive_Continuous_Auth_Report_Prototype.tex) • [Presentation PDF](project-report-prototype-stage/Adaptive_Continuous_Auth_Prototype_Presentation.pdf) |
| **Final Project Report** | Complete capstone engineering report & final viva deck covering Web SOC + Desktop App | [Final Report PDF](project-report-final/Adaptive_Continuous_Auth_Final_Report.pdf) • [LaTeX](project-report-final/Adaptive_Continuous_Auth_Final_Report.tex) • [Presentation PDF](project-report-final/Adaptive_Continuous_Auth_Final_Presentation.pdf) |
| **Data Flow Diagrams (0, 1, 2)** | Balanced Context (Level 0), System Decomposition (Level 1) & Process 5.0 (Level 2) | [View DFD PDF](docs/Diagrams/DataFlowDiagram_ACA/DataFlowDiagram_ACA.pdf) |
| **UML Behavioral Diagrams** | Use Case (`«include»`/`«extend»`), Sequence, Collaboration & 4-Lane Swimlane Activity | [Use Case](docs/Diagrams/UseCaseDiagram_ACA/UseCaseDiagram_ACA.pdf) • [Sequence](docs/Diagrams/SequenceDiagram_ACA/SequenceDiagram_ACA.pdf) • [Collaboration](docs/Diagrams/CollaborationDiagram_ACA/CollaborationDiagram_ACA.pdf) • [Swimlane](docs/Diagrams/ACA_Swimlane/ACA_Swimlane.pdf) |
| **UML Structural & Chen ER** | Class Diagram, Physical Deployment Topology & Chen Entity-Relationship Schema | [Class](docs/Diagrams/Class_Diagram_ACA/Class_Diagram_ACA.pdf) • [Deployment](docs/Diagrams/DeploymentDiagram_ACA/DeploymentDiagram_ACA.pdf) • [ER Schema](docs/Diagrams/ACA_ER_Diagram/ACA_ER_Diagram.pdf) |
| **Master Gantt Schedule** | 16-week (`Aug 03 – Nov 20, 2026`), 5-phase, 25-task balanced team schedule | [View Gantt PDF](docs/ACA_Gantt_Chart.pdf) |
| **Formal V&V Test Suite** | 15 verified test cases spanning Collector, Extractor, ML, Flask CSRF & Desktop Monitor | [View Test Cases PDF](docs/ACA_Test_Cases.pdf) |

---

## 🚀 Getting Started

### 1. Prerequisites
- **Python:** `3.10` or higher (tested on `3.12` and `3.14`)
- **Virtual Environment Tool:** `venv`
- **Modern Web Browser:** Chrome, Edge, Firefox, or Safari (supporting Web Crypto API & Web Locks)

---

### 2. Installation & Virtual Environment Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Anjalikumari990/ucs503_project.git
   cd ucs503_project
   ```

2. **Create and activate a Python virtual environment:**
   ```powershell
   # Windows (PowerShell)
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   # Linux / macOS
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r code/requirements.txt
   ```

---

### 3. Running the Continuous Authentication Applications

#### Option A: Native Windows Desktop Background App (Recommended)
Double-click **`run_local_monitor.bat`** or launch from terminal:
```cmd
venv\Scripts\pythonw.exe code\desktop_app.py
```
1. Choose **Train My Typing Profile** to work naturally across any Windows application while capturing your personal baseline, or choose **Start Verifying** to monitor immediately using the saved model.
2. When typing deviates (`VERIFY` or `REJECT`), native Windows Toast notifications and topmost mismatch popups alert automatically.

#### Option B: Flask Web SOC Dashboard
Start the local Flask server:
```bash
python code/main.py
```

Open your browser and navigate to:  
👉 **`http://127.0.0.1:5000`**

* **Demo Username:** `anjali`
* **Demo Password:** `password123`

---

### 4. Running the Automated Test Suite

Verify that all biometric feature extraction algorithms, ML model pipelines, and API endpoints are functioning with 100% pass rate:
```bash
python -m unittest discover -s code/tests -v
```

---

### 5. Demonstrating the 3 Core Scenarios

1. **🔁 Scenario 1: Recorded Session Replay (Accelerated Playback)**
   - Click **"Replay recorded session"**.
   - The dashboard plays pre-recorded 10-second windows at 1-second intervals.
   - Observe the trust score gauge transition across `TRUSTED`, `VERIFY`, and `REJECT` bands based on real biometric data, while the final idle window maintains the score without penalty.
2. **⌨️ Scenario 2: Live Continuous Keyboard Monitoring**
   - Click **"Start keyboard monitoring"** and type naturally in the monitored text area.
   - Every 10 seconds, the browser hashes keystrokes via HMAC-SHA256 and streams them to `/api/window`.
   - The dashboard updates typing cadence, dwell time, flight time, and real-time trust score.
3. **🚨 Scenario 3: Imposter Attack Simulation**
   - Have a second person type in the live monitoring box, or intentionally alter your typing rhythm (e.g. erratic cadence or exaggerated flight delays).
   - The Isolation Forest detects the statistical anomaly; the trust gauge drops below 40%, triggering the `LOCK_SESSION` security recommendation.

---

### 6. Serving Documentation Locally (MkDocs)

To preview the academic documentation site with TIET branding and interactive navigation:

**Windows (PowerShell):**
```powershell
# 1. Activate your virtual environment
.\venv\Scripts\Activate.ps1

# 2. Run the local docs server
mkdocs serve
```

**Linux / macOS:**
```bash
source venv/bin/activate
make docs
# or: mkdocs serve
```

Access the live documentation in your browser at: **[http://localhost:8000](http://localhost:8000)**

---

## 👥 Authors & Team Information

This project is developed as part of **UCS503P: Software Engineering Project** at **Thapar Institute of Engineering and Technology (TIET), Patiala** under the guidance and supervision of **Prof. Asif** (Dr. Jeelani Asif).

| Name | Roll Number | Email | Role & Contribution |
| :--- | :--- | :--- | :--- |
| **Yatharth Kansal** | `1024030456` | [`ykansal_be24@thapar.edu`](mailto:ykansal_be24@thapar.edu) | **Project Lead** — ML Pipeline, Desktop Monitor GUI, Trust Scoring & Design Models |
| **Anjali Kumari** | `1024030457` | [`akumari_be24@thapar.edu`](mailto:akumari_be24@thapar.edu) | Frontend SOC Dashboard, Flask CSRF API, Profile Retraining UX & GitHub Pages |
| **Ridhi Batra** | `1024030464` | [`rbatra_be24@thapar.edu`](mailto:rbatra_be24@thapar.edu) | Test Automation, UML/DFD Modeling, Master Gantt & V&V Documentation |

---

<p align="center">
  <b>Adaptive Continuous Authentication (ACA)</b> • Keystroke Behavioral Biometrics • Academic Year 2026-27
</p>
