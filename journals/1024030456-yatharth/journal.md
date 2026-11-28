# Engineering Work Journal — Yatharth Kansal

**Student Name:** Yatharth Kansal  
**Roll Number:** `1024030456`  
**Role:** Project Lead — Machine Learning Pipeline, Biometric Feature Engineering & Desktop Monitor Lead  
**Project:** Adaptive Continuous Authentication (ACA)  
**Supervisor:** Prof. Asif (Dr. Jeelani Asif)  
**Course:** UCS503P: Software Engineering Project, TIET Patiala  
**Schedule Reference:** 16-Week Lifecycle (`Aug 03 – Nov 20, 2026`) • Assigned Tasks: **9 / 25**

> [!TIP]
> **Planning & Verification Suite:** [`ACA_Gantt_Chart.pdf`](../../docs/ACA_Gantt_Chart.pdf) • [`ACA_Test_Cases.pdf`](../../docs/ACA_Test_Cases.pdf) • [`Diagrams/`](../../docs/Diagrams/)

---

## Phase-Wise Engineering Logs (Aligned with Master Gantt Schedule)

### Phase 1: Inception & Proposal Setup (`Weeks W1–W2`)
* **Task (`07-Aug-26` – `13-Aug-26`, `7d`):** *System Architecture & Behavioral Biometrics Spec*
  * **Implementation & Context:** Defined the end-to-end Zero-Trust continuous authentication pipeline integrating OS/browser keystroke capture, client-side cryptographic hashing, sliding window aggregation, and unsupervised anomaly scoring.
  * **Architecture Contracts:** Locked the 5-feature behavioral schema (`characters_per_second`, `mean_hold_ms`, `std_hold_ms`, `mean_flight_ms`, `pause_count`) and non-plaintext privacy boundaries.

---

### Phase 2: System Modeling & Technical Design (`Weeks W4–W5`)
* **Task (`28-Aug-26` – `02-Sep-26`, `6d`):** *Sequence, Collaboration & Chen ER Schema Design*
  * **Design Work:** Authored time-ordered UML Sequence and hierarchically numbered UML Collaboration diagrams (`1`, `2`, `2.1`, `3`, `3.1–3.3`, `4`, `4.1`) covering keystroke capture through mismatch alert delivery, plus the Chen ER schema (`USER`, `SESSION`, `BEHAVIOR_WINDOW`, `ML_MODEL`, `AUTH_EVALUATION`).
* **Task (`02-Sep-26` – `06-Sep-26`, `5d`):** *Deployment Topology & Master Gantt Tracking*
  * **Topology & Scheduling:** Modeled physical/execution nodes (`Client Laptop`, `Flask + Scikit-Learn Server`, `Local Storage Node`) in the UML Deployment diagram and coordinated the 5-phase 16-week Work Breakdown Structure across the 3-member team.

---

### Phase 3: Collector, Feature & Flask Core (`Weeks W6–W8`)
* **Task (`07-Sep-26` – `18-Sep-26`, `12d`):** *Native Keystroke Logger & Rollover Timer (`pynput`)*
  * **Implementation:** Engineered [`code/collectors/keyboard_logger.py`](../code/collectors/keyboard_logger.py) with `time.perf_counter()` monotonic microsecond precision and local 32-byte HMAC-SHA256 key pseudonymization (`key_hash_secret.bin`).
  * **Verification:** Recorded clean baseline sessions (`U01/S01`, `U01/S02`) verifying monotonically increasing timestamps and zero raw character leakage.
* **Task (`12-Sep-26` – `25-Sep-26`, `14d`):** *Hold, Flight & 10s Window Feature Pipeline*
  * **Biometric Mathematics:** Implemented dwell ($T_{\text{hold}} = t_{\text{release}} - t_{\text{press}}$) and character flight ($T_{\text{flight}} = t_{\text{press}}(k_{n+1}) - t_{\text{release}}(k_n)$) calculations with n-key rollover handling in [`code/src/features/keystroke_features.py`](../code/src/features/keystroke_features.py).
  * **Activity Gating:** Added 10,000 ms non-overlapping slicing with the `is_active = character_count >= 5` threshold to prevent idle reading pauses from skewing behavioral statistics.

---

### Phase 4: ML Modeling, Scoring & Desktop Agent (`Weeks W10–W12`)
* **Task (`05-Oct-26` – `14-Oct-26`, `10d`):** *Isolation Forest Pipeline (`SimpleImputer` + `StandardScaler`)*
  * **Pipeline Construction:** Built [`code/src/models/train_model.py`](../code/src/models/train_model.py) and [`code/src/models/predict.py`](../code/src/models/predict.py) encapsulating median imputation, z-score standardization, and `IsolationForest(n_estimators=100, contamination='auto', random_state=42)` saved to `code/models/anomaly_model.pkl`.
* **Task (`09-Oct-26` – `18-Oct-26`, `10d`):** *Trust Score Calibration & 3-Tier Policy Engine*
  * **Scoring & Thresholds:** Derived linear score interpolation over $[-0.10, +0.10] \to [0, 100\%]$ in [`trust_score.py`](../code/src/scoring/trust_score.py) and built [`decision.py`](../code/src/authentication/decision.py) / [`engine.py`](../code/src/authentication/engine.py) implementing `TRUSTED` ($\ge 70\% \to \texttt{ALLOW}$), `VERIFY` ($40\text{--}69\% \to \texttt{PROMPT\_REAUTH}$), and `REJECT` ($<40\% \to \texttt{LOCK\_SESSION}$).
* **Task (`16-Oct-26` – `24-Oct-26`, `9d`):** *Local Desktop Monitor GUI & Toast Notifications*
  * **Standalone Laptop App:** Engineered [`code/desktop_monitor.py`](../code/desktop_monitor.py), [`code/desktop_app.py`](../code/desktop_app.py), and [`run_local_monitor.bat`](../run_local_monitor.bat) with lazy ML preloading (`0.25s` UI startup), background 10s global keystroke monitoring, native Windows Toast notifications + topmost popup alerts with a 15s cooldown, and isolated desktop enrollment storage (`desktop_profile_windows.csv`).

---

### Phase 5: Testing, Documentation & Final Delivery (`Weeks W14–W15`)
* **Task (`03-Nov-26` – `13-Nov-26`, `11d`):** *Desktop Monitor Alerts & Latency Benchmarking*
  * **Test & Benchmark Results:** Authored [`code/tests/test_desktop_monitor.py`](../code/tests/test_desktop_monitor.py) validating idle hold behavior, `VERIFY` toast-only notifications, `REJECT` critical toast + popup cooldown suppression, and background `ProfileTrainer` retraining. Verified 16/16 tests passing in `~1.0s` with `<0.88 ms` model inference latency and `38.4 MB` RSS footprint.

---

## Owned Code & Architecture Deliverables
- **Collectors & Desktop Monitor:** [`code/collectors/keyboard_logger.py`](../code/collectors/keyboard_logger.py), [`code/desktop_monitor.py`](../code/desktop_monitor.py), [`code/desktop_app.py`](../code/desktop_app.py), [`run_local_monitor.bat`](../run_local_monitor.bat)
- **Feature & ML Pipeline:** [`code/src/features/keystroke_features.py`](../code/src/features/keystroke_features.py), [`code/src/models/train_model.py`](../code/src/models/train_model.py), [`code/src/models/predict.py`](../code/src/models/predict.py)
- **Scoring, Engine & Tests:** [`code/src/scoring/trust_score.py`](../code/src/scoring/trust_score.py), [`code/src/authentication/decision.py`](../code/src/authentication/decision.py), [`code/src/authentication/engine.py`](../code/src/authentication/engine.py), [`code/tests/test_desktop_monitor.py`](../code/tests/test_desktop_monitor.py)
- **Design Models:** [`SequenceDiagram_ACA.pdf`](../../docs/Diagrams/SequenceDiagram_ACA/SequenceDiagram_ACA.pdf), [`CollaborationDiagram_ACA.pdf`](../../docs/Diagrams/CollaborationDiagram_ACA/CollaborationDiagram_ACA.pdf), [`DeploymentDiagram_ACA.pdf`](../../docs/Diagrams/DeploymentDiagram_ACA/DeploymentDiagram_ACA.pdf), [`ACA_ER_Diagram.pdf`](../../docs/Diagrams/ACA_ER_Diagram/ACA_ER_Diagram.pdf)
