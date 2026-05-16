# CivicLens — AI Tender Anomaly Detector

> AI-powered government procurement transparency platform that detects corruption patterns in public tenders using Machine Learning.

## Problem
Government tenders worth crores are awarded corruptly — through single-bidder manipulation, inflated pricing, and shell companies. No automated detection exists at scale.

## Solution
CivicLens uses **Isolation Forest + XGBoost + SHAP** to score every public tender for corruption risk, with explainable AI showing exactly *why* a tender was flagged.

## Features
- Anomaly detection on real GeM/CPPP tender data
- Risk scoring: Safe / Suspicious / High Risk
- SHAP explainability — "Why was this tender flagged?"
- REST API (FastAPI) + React dashboard
- Department-level corruption heatmap

## Tech Stack
| Layer | Tech |
|---|---|
| ML | scikit-learn, XGBoost, SHAP |
| API | FastAPI, Uvicorn |
| Frontend | React, Tailwind, Chart.js |
| Data | pandas, GeM Portal data.gov.in |
| Deploy | Render (API) + Vercel (UI) |

## Quickstart

```bash
# 1. Clone and setup
git clone https://github.com/YOUR_USERNAME/civiclens.git
cd civiclens/backend

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Generate synthetic data (or drop your real CSV in data/)
python -m ml.generate_data

# 5. Train the models
python -m ml.train

# 6. Start the API
uvicorn main:app --reload

# API running at http://localhost:8000
# Docs at     http://localhost:8000/docs
```

## API Endpoints
| Method | Endpoint | Description |
|---|---|---|
| GET | /api/health | Health check |
| GET | /api/tenders/ | All tenders (filterable) |
| GET | /api/tenders/flagged | High-risk tenders only |
| GET | /api/tenders/stats | Dashboard summary stats |
| GET | /api/tenders/{id}/explain | SHAP explanation for tender |

## Project by
B.Tech AI & Data Science — CivicLens is an open-source civic tech project.
