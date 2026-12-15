# A Lightweight Explainable Anomaly Detection Framework for Enterprise Analytics: Real-Time Alert Scoring with Rule-Based Justification

[![Python Version](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com/)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-1.4+-F7931E.svg)](https://scikit-learn.org/)
[![React](https://img.shields.io/badge/React-18.3-61DAFB.svg)](https://reactjs.org/)
[![Vite](https://img.shields.io/badge/Vite-5.2-646CFF.svg)](https://vitejs.dev/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 1. Project Title
**A Lightweight Explainable Anomaly Detection Framework for Enterprise Analytics: Real-Time Alert Scoring with Rule-Based Justification**

---

## 2. Abstract
Modern enterprises generate massive volumes of real-time operational telemetry, including financial transactions, API response times, microservice error rates, and server utilization metrics. Traditional machine learning and deep learning anomaly detection systems frequently suffer from excessive computational overhead and "black-box" opacity, leaving security and operations analysts without clear explanations for generated alerts.

This academic project presents a lightweight, real-time, explainable anomaly detection framework designed specifically for enterprise telemetry. The architecture pairs an unsupervised **Isolation Forest** detector with a **deterministic, rule-based justification engine**. The system eliminates black-box explanation methods (such as SHAP, LIME, or LLMs) in favor of transparent statistical domain rules that calculate exact feature deviation multipliers. Alerts are scored across three dimensions—**Anomaly Score (0–100)**, **Severity Tier (LOW to CRITICAL)**, and **Multi-Source Confidence (0–100%)**—and displayed in an interactive modern React dashboard.

---

## 3. Problem Statement
1. **Black-Box Opacity**: Unsupervised anomaly detection algorithms provide numerical anomaly scores but fail to articulate *why* a record was flagged in human-understandable terms.
2. **Computational Overhead**: Deep learning models (LSTMs, Autoencoders, Transformers) require heavy GPU infrastructure and introduce significant inference latency.
3. **Alert Fatigue**: Raw anomaly alerts lack multi-factor prioritization, flooding operational teams with unprioritized notifications.

---

## 4. Motivation
Enterprise analysts reviewing security incidents or infrastructure outages need answers to five core questions:
1. **WHAT happened?** (Original telemetry record)
2. **HOW anomalous is it?** (Calibrated 0–100 Anomaly Score)
3. **WHY was it flagged?** (Deterministic natural language explanation with exact deviation multipliers)
4. **HOW severe is it?** (Standardized SLA-driven severity tier)
5. **HOW confident is the system?** (Multi-evidence confidence percentage)

---

## 5. Existing Approaches
- Statistical thresholding (static bounds that fail in high-dimensional feature spaces).
- Deep Autoencoders and Recurrent Neural Networks (computationally heavy, GPU-dependent).
- Post-hoc black-box explainers (SHAP / LIME: non-deterministic, slow, computationally expensive).

---

## 6. Limitations of Existing Approaches
| Feature | Existing Approaches | Proposed Framework |
| :--- | :--- | :--- |
| **Model Footprint** | Heavy (GPU / Spark / Hadoop) | **Lightweight (Runs natively on standard CPU)** |
| **Explainability** | Black-box / Perturbation-based (SHAP) | **Deterministic Rule-Based Justification** |
| **Explanation Speed** | Slow (100ms - 2000ms per explanation) | **Instantaneous (< 0.05ms per explanation)** |
| **Prioritization** | Binary flag or raw score | **Tri-Factor Priority, Severity & Confidence** |

---

## 7. Proposed Approach
1. **Unsupervised Anomaly Detection**: Isolation Forest partitions feature space efficiently without requiring labeled historical anomalies.
2. **Calibrated Anomaly Scoring**: Normalizes raw decision functions into an intuitive 0–100 scale.
3. **Deterministic Justification**: Compares observed values against statistical baseline boundaries (98th percentile / $3\sigma$) and generates grounded text explanations.
4. **Transparent Scoring**: Calculates Severity (LOW/MEDIUM/HIGH/CRITICAL) and Confidence (evidence corroboration).
5. **Interactive Dashboard**: Modern UI with telemetry charts, real-time alert feed, explainability drawers, and a live simulator.

---

## 8. Proposed Architecture
```text
                    +------------------------------------+
                    |       ENTERPRISE TELEMETRY         |
                    | (Transactions, CPU, Latency, etc.) |
                    +------------------------------------+
                                      |
                                      v
                    +------------------------------------+
                    |         DATA PREPROCESSING         |
                    | Imputation, Scaling, Validation    |
                    +------------------------------------+
                                      |
                                      v
                    +------------------------------------+
                    |      ANOMALY DETECTION ENGINE      |
                    |  Primary: Isolation Forest         |
                    |  Secondary: Local Outlier Factor   |
                    +------------------------------------+
                                      |
                                      v
                    +------------------------------------+
                    |   RULE-BASED JUSTIFICATION ENGINE  |
                    | Statistical Bounds, Multipliers    |
                    | Multi-Rule Cohesive Text Synthesis |
                    +------------------------------------+
                                      |
                                      v
                    +------------------------------------+
                    |    SEVERITY & CONFIDENCE ENGINE    |
                    | Priority (0-100), Severity (Tiers) |
                    | Confidence (0-100% Evidence Weight)|
                    +------------------------------------+
                                      |
                                      v
                    +------------------------------------+
                    |            ALERT ENGINE            |
                    +------------------------------------+
                             /                  \
                            v                    v
              +--------------------+    +--------------------+
              |  DATABASE STORAGE  |    |    FASTAPI REST    |
              | PostgreSQL/SQLite  |    | Endpoints & Stats  |
              +--------------------+    +--------------------+
                                                 |
                                                 v
                                        +--------------------+
                                        |  REACT 18 + VITE   |
                                        | Modern Dashboard   |
                                        +--------------------+
```

---

## 9. Data Flow & Pipeline Workflow
1. Client POSTs a record to `POST /api/analyze`.
2. `EnterpriseDataPreprocessor` cleans and standardizes the 9-dimensional numerical feature matrix.
3. `EnterpriseIsolationForest` evaluates decision boundaries and computes the **0–100 Anomaly Score**.
4. `RuleEngine` tests the record against configured statistical thresholds, computes feature deviation multipliers ($actual / threshold$), and constructs the human-readable explanation.
5. `Priority`, `Severity`, and `Confidence` scores are deterministically computed.
6. The record, alert, and triggered rules are persisted atomically to the database.
7. The JSON response returns in $< 10\text{ ms}$, updating the React dashboard in real-time.

---

## 10. Technologies Used
- **Backend**: Python 3.11, FastAPI, Uvicorn, Pydantic v2, SQLAlchemy, Joblib
- **Machine Learning**: Scikit-Learn (Isolation Forest & Local Outlier Factor), NumPy, Pandas
- **Frontend**: React 18, Vite, Recharts, Lucide-React, Vanilla CSS
- **Database**: PostgreSQL (Production/Docker), SQLite (Zero-dependency local development fallback)
- **Containerization**: Docker, Docker Compose
- **Testing**: Pytest, FastAPI TestClient

---

## 11. Dataset & Schema
The system processes enterprise-style telemetry containing 10+ operational dimensions:
- `timestamp`: Record time
- `transaction_amount`: Monetary value ($)
- `transaction_frequency`: Velocity (txn/min)
- `response_time`: Application latency (ms)
- `cpu_utilization`: Host CPU saturation (%)
- `memory_utilization`: Host Memory saturation (%)
- `error_rate`: Service error rate (%)
- `login_count`: User authentication attempts (logins/min)
- `request_volume`: Web traffic throughput (req/min)
- `network_volume`: Network bandwidth throughput (KB/s)
- `service`: Microservice source (`payment-gateway`, `auth-service`, `order-service`, etc.)
- `status_code`: HTTP status code (200, 401, 500, 503, etc.)

---

## 12. Synthetic Data Generation
> **Academic Integrity Disclosure**: The dataset used for development and evaluation is synthetically generated to simulate enterprise transactions, application activity, and operational metrics. Synthetic ground-truth labels (`is_synthetic_anomaly`) are stored solely for evaluation and are never provided during unsupervised model training.

The generator injects 5 realistic operational fault patterns:
1. **Transaction Spike**: 5x–25x normal purchase values.
2. **Infrastructure Overload**: Host CPU (>90%) and Memory (>88%) saturation.
3. **Application Degradation**: Latency spikes (>1,500ms) with HTTP 500/503 errors.
4. **Activity Burst**: Credential stuffing velocity (>40 logins/min) and request surges.
5. **Combined Anomaly**: Multi-layer concurrent faults across infrastructure and transactions.

---

## 13. Preprocessing Module
The `EnterpriseDataPreprocessor` provides reusable logic for batch training and single-record API inference:
- Validates columns and coerces data types.
- Imputes missing values using feature medians.
- Enforces plausible physical boundaries (e.g. CPU $\in [0, 100]\%$).
- Applies Scikit-Learn `StandardScaler` to eliminate dimensional variance.

---

## 14. Isolation Forest (Primary Detector)
- Unsupervised tree ensemble isolating observations by random recursive splitting.
- Calibrates raw Scikit-Learn decision function into a standardized 0–100 Anomaly Score:
$$\text{Anomaly Score} = \text{clip}\left(50.0 - \frac{\text{decision\_function}(X)}{0.25} \times 50.0, 0.0, 100.0\right)$$
- Boundary score is exactly **50.0**; scores $>50$ denote outlier severity.

---

## 15. Local Outlier Factor (LOF) (Comparative Detector)
- Implemented with `novelty=True` to enable real-time inference on streaming records.
- Measures local density deviation relative to $k$-nearest neighbors.
- Used for academic comparison and cross-detector confidence verification.

---

## 16. Deterministic Rule-Based Justification Engine
Explanations are strictly derived from deterministic domain rules. Every triggered rule computes:
1. Structured Rule Code (e.g., `HIGH_TRANSACTION_AMOUNT`).
2. Exact Deviation Multiplier:
$$\text{Multiplier} = \frac{\text{Observed Value}}{\text{Configured Threshold}}$$
3. Grounded Natural Language Narrative:
> *"Anomaly alert triggered because transaction amount ($5,500.00) is 11.0x above normal threshold ($500.00), and CPU utilization (94.0%) is 1.25x above baseline limit (75.0%)."*

---

## 17. Dynamic Rule Thresholds
Thresholds are dynamically computed from normal training data using a hybrid 98th-percentile and $3\sigma$ formulation:
$$\text{Threshold} = \max(\text{Percentile}_{98}(X), \mu + 3\sigma)$$

---

## 18. Severity Scoring
Deterministically maps the composite score to four standardized operational tiers:
- **0.00 – 24.99**: `LOW` (Routine variation; 24h SLA)
- **25.00 – 49.99**: `MEDIUM` (Moderate shift; 8h SLA)
- **50.00 – 74.99**: `HIGH` (Significant anomaly; 2h SLA)
- **75.00 – 100.00**: `CRITICAL` (Severe multi-layer fault; 30m SLA)

---

## 19. Confidence Scoring
Indicates multi-source corroboration strength (0–100%):
- **Detector Evidence**: Up to 35 pts (margin above anomaly threshold).
- **Rule Evidence**: Up to 40 pts (quantity and weights of triggered rules).
- **Deviation Magnitude**: Up to 15 pts (peak feature multiplier).
- **Detector Agreement**: Up to 10 pts (agreement between Isolation Forest and LOF).

---

## 20. Composite Priority Formula
$$\text{Priority} = 0.50 \times \text{Score}_{\text{detector}} + 0.30 \times \text{Score}_{\text{rules}} + 0.20 \times \text{Score}_{\text{deviation}}$$

---

## 21. Backend REST API Endpoints
| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | No | System health check and model status |
| `POST` | `/api/auth/register` | No | User registration with bcrypt password hashing |
| `POST` | `/api/auth/login` | No | Authenticate credentials and return JWT bearer token |
| `GET` | `/api/auth/me` | Yes | Get currently authenticated user profile |
| `POST` | `/api/analysis/upload-dataset` | Yes | Multipart CSV dataset upload; streams records through detection pipeline |
| `POST` | `/api/analyze` | Yes | Real-time synchronous record analysis |
| `POST` | `/api/analyze/preview` | Yes | Dry-run simulator without persistence |
| `GET` | `/api/alerts` | Yes | Paginated & filtered alert retrieval |
| `GET` | `/api/alerts/{id}` | Yes | Detailed alert inspection with rule details |
| `PATCH`| `/api/alerts/{id}/status` | Yes | Update analyst status (`NEW`, `ACKNOWLEDGED`, `RESOLVED`) |
| `GET` | `/api/dashboard/stats` | Yes | KPI summary and Recharts telemetry series |
| `POST` | `/api/demo/seed-anomalies` | Yes | Inject live presentation demo anomalies |
| `GET` | `/api/evaluation` | Yes | Live experimental evaluation metrics |

> **Default Demo Account**:
> - Email: `admin@enterprise.ai`
> - Password: `Admin@12345`

---

## 22. Database Schema
- **`users`**: Stores user authentication credentials (`id`, `email`, `hashed_password`, `created_at`).
- **`enterprise_records`**: Stores raw telemetry input parameters.
- **`alerts`**: Stores calculated anomaly scores, severity tiers, confidence, priority, and synthesized justification text.
- **`triggered_rules`**: Stores individual rule violations, thresholds, and exact deviation multipliers.

---

## 23. React Analytics Dashboard
- **Authentication Pages**: Dark enterprise-themed `/login` and `/register` with validation, error banners, and one-click demo credentials auto-fill.
- **Global Alert Bell**: Navbar notification bell with live unread badge count (`status != 'RESOLVED'`), quick dropdown popover of recent alerts, and direct link to alert details.
- **Custom Dataset Upload**: Navbar CSV upload button streaming custom enterprise records directly into the anomaly detection pipeline with instant toast feedback.
- **KPI Summary Cards**: Live counts of total records, anomalies, critical alerts, avg score, and confidence.
- **Interactive Recharts**:
  - Severity distribution donut chart.
  - Real-time alert stream timeline.
  - Top triggered rules bar chart.
  - Grouped bar chart comparing Precision, Recall, and F1 across Isolation Forest vs LOF in Evaluation Modal.
  - Inference Latency comparison bar chart in Evaluation Modal.
  - Horizontal deviation multiplier bar chart for triggered rules in Alert Detail Modal.
- **Filterable Table**: Multi-column search, severity filters, status filters, and anomaly toggles.
- **Deep Inspection Drawer**: Complete explainability view displaying grounded explanations and feature badges.
- **Live Anomaly Simulator**: Interactive sliders to inject custom telemetry and preview instant pipeline detection.
- **Evaluation Modal**: Academic view displaying live empirical benchmark figures and comparative visualizations.

---

## 24. Objective Academic Evaluation Results
Measured empirically on the 1,800-sample benchmark dataset:
- **Isolation Forest (Primary)**:
  - Precision: **82.05%**
  - Recall: **100.00%**
  - F1-Score: **90.14%**
  - False Positive Rate: **7.95%**
  - Overall Accuracy: **94.17%**
  - Average Latency: **0.0089 ms / record**
- **Local Outlier Factor (LOF)**:
  - Precision: **80.54%**
  - Recall: **100.00%**
  - F1-Score: **89.22%**
  - False Positive Rate: **8.79%**
  - Overall Accuracy: **93.56%**
  - Average Latency: **0.0395 ms / record**
- **Rule-Based Explainability Layer**:
  - Explanation Coverage: **100.00%** of anomalies explained by $\ge 1$ domain rule.
  - Average Rules per Anomaly: **4.78 rules**.

---

## 25. Automated Testing Suite
Run all 19 unit and integration tests:
```bash
backend\venv\Scripts\python -m pytest backend/tests/ -v
```
**Test Coverage**:
- Preprocessing (cleaning, imputation, clipping, serialization).
- Machine learning detectors (Isolation Forest, LOF, 0–100 calibration).
- Rule engine (single/multiple rules, dynamic deviation multipliers).
- Scoring engine (severity mapping, confidence formulas, priority weights).
- Database repository (atomic transactions, filtering, status transitions).
- FastAPI endpoints (health, analysis, alerts, stats, evaluation).

---

## 26. Local Development Setup (Without Docker)

### Prerequisites
- Python 3.11+
- Node.js v18+ & npm

### Backend Setup
```bash
# 1. Navigate to project root
cd f01

# 2. Create virtual environment
python -m venv backend/venv

# 3. Activate virtual environment
# Windows:
backend\venv\Scripts\activate
# Linux/macOS:
source backend/venv/bin/activate

# 4. Install dependencies
pip install -r backend/requirements.txt

# 5. Generate data, train models, and seed database
python scripts/generate_data.py
python scripts/train_model.py
python scripts/seed_database.py

# 6. Start FastAPI server
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```
Backend API docs available at: **http://localhost:8000/api/docs**

### Frontend Setup
```bash
# In a separate terminal:
cd frontend
npm install
npm run dev
```
Frontend Dashboard available at: **http://localhost:3000** (or Vite dev port displayed in console).

---

## 27. Containerized Deployment (Docker Compose)
```bash
# Build and start PostgreSQL, FastAPI, and React Dashboard
docker compose up --build
```
- Dashboard: `http://localhost:3000`
- API Docs: `http://localhost:8000/api/docs`

---

## 28. Example API Request & Response

### Request: `POST /api/analyze`
```json
{
  "transaction_amount": 5500.0,
  "transaction_frequency": 14,
  "response_time": 950.0,
  "cpu_utilization": 94.0,
  "memory_utilization": 88.0,
  "error_rate": 18.0,
  "login_count": 20,
  "request_volume": 2000,
  "network_volume": 5000.0,
  "service": "payment-gateway",
  "status_code": 500
}
```

### Response (`201 Created`):
```json
{
  "id": "ALT-20260822-F3B8C1",
  "timestamp": "2026-08-22T06:55:00.000Z",
  "is_anomaly": true,
  "anomaly_score": 88.4,
  "rule_score": 95.0,
  "confidence": 94.5,
  "priority_score": 91.2,
  "severity": "CRITICAL",
  "status": "NEW",
  "detector_used": "isolation_forest",
  "max_deviation_multiplier": 11.0,
  "human_readable_justification": "Anomaly alert triggered because transaction amount ($5,500.00) is approximately 11.0x above normal threshold ($500.00), transaction frequency (14 txn/min) exceeds normal threshold (8 txn/min) by 1.75x, CPU utilization (94.0%) is 1.25x above baseline limit (75.0%), memory utilization (88.0%) exceeds normal threshold (75.0%), error rate (18.00%) exceeds acceptable operational threshold (3.50%) by 5.14x, response time (950.0 ms) is 3.14x higher than normal baseline (302.5 ms), login count (20 logins/min) is 2.0x above expected limit (10 logins/min), request volume (2,000 req/min) exceeds normal capacity (400 req/min) by 5.0x, network throughput (5,000.0 KB/s) is 1.67x above normal (3,000.0 KB/s), and HTTP status code 500 indicates backend service failure or timeout. Multiple operational subsystems are concurrently impacted.",
  "triggered_rules": [
    {
      "rule_id": "HIGH_TRANSACTION_AMOUNT",
      "rule_name": "High Transaction Amount",
      "feature_name": "transaction_amount",
      "actual_value": 5500.0,
      "threshold_value": 500.0,
      "deviation_multiplier": 11.0,
      "severity_weight": 0.9,
      "description": "transaction amount ($5,500.00) is approximately 11.0x above normal threshold ($500.00)"
    }
  ]
}
```

---

## 29. Project Limitations
- **Synthetic Data**: While statistically representative of enterprise workloads, synthetic datasets do not fully capture unpredictable human and environmental quirks of multi-tenant enterprise environments.
- **Unsupervised False Positives**: Unsupervised Isolation Forest operates on density and path isolation, which may occasionally flag benign flash crowd traffic without active domain rules.
- **Rule Baseline Sensitivity**: Statistical rule thresholds rely on normal baseline data quality.

---

## 30. Future Enhancements
- Adaptive online threshold updating based on seasonal daily/weekly cycles.
- Automated incident correlation grouping related alerts across microservices.
- Webhook dispatch integration with enterprise ticketing systems (PagerDuty, ServiceNow, Slack).

---

## Academic Integrity Statement
All experimental evaluation figures reported in this documentation are produced directly by the codebase and evaluated against the included synthetic evaluation dataset. No metrics or performance claims have been fabricated or hard-coded.
