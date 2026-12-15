# Implementation Plan: Lightweight Explainable Anomaly Detection Framework for Enterprise Analytics

An end-to-end academic & enterprise-ready framework featuring unsupervised ML anomaly detection (Isolation Forest & LOF), deterministic rule-based justification, multi-factor severity and confidence scoring, PostgreSQL/SQLAlchemy persistence, FastAPI backend, and a modern React Vite analytics dashboard.

## User Review Required

> [!IMPORTANT]
> - **Environment Note**: The host currently has **Python 3.11** (`py -3.11`) and **Node.js v24** / **npm 11.16**. Docker is not installed on the host OS.
> - **Database Compatibility**: The architecture is built with full **PostgreSQL** support (models, connection pools, Docker Compose), while gracefully supporting **SQLite fallback** (`sqlite:///./enterprise_anomaly.db`) so the entire system can run seamlessly out-of-the-box in both local development and containerized PostgreSQL setups.
> - **Academic Integrity**: Synthetic datasets clearly label synthetic ground-truth; all precision, recall, F1, and latency metrics are live-calculated without hardcoded values.

---

## 1. Workspace Status & File Inspection

- **Current Workspace**: `c:\Users\Siri A\Desktop\cw\f01_mp\f01` (Empty directory).
- **Reusable Assets**: None present initially; all code, scripts, configurations, models, tests, frontend, and documentation will be cleanly created from scratch.
- **Tools Available**: Python 3.11 (via `py -3.11`), Node.js v24.18.1, npm 11.16.0.

---

## 2. Proposed System Architecture

```text
               +-------------------------------------------------+
               |             ENTERPRISE DATA STREAM              |
               | (Transactions, System Metrics, Logs, User Auth) |
               +-------------------------------------------------+
                                        |
                                        v
               +-------------------------------------------------+
               |              DATA PREPROCESSING                 |
               |  Validation, Cleaning, Imputation, Scaling      |
               +-------------------------------------------------+
                                        |
                                        v
               +-------------------------------------------------+
               |            ANOMALY DETECTION ENGINE             |
               |  Primary: Isolation Forest | Secondary: LOF     |
               |  Outputs: Normalized Anomaly Score (0 - 100)    |
               +-------------------------------------------------+
                                        |
                                        v
               +-------------------------------------------------+
               |          RULE-BASED JUSTIFICATION ENGINE        |
               |  Deterministic Domain Rules & Percentile Bounds |
               |  Calculates Exact Multipliers (e.g. 3.2x normal)|
               |  Multi-Rule Synthesis -> Human-Readable Text    |
               +-------------------------------------------------+
                                        |
                                        v
               +-------------------------------------------------+
               |         SEVERITY & CONFIDENCE ENGINE            |
               |  Priority Score (0-100), Severity (LOW/CRIT)   |
               |  Confidence Score (0-100% via Evidence Weight)  |
               +-------------------------------------------------+
                                        |
                                        v
               +-------------------------------------------------+
               |                  ALERT ENGINE                   |
               +-------------------------------------------------+
                        /                               \
                       v                                 v
        +-----------------------------+   +------------------------------+
        |     DATABASE PERSISTENCE    |   |         FASTAPI API          |
        |  PostgreSQL / SQLAlchemy    |   | REST Endpoints, Metrics, Docs|
        +-----------------------------+   +------------------------------+
                                                         |
                                                         v
                                          +------------------------------+
                                          |     REACT VITE DASHBOARD     |
                                          | Real-time Alerts, Explain UI |
                                          | Live Simulator, Recharts     |
                                          +------------------------------+
```

---

## 3. Proposed Module Details

### A. Data Generation & Preprocessing (`backend/app/preprocessing/` & `scripts/`)
- `generate_data.py`: Creates realistic enterprise records across 10+ dimensions (`transaction_amount`, `transaction_frequency`, `response_time`, `cpu_utilization`, `memory_utilization`, `error_rate`, `login_count`, `request_volume`, `network_volume`, `service`, `status_code`). Injects 5 realistic anomaly profiles (Transaction spikes, Infrastructure stress, Application latency/errors, Credential bursts, Combined anomalies) and saves evaluation ground truth.
- `pipeline.py`: Reusable preprocessing class used in both batch training and single-record real-time API inference. Validates schema, handles outliers/missing values, applies robust feature scaling, and transforms timestamps.

### B. Anomaly Detection Engine (`backend/app/detection/`)
- `isolation_forest.py`: Primary detector. Calculates raw decision functions and maps them deterministically to a calibrated **0–100 Anomaly Score**.
- `lof.py`: Local Outlier Factor detector for comparative evaluation.
- `detector_factory.py`: Configurable switch between detectors (`isolation_forest` vs `lof`).

### C. Rule-Based Justification Engine (`backend/app/rules/`)
- `rule_config.py`: Statistical baseline configurations derived from normal data distributions (mean + k*std or 95th/99th percentiles) with custom business thresholds.
- `rule_engine.py`: Evaluates records against rules, computes deviation multipliers (e.g. "Transaction amount $4,850 is 3.5x higher than baseline $1,380"), and synthesizes multiple triggered rules into:
  1. Structured list of codes: `["HIGH_TRANSACTION_AMOUNT", "HIGH_CPU_UTILIZATION", "ELEVATED_ERROR_RATE"]`
  2. Human-readable narrative explanation explaining exact cause and magnitude.

### D. Scoring & Prioritization (`backend/app/scoring/`)
- `severity.py`: Transparent mapping (`0-24: LOW`, `25-49: MEDIUM`, `50-74: HIGH`, `75-100: CRITICAL`).
- `confidence.py`: Deterministic calculation weighting detector anomaly margin + rule violation count + deviation magnitude (0–100%).
- `priority.py`: Formula combining Detector Score (50%), Rule Severity (30%), and Max Feature Deviation (20%).

### E. Database Layer (`backend/app/database/`)
- SQLAlchemy models: `EnterpriseRecord`, `Alert`, `TriggeredRule`, `EvaluationMetric`.
- Automatic table creation, index optimization, and status workflows (`NEW`, `ACKNOWLEDGED`, `RESOLVED`).

### F. REST API (`backend/app/api/` & `main.py`)
- `POST /api/analyze`: Real-time synchronous analysis of incoming records with complete explainability output.
- `GET /api/alerts`: Filterable and paginated alert retrieval.
- `GET /api/alerts/{id}`: Detailed alert inspection with full rule breakdown and original input fields.
- `PATCH /api/alerts/{id}/status`: Analyst status updating.
- `GET /api/dashboard/stats`: Aggregated summary KPIs and time-series trend data.
- `GET /api/evaluation`: Live evaluation metrics (Precision, Recall, F1, FPR, latency) computed directly on the evaluation dataset.
- `POST /api/demo/seed`: On-demand demo alert generation for viva/presentations.

### G. Modern React Dashboard (`frontend/`)
- Built with React 18, Vite, Lucide-React, and Recharts.
- Sleek dark/light enterprise design with glassmorphism, KPI status cards, interactive severity distribution bar/pie charts, real-time alert feed with quick filters, full alert inspection drawer with explanation cards, and an interactive **Live Anomaly Simulator** to test custom inputs on the fly.

### H. Testing & Evaluation (`backend/tests/` & `scripts/`)
- Pytest suite covering preprocessing, detector scores, rule triggers, multi-rule explanations, confidence scoring, database persistence, and API integration.

---

## 4. Verification Plan

### Automated Tests
- Run `pytest backend/tests/ -v` to ensure 100% test pass rate across all components.

### End-to-End Workflow Verification
1. Run `python scripts/generate_data.py` to create synthetic training & evaluation data.
2. Run `python scripts/train_model.py` to train & serialize the Isolation Forest model.
3. Run `python scripts/seed_database.py` to seed sample alerts.
4. Launch FastAPI server (`uvicorn app.main:app`) and query `/api/health`, `/api/dashboard/stats`, and `/api/evaluation`.
5. Post deliberate multi-anomaly records to `POST /api/analyze` and verify score, rules, and human-readable justification.
6. Build and launch React frontend with `npm run dev` and test interactive UI, filters, chart rendering, status updates, and live analyzer.
