"""Run from the backend folder:  pip install pytest httpx  &&  python -m pytest -v"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from fastapi.testclient import TestClient

import chatbot, generate_demo_csv, main

client = TestClient(main.app)


@pytest.fixture(scope="module")
def analysis(tmp_path_factory):
    """Run the REAL analysis pipeline on the project's demo CSV."""
    path = tmp_path_factory.mktemp("d") / "demo.csv"
    generate_demo_csv.generate_demo_csv(str(path))
    r = client.post("/analyze", files={"file": ("demo.csv", path.read_bytes(), "text/csv")}, data={"monthly_income": 50000})
    assert r.status_code == 200
    return r.json()


@pytest.fixture(autouse=True)
def reset_limiter():
    main._hits.clear()


def test_context_contains_real_numbers(analysis):
    ctx = chatbot.build_context(analysis)
    assert "SUBSCRIPTIONS" in ctx and "TRIALS" in ctx
    assert f"{analysis['summary']['monthly_spend']:,.0f}" in ctx
    for s in analysis["subscriptions"][:3]:
        assert s["merchant"] in ctx


def test_chat_endpoint_sends_context_and_history(analysis, monkeypatch):
    seen = {}

    def fake(model, contents):
        seen["last"] = contents[-1].parts[0].text
        seen["n"] = len(contents)
        return "Cancel the riskiest one."

    monkeypatch.setattr(chatbot, "_call_model", fake)
    body = {"question": "What should I cancel first?", "analysis": analysis,
            "history": [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello"}]}
    r = client.post("/chat", json=body)
    assert r.status_code == 200 and r.json()["reply"] == "Cancel the riskiest one."
    assert "ANALYSIS DATA" in seen["last"] and "What should I cancel first?" in seen["last"] and seen["n"] == 3


def test_validation_errors(analysis):
    assert client.post("/chat", json={"question": "", "analysis": analysis}).status_code == 422
    assert client.post("/chat", json={"question": "x" * 501, "analysis": analysis}).status_code == 422
    assert client.post("/chat", json={"question": "hi", "analysis": {}}).status_code == 400


def test_missing_api_key(analysis, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.setattr(chatbot, "_client", None)
    r = client.post("/chat", json={"question": "hi", "analysis": analysis})
    assert r.status_code == 503 and "GEMINI_API_KEY" in r.json()["error"]


def test_rate_limit(analysis, monkeypatch):
    monkeypatch.setattr(chatbot, "_call_model", lambda m, c: "ok")
    codes = [client.post("/chat", json={"question": "hi", "analysis": analysis}).status_code for _ in range(22)]
    assert codes[:20] == [200] * 20 and codes[20] == 429


def test_quota_error_is_friendly(analysis, monkeypatch):
    from google.genai import errors

    def boom(m, c):
        raise errors.APIError(429, {"error": {"message": "quota"}})

    monkeypatch.setattr(chatbot, "_call_model", boom)
    r = client.post("/chat", json={"question": "hi", "analysis": analysis})
    assert r.status_code == 429 and "busy" in r.json()["error"]


def test_old_endpoint_still_works(analysis):
    assert client.get("/").status_code == 200 and "subscriptions" in analysis
