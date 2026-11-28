# Consolidated Engineering Work Journals — UCS503P

**Project Title:** Adaptive Continuous Authentication (ACA)  
**Course:** UCS503P: Software Engineering Project  
**Department:** Computer Science and Engineering Department (CSED)  
**Institution:** Thapar Institute of Engineering and Technology (TIET), Patiala  
**Faculty Supervisor:** Prof. Asif (Dr. Jeelani Asif)  
**Evaluation Stage:** Final Delivery Milestone (16-Week Lifecycle: Aug 03 – Nov 20, 2026)  
**Repositories:** [github.com/yuv2206/adaptive-continuous-authentication](https://github.com/yuv2206/adaptive-continuous-authentication) | [github.com/Anjalikumari990/ucs503_project](https://github.com/Anjalikumari990/ucs503_project)  

---

## Executive Planning & Verification Artifacts
- **Master Gantt Schedule (16 Weeks, 25 Tasks):** [`docs/ACA_Gantt_Chart.pdf`](../docs/ACA_Gantt_Chart.pdf)
- **Verification & Validation Test Suite (15 Cases):** [`docs/ACA_Test_Cases.pdf`](../docs/ACA_Test_Cases.pdf)
- **System Architecture & UML/DFD/ER Diagrams (8 Folders):** [`docs/Diagrams/`](../docs/Diagrams/)
- **Executive Consolidated Journals (PDF):** [`Consolidated_Engineering_Journals.pdf`](Consolidated_Engineering_Journals.pdf)

---

## Team Roster & Balanced Ownership (25 Tasks Total)

| Student Name | Roll Number | Role & Core Module Ownership | Task Count | Weekly Journal Link |
| :--- | :--- | :--- | :---: | :--- |
| **Yatharth Kansal** | `1024030456` | **Project Lead** — ML Pipeline, Biometric Feature Engineering & Desktop Monitor Lead | 9 Tasks | [View Journal](1024030456-yatharth/journal.md) |
| **Anjali Kumari** | `1024030457` | Frontend SOC Dashboard, Flask REST API Gateway & Web Crypto Capture Lead | 8 Tasks | [View Journal](1024030457-anjali/journal.md) |
| **Ridhi Batra** | `1024030464` | Automated Testing Suite, UML/DFD System Modeling & V&V Documentation Lead | 8 Tasks | [View Journal](1024030464-ridhi/journal.md) |

---

## Summary of 5-Phase Project Execution (W1–W16)

### Phase 1: Inception & Proposal Setup (`Aug 03 – Aug 23, 2026` | `W1–W3`)
- **Ridhi (`03-Aug` – `19-Aug`):** Formulated the post-authentication Zero-Trust threat model and quantitative Capstone targets; designed the pitch and mid-stage presentation slide decks.
- **Yatharth (`07-Aug` – `13-Aug`):** Defined end-to-end keystroke biometrics system architecture, non-intrusive behavioral windowing, and privacy-preserving logging specs.
- **Anjali (`10-Aug` – `23-Aug`):** Initialized Git repositories and MkDocs/GitHub Pages documentation site; authored the formal project proposal and scope deliverables.

### Phase 2: System Modeling & Technical Design (`Aug 24 – Sep 06, 2026` | `W4–W5`)
- **Ridhi (`24-Aug` – `30-Aug`):** Produced formal UML Use Case, Swimlane Activity, and Class diagrams alongside 3-level Data Flow Diagrams (DFD Level 0 Context, Level 1, and balanced Level 2).
- **Yatharth (`28-Aug` – `06-Sep`):** Designed Sequence, Collaboration (Communication), and Chen ER schemas, plus physical Deployment topology and Master Gantt schedule tracking.
- **Anjali (`30-Aug` – `04-Sep`):** Designed the HMAC-SHA256 client-side key hashing and local secret/CSV/model storage architecture ensuring zero plaintext capture.

### Phase 3: Collector, Feature & Flask Core (`Sep 07 – Oct 04, 2026` | `W6–W9`)
- **Yatharth (`07-Sep` – `25-Sep`):** Built [`keyboard_logger.py`](../code/collectors/keyboard_logger.py) (`pynput`, `time.perf_counter()`, HMAC-SHA256) and [`keystroke_features.py`](../code/src/features/keystroke_features.py) extracting 10-second windows and 5 behavioral features (`is_active >= 5` chars).
- **Anjali (`09-Sep` – `28-Sep`):** Built [`main.py`](../code/main.py) and [`auth.py`](../code/auth.py) with `RLock()` session isolation and CSRF guards, plus [`dashboard.js`](../code/static/dashboard.js) with in-browser Web Crypto HMAC hashing and Web Locks synchronization.
- **Ridhi (`26-Sep` – `04-Oct`):** Integrated [`engine_adapter.py`](../code/engine_adapter.py) (`@lru_cache` model lookup and Inactive Window `HOLD` policy) and validated replay evaluation over benchmark sessions.

### Phase 4: ML Modeling, Scoring & Desktop Agent (`Oct 05 – Oct 25, 2026` | `W10–W12`)
- **Yatharth (`05-Oct` – `24-Oct`):** Implemented Scikit-Learn Pipeline (`SimpleImputer`, `StandardScaler`, `IsolationForest`) in [`train_model.py`](../code/src/models/train_model.py), calibrated 0–100% trust scoring (`TRUSTED`/`VERIFY`/`REJECT`), and built the local Tkinter Desktop Monitor (`desktop_app.py`, `desktop_monitor.py`) with Windows toast/popup mismatch notifications.
- **Anjali (`12-Oct` – `25-Oct`):** Delivered live SVG trust gauges, 40-window telemetry charts, and lockout workflows in [`dashboard.html`](../code/templates/dashboard.html), along with the startup mode-selection and background profile enrollment/retraining UI (`ProfileTrainer`).

### Phase 5: Testing, Documentation & Final Delivery (`Oct 26 – Nov 20, 2026` | `W13–W16`)
- **Ridhi (`26-Oct` – `20-Nov`):** Built security/privacy unit tests ([`test_collector.py`](../code/tests/test_collector.py)), consolidated engineering journals and the 15-case Verification & Validation PDF, and coordinated the final demo and repository delivery.
- **Anjali (`30-Oct` – `08-Nov`):** Authored Flask integration tests ([`test_dashboard.py`](../code/tests/test_dashboard.py)) verifying CSRF rejection, session isolation, replay parity, and explicit HTTP 503 failure behavior.
- **Yatharth (`03-Nov` – `13-Nov`):** Implemented automated desktop alert & trainer tests ([`test_desktop_monitor.py`](../code/tests/test_desktop_monitor.py)), achieving 16/16 passing tests in `~1.0s` with `<0.88 ms` model inference latency.
