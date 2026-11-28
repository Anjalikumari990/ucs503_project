# Engineering Work Journal — Ridhi Batra

**Student Name:** Ridhi Batra  
**Roll Number:** `1024030464`  
**Role:** Automated Testing Suite, UML/DFD System Modeling & V&V Documentation Lead  
**Project:** Adaptive Continuous Authentication (ACA)  
**Supervisor:** Prof. Asif (Dr. Jeelani Asif)  
**Course:** UCS503P: Software Engineering Project, TIET Patiala  
**Schedule Reference:** 16-Week Lifecycle (`Aug 03 – Nov 20, 2026`) • Assigned Tasks: **8 / 25**

> [!TIP]
> **Planning & Verification Suite:** [`ACA_Gantt_Chart.pdf`](../../docs/ACA_Gantt_Chart.pdf) • [`ACA_Test_Cases.pdf`](../../docs/ACA_Test_Cases.pdf) • [`Diagrams/`](../../docs/Diagrams/)

---

## Phase-Wise Engineering Logs (Aligned with Master Gantt Schedule)

### Phase 1: Inception & Proposal Setup (`Weeks W1–W3`)
* **Task (`03-Aug-26` – `08-Aug-26`, `6d`):** *Problem Definition & Zero-Trust Threat Research*
  * **Threat Analysis:** Formulated the post-login threat model targeting workstation walk-away attacks, session hijacking, and automated script impersonation, establishing measurable targets (inference `< 1 ms`, API roundtrip `< 25 ms`, idle leniency).
* **Task (`14-Aug-26` – `19-Aug-26`, `6d`):** *Pitch Slide Deck & Mid-Stage Presentation Design*
  * **Communication:** Prepared the capstone project pitch and mid-evaluation slide decks summarizing Zero-Trust continuous verification methodology, feature selection, and live prototype metrics.

---

### Phase 2: System Modeling & Technical Design (`Week W4`)
* **Task (`24-Aug-26` – `29-Aug-26`, `6d`):** *UML Use Case, Swimlane & Class Diagram Modeling*
  * **Behavioral & Structural Modeling:** Created rule-compliant UML Use Case (`«include»`/`«extend»`), 4-lane Swimlane Activity (with guarded decisions, merges, and concurrent fork/join alerts), and 3-compartment UML Class diagrams (`01_use_case.png`, `02_class_diagram.png`, `06_swimlane_diagram.png`).
* **Task (`25-Aug-26` – `30-Aug-26`, `6d`):** *3-Level Data Flow Diagrams (DFD Level 0, 1, 2)*
  * **Functional Data Modeling:** Engineered balanced DFD Level 0 (Context), Level 1 (`1.0–5.0` processes + `D1–D4` parallel-line stores), and Level 2 decomposition of Process `5.0` (`5.1–5.4`), strictly satisfying boundary conservation and zero illegal direct connections.

---

### Phase 3: Collector, Feature & Flask Core (`Weeks W8–W9`)
* **Task (`26-Sep-26` – `04-Oct-26`, `9d`):** *Engine Adapter Integration & Replay Evaluation*
  * **Integration Validation:** Verified [`code/engine_adapter.py`](../code/engine_adapter.py) streaming alignment (`elapsed_ms` 10-second boundary markers), `@lru_cache` model lookup efficiency, Inactive Window `HOLD` carry-over behavior, and deterministic `replay` parity across recorded `U01` windows.

---

### Phase 5: Testing, Documentation & Final Delivery (`Weeks W13–W16`)
* **Task (`26-Oct-26` – `04-Nov-26`, `10d`):** *Collector Privacy & Security Unit Test Suite*
  * **Test Engineering:** Authored [`code/tests/test_collector.py`](../code/tests/test_collector.py) verifying working-directory independence, 32-byte HMAC secret persistence, non-plaintext 64-hex digests, overwrite protection on existing CSV sessions, and directory path-traversal rejection (`../outside`).
* **Task (`08-Nov-26` – `17-Nov-26`, `10d`):** *Consolidated Engineering Journals & V&V Report*
  * **V&V Suite & Journals:** Authored the formal 15-case Verification & Validation test matrix ([`ACA_Test_Cases.pdf`](../../docs/ACA_Test_Cases.pdf)) achieving **15/15 Passing (`100%`)**, and synthesized team engineering logs alongside final report documentation.
* **Task (`12-Nov-26` – `20-Nov-26`, `9d`):** *Final Evaluation Demo & GitHub Repo Delivery*
  * **Final Release Packaging:** Verified end-to-end demo readiness across both the Flask SOC Web Dashboard and the native Desktop Monitor app (`16/16` unit & integration tests passing in `~1.0s`), audited clean documentation links, and finalized GitHub deliverables.

---

## Owned Modeling, Testing & Documentation Deliverables
- **Automated Security Tests:** [`code/tests/test_collector.py`](../../code/tests/test_collector.py)
- **System Diagrams:** [`UseCaseDiagram_ACA.pdf`](../../docs/Diagrams/UseCaseDiagram_ACA/UseCaseDiagram_ACA.pdf), [`Class_Diagram_ACA.pdf`](../../docs/Diagrams/Class_Diagram_ACA/Class_Diagram_ACA.pdf), [`ACA_Swimlane.pdf`](../../docs/Diagrams/ACA_Swimlane/ACA_Swimlane.pdf), [`DataFlowDiagram_ACA.pdf`](../../docs/Diagrams/DataFlowDiagram_ACA/DataFlowDiagram_ACA.pdf)
- **Planning & V&V Docs:** [`docs/ACA_Gantt_Chart.pdf`](../../docs/ACA_Gantt_Chart.pdf), [`docs/ACA_Test_Cases.pdf`](../../docs/ACA_Test_Cases.pdf)
- **Academic Reports & Checklists:** `project-proposal/`, `project-report-prototype-stage/`, `project-report-final/`
