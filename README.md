<div align="center">
 
# 🛰️ LogSense-AI
 
### From noisy server logs to reviewed remediation plans
 
**Machine learning detects the incident. An LLM explains it using your runbooks. A human decides what happens next.**
 
![Python](https://img.shields.io/badge/Python-3.10--3.13-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?logo=scikitlearn&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-persistence-003B57?logo=sqlite)
![Accuracy](https://img.shields.io/badge/model_accuracy-90%25-29b765)
![Demo](https://img.shields.io/badge/demo_mode-no_API_key-7957e8)
  
</div>
 

 ![Overview dashboard](docs/overview.png)
## 💡 The Problem
Servers produce far more logs than an operator can read. LogSense-AI filters out normal events locally, sends only the errors for AI analysis, and keeps a person in control of every action.
 
## ✨ Features
 
| | Feature | What it does |
|---|---|---|
| 🧠 | **ML classification** | Sorts each log into 5 categories with a confidence score |
| 💸 | **Cost-aware batching** | Maximum 5 errors per LLM request; normal events are never sent |
| 📚 | **Runbook-grounded analysis** | The matching Markdown runbook goes with each error |
| 🎭 | **Demo and Live modes** | Offline mock LLM, or real models through OpenRouter |
| ✅ | **Human approval** | Nothing runs without confirmation, and only allowlisted handlers |
| 📊 | **9-page dashboard** | Overview, logs, incidents, AI operations, runbooks, history, analytics, health, settings |
 
 
## 🏗 Architecture
 
```mermaid
flowchart LR
    A[CSV log stream] --> B[ML model]
    B -->|Normal| C[Local description]
    B -->|Error| D[Pending queue]
    D -->|max 5| E[Attach runbooks]
    E --> F{Mode}
    F -->|Demo| G[Mock LLM]
    F -->|Live| H[OpenRouter]
    G --> I{Valid result?}
    H --> I
    I -->|Yes| J[Human approval]
    I -->|No| K[Unresolved: retry or investigate]
    J --> L[Simulated remediation]
```
 
## 🎯 Model Performance
Evaluated on 2,000 records from `live_logs.csv`:
 
| Category | Precision | Recall | F1 |
|---|---|---|---|
| Cache Stampede | 0.88 | 0.88 | 0.88 |
| DB Connection Leak | 0.89 | 0.89 | 0.89 |
| Disk IO Bottleneck | 0.91 | 0.88 | 0.90 |
| Normal | 0.92 | 0.91 | 0.92 |
| Resource Exhaustion | 0.87 | 0.95 | 0.91 |
| **Overall accuracy** | | | **0.90** |
 
## 🚀 Quick Start
Windows PowerShell:
 
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```
 
Open **http://127.0.0.1:5000**. Demo Mode starts by default.
 
### 🔴 Live Mode
Set these in `.env`, restart, then click the mode badge:
 
```ini
OPENROUTER_API_KEY=your_key
OPENROUTER_MODEL=your_model_name
```
 
## ⚙️ Configuration
 
| Variable | Default | Purpose |
|---|---|---|
| `LOG_INGESTION_INTERVAL` | `2` | Seconds between logs |
| `LLM_BATCH_TIMEOUT` | `60` | Seconds before a partial batch is sent |
| `LLM_TIMEOUT` | `60` | API request timeout |
| `LLM_MAX_RETRIES` | `2` | Retries after a failed request |
| `DEMO_LLM_DELAY` | `2` | Simulated response delay |
| `DEMO_FAILURE_RATE` | `0.05` | Share of simulated failures |
 
## 🔌 API
 
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/dashboard` | Metrics, logs and incidents |
| GET | `/api/extra` | Charts, runbooks, batches and history |
| POST | `/api/mode` | Switch Demo / Live |
| POST | `/api/monitoring/{start,stop,restart}` | Control the stream |
| POST | `/api/llm/flush` | Process pending errors now |
| POST | `/api/errors/{id}/retry` | Retry analysis |
| POST | `/api/errors/{id}/manual` | Mark for manual investigation |
| POST | `/api/errors/{id}/remediate` | Approve with `{"approved": true}` |
| POST | `/api/settings` | Change interval and timeout |
 
All POST requests must send JSON.
 
## 📁 Project Structure
```text
LogSense-AI/
├── app.py              # Flask backend, ML, batching, LLM, remediation
├── templates/          # HTML shell
├── static/             # CSS and JavaScript
├── models/             # Trained model, training script, report
├── data/               # Datasets and runbooks
├── tests/              # Automated tests
├── docs/               # Screenshots
└── storage/            # SQLite database (created at runtime)
```
 
## 🧪 Tests
```powershell
python tests/test_app.py
```
Covers batching, approval, duplicate remediation, Live Mode validation and failed requests.
 
## ⚠ Limitations
- Remediation is **simulated** in both modes. No real server is changed.
- Logs come from a CSV simulation, not a real server.
- There is no login, so run it locally only.
- About 1 in 10 logs is misclassified, so some errors may be marked Normal.
 
## 🗺 Roadmap
- [ ] Real log file and streaming sources
- [ ] User authentication
- [ ] Split the backend into modules
- [ ] Real remediation handlers with audit and rollback
 
---
<div align="center">
 
**⭐ If you find this project useful, give it a star!**
 
</div>
 