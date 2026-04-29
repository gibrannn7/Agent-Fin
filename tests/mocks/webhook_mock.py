import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "env": "development"}

def test_webhook_unauthorized():
    payload = {
        "company_name": "TestCorp",
        "report_year": 2023,
        "report_type": "ESG",
        "pdf_url": "https://example.com/report.pdf"
    }
    response = client.post("/api/v1/audit/process-report", json=payload)
    assert response.status_code == 401
    assert response.json()["detail"]["error_code"] == "FIN-401"

def test_webhook_authorized():
    # To run this, you need to mock the DatabaseService and LangGraph
    # We will just verify it hits the endpoint correctly with a key
    payload = {
        "company_name": "TestCorp",
        "report_year": 2023,
        "report_type": "ESG",
        "pdf_url": "https://example.com/report.pdf"
    }
    headers = {
        "X-API-KEY": "fio-webhook-secret-2026"
    }
    pass
