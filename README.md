# SubVampire Slayer — Subscription Intelligence System

## Quick Start (3 commands)

```bash
cd subvampire-slayer/backend
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Then in a second terminal:
```bash
cd subvampire-slayer/frontend
python3 -m http.server 3000
```

Open http://localhost:3000 in your browser.

---

## File Structure
```
subvampire-slayer/
├── backend/
│   ├── main.py                        FastAPI app — single /analyze endpoint
│   ├── requirements.txt               fastapi, uvicorn, pandas, python-multipart
│   ├── generate_demo_csv.py           Run to generate demo_transactions.csv
│   └── engines/
│       ├── __init__.py
│       ├── subscription_pattern.py    SubscriptionPatternEngine
│       ├── ghost_risk.py              GhostRiskEngine
│       ├── trial_prediction.py        TrialPredictionEngine
│       └── analytics.py              SubscriptionAnalyticsEngine
└── frontend/
    └── index.html                     Full dashboard — open in any browser
```

## Testing
1. Click "Download Demo Statement" inside the app to get a test CSV
2. Upload it and click "Analyze Now"
3. Or click "Load Demo Instantly" to skip the upload step

## API Docs
Once backend is running: http://localhost:8000/docs
