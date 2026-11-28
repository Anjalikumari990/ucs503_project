![Tiet Logo](assets/tiet-logo.svg){ .tiet-logo }

**UCS503P: Software Engineering Project**  
**Thapar Institute of Engineering and Technology, Patiala**

# Adaptive Continuous Authentication & Account-Takeover Detection

**Supervised by**: Prof. Asif (Dr. Jeelani Asif)  
**Authors**:
- **Yatharth Kansal** (`1024030456`) `<ykansal_be24@thapar.edu>`
- **Anjali Kumari** (`1024030457`) `<akumari_be24@thapar.edu>`
- **Ridhi Batra** (`1024030464`) `<rbatra_be24@thapar.edu>`

---

## 📌 Executive Summary

Modern enterprise security is vulnerable to post-authentication compromises:
1. **Unattended workstation takeovers:** Physically accessible unlocked systems.
2. **Session hijacking:** Stolen active bearer tokens or cookies bypass login credentials.
3. **Static perimeter blindspots:** Lack of mid-session identity verification.

**Adaptive Continuous Authentication (ACA)** delivers a **Zero-Trust behavioral intelligence layer** that continuously monitors user keystroke dynamics (dwell time, flight duration, typing cadence, and hesitation frequencies) across 10-second sliding behavioral windows. 

ACA computes a dynamic **Trust Score (0–100%)** using an unsupervised **Isolation Forest** pipeline and executes automated policy responses: transparent access (`ALLOW`), step-up re-authentication (`PROMPT_REAUTH`), or immediate session restriction (`LOCK_SESSION`).

---

## 🏗️ Architectural Flow

```
[Keystroke Events] ──▶ [HMAC-SHA256 Anonymizer] ──▶ [10s Window Extractor]
                                                             │
                                                             ▼
[Security Dashboard] ◀── [Policy Engine] ◀── [Trust Scorer] ◀── [Isolation Forest]
```

### Privacy Guarantee
Actual alphanumeric keystroke content is **never recorded or transmitted**. Client-side HMAC-SHA256 pseudonymization ensures zero-plaintext persistence.

---

## 📊 Engineering Diagrams & Specifications

- **UML Class Diagram:** [View PDF](Diagrams/Class_Diagram_ACA/Class_Diagram_ACA.pdf)
- **UML Sequence Diagram:** [View PDF](Diagrams/SequenceDiagram_ACA/SequenceDiagram_ACA.pdf)
- **UML Collaboration Diagram:** [View PDF](Diagrams/CollaborationDiagram_ACA/CollaborationDiagram_ACA.pdf)
- **UML Deployment Diagram:** [View PDF](Diagrams/DeploymentDiagram_ACA/DeploymentDiagram_ACA.pdf)
- **UML Swimlane Activity Diagram:** [View PDF](Diagrams/ACA_Swimlane/ACA_Swimlane.pdf)
- **UML Use Case Diagram:** [View PDF](Diagrams/UseCaseDiagram_ACA/UseCaseDiagram_ACA.pdf)
- **Chen ER Schema Diagram:** [View PDF](Diagrams/ACA_ER_Diagram/ACA_ER_Diagram.pdf)
- **3-Level Data Flow Diagrams (DFD Level 0, 1, 2):** [View PDF](Diagrams/DataFlowDiagram_ACA/DataFlowDiagram_ACA.pdf)
- **Master Gantt Schedule (16 Weeks):** [View PDF](ACA_Gantt_Chart.pdf)
- **Verification & Validation Test Cases (15 Cases):** [View PDF](ACA_Test_Cases.pdf)

---

## 🚀 Quick Navigation

- [Project Repository on GitHub](https://github.com/Anjalikumari990/ucs503_project)
- **Team Journals:** [Yatharth Kansal](journals/1024030456-yatharth/journal.md) • [Anjali Kumari](journals/1024030457-anjali/journal.md) • [Ridhi Batra](journals/1024030464-ridhi/journal.md)
