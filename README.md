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

---

## 🧛 AI Chatbot (Gemini)

A floating assistant (bottom-right) answers questions about **your analysis results**, e.g. *"What should I cancel first?"*, *"Which are my ghost subscriptions?"*, *"Any trials about to charge me?"*.

**How it works:** the dashboard keeps the latest analysis JSON in the browser → the chat widget sends your question + that JSON to `POST /chat` on the FastAPI backend → `backend/chatbot.py` turns it into a compact text summary and asks Gemini to answer using only that data. The Gemini API key lives only in the backend `.env`. Raw CSV rows are never sent, only the aggregated results.

### Run locally
```bash
cd backend
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # Windows: copy .env.example .env
# edit .env and paste your key from https://aistudio.google.com/apikey
uvicorn main:app --reload --port 8000
```
In a second terminal, from the repo root: `python -m http.server 3000` → open http://localhost:3000, load the demo, click **Analyze Now**, then click 🧛.

### Tests
```bash
cd backend && pip install pytest httpx && python -m pytest -v
```

### Deploying
`index.html` is static, but the chatbot needs the backend online (so the API key stays secret):
1. Deploy `backend/` to a Python host (Render, Railway, Fly.io…). Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`.
2. Add `GEMINI_API_KEY` (and optionally `GEMINI_MODEL`) as environment variables on the host, never in the repo.
3. Set `CHAT_API_URL` near the bottom of `index.html` to your backend's URL.
4. In `backend/main.py`, change `allow_origins=["*"]` to your frontend's URL.

Model names change over time, so set `GEMINI_MODEL` in `.env` if you see a "model not found" error (see https://ai.google.dev/gemini-api/docs/models).
