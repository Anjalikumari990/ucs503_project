# Engineering Work Journal — Anjali Kumari

**Student Name:** Anjali Kumari  
**Roll Number:** `1024030457`  
**Role:** Frontend SOC Dashboard, Flask REST API Gateway & Web Crypto Capture Lead  
**Project:** Adaptive Continuous Authentication (ACA)  
**Supervisor:** Prof. Asif (Dr. Jeelani Asif)  
**Course:** UCS503P: Software Engineering Project, TIET Patiala  
**Schedule Reference:** 16-Week Lifecycle (`Aug 03 – Nov 20, 2026`) • Assigned Tasks: **8 / 25**

> [!TIP]
> **Planning & Verification Suite:** [`ACA_Gantt_Chart.pdf`](../../docs/ACA_Gantt_Chart.pdf) • [`ACA_Test_Cases.pdf`](../../docs/ACA_Test_Cases.pdf) • [`Diagrams/`](../../docs/Diagrams/)

---

## Phase-Wise Engineering Logs (Aligned with Master Gantt Schedule)

### Phase 1: Inception & Proposal Setup (`Weeks W2–W3`)
* **Task (`10-Aug-26` – `15-Aug-26`, `6d`):** *Git Repository Setup & CI/CD GitHub Pages Site*
  * **Repository Engineering:** Configured both the collaborative course repository (`Anjalikumari990/ucs503_project`) and clean standalone technical repository (`yuv2206/adaptive-continuous-authentication`), plus MkDocs Material documentation builds and GitHub Pages publishing workflows.
* **Task (`18-Aug-26` – `23-Aug-26`, `6d`):** *Formal Project Proposal & Scope Documentation*
  * **Scope Deliverables:** Defined functional and UI scope boundaries covering web portal continuous monitoring, benchmark dataset replay, and dual-mode browser/desktop collection.

---

### Phase 2: System Modeling & Technical Design (`Weeks W4–W5`)
* **Task (`30-Aug-26` – `04-Sep-26`, `6d`):** *HMAC-SHA256 Key Privacy & Storage Architecture*
  * **Privacy-by-Design Architecture:** Designed client-side browser cryptographic signing parity matching the native collector so plaintext key characters never cross HTTP boundaries, and structured storage paths across `key_hash_secret.bin`, `keyboard_window_features.csv`, and `anomaly_model.pkl`.

---

### Phase 3: Collector, Feature & Flask Core (`Weeks W6–W9`)
* **Task (`09-Sep-26` – `28-Sep-26`, `20d`):** *Web Dashboard UI & Browser Web Crypto Collector*
  * **In-Browser Telemetry:** Engineered [`code/static/dashboard.js`](../code/static/dashboard.js) using `window.crypto.subtle` for client-side HMAC-SHA256 key hashing ($0.08\text{ ms}$ per key), `performance.now()` sub-millisecond timing, `navigator.locks` Web Locks for single-tab coordination, and `visibilitychange` idle suspension.
* **Task (`14-Sep-26` – `24-Sep-26`, `11d`):** *Flask Auth Session, CSRF & `RLock` API Gateway*
  * **Backend Security:** Implemented [`code/main.py`](../code/main.py) and [`code/auth.py`](../code/auth.py) with `threading.RLock()` session state isolation (capped at 128 sessions / 1-hour expiry), `HttpOnly` + `SameSite=Strict` cookies, strict JSON payload validation (`validate_events`), 512 KB request caps, and constant-time `X-CSRF-Token` verification.

---

### Phase 4: ML Modeling, Scoring & Desktop Agent (`Weeks W11–W12`)
* **Task (`12-Oct-26` – `22-Oct-26`, `11d`):** *Interactive Live Gauges & Lockout UI Workflow*
  * **SOC Visualization:** Built [`code/templates/dashboard.html`](../code/templates/dashboard.html), [`code/templates/login.html`](../code/templates/login.html), and [`code/static/style.css`](../code/static/style.css) featuring inline SVG radial trust gauges, a 40-window score history chart, telemetry metric cards, Replay Mode controls, and modal session lockout overlays.
* **Task (`18-Oct-26` – `25-Oct-26`, `8d`):** *Background Profile Enrollment & Model Retraining*
  * **Self-Enrollment Flow:** Designed the startup mode-selection and background enrollment UX in [`code/desktop_app.py`](../code/desktop_app.py) (`Train My Typing Profile` vs `Start Verifying`), enabling normal laptop typing in any app while collecting active 10s windows to retrain and hot-reload the model.

---

### Phase 5: Testing, Documentation & Final Delivery (`Weeks W13–W14`)
* **Task (`30-Oct-26` – `08-Nov-26`, `10d`):** *Dashboard CSRF, Replay & Failure Integration Tests*
  * **Integration Verification:** Authored and verified [`code/tests/test_dashboard.py`](../code/tests/test_dashboard.py) validating anonymous `401/302` blocks, missing CSRF `403` enforcement, 7-window `replay` parity with `AuthenticationEngine`, multi-client session isolation, malformed payload `400` responses, and explicit HTTP `503` behavior on engine errors.

---

## Owned Code & Web Deliverables
- **Web Server & Auth:** [`code/main.py`](../code/main.py), [`code/auth.py`](../code/auth.py), [`code/engine_adapter.py`](../code/engine_adapter.py)
- **Browser Capture & SOC UI:** [`code/static/dashboard.js`](../code/static/dashboard.js), [`code/static/style.css`](../code/static/style.css), [`code/templates/dashboard.html`](../code/templates/dashboard.html), [`code/templates/login.html`](../code/templates/login.html)
- **Desktop Enrollment UI & Tests:** [`code/desktop_app.py`](../code/desktop_app.py), [`code/tests/test_dashboard.py`](../code/tests/test_dashboard.py)
