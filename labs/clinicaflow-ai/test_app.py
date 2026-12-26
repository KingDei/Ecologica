from fastapi.testclient import TestClient
from app import create_app
import pytest

@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(tmp_path/"data.sqlite"))

def test_home(client):
    assert "ClínicaFlow AI" in client.get("/").text

def test_faq(client):
    assert "Horario" in client.post("/api/chat",json={"intent":"hours"}).json()["message"]
    assert client.get("/api/dashboard").json()["counts"]["faq"]==1

def test_no_free_text(client):
    assert client.post("/api/chat",json={"intent":"hours","name":"dummy"}).status_code==422

def test_medical_handoff(client):
    r=client.post("/api/chat",json={"intent":"medical"}).json()
    assert "urgencia" in r["message"] and r["handoff"]>0
    assert client.get("/api/dashboard").json()["pending"]==1
    assert client.post(f"/api/handoffs/{r['handoff']}/resolve").status_code==200
    assert client.get("/api/dashboard").json()["pending"]==0

def test_slots_and_double_booking(client):
    a=client.get("/api/slots").json()["slots"][0]
    assert client.post("/api/book",json={**a,"service":"general"}).status_code==201
    assert client.post("/api/book",json={**a,"service":"control"}).status_code==409
    assert a not in client.get("/api/slots").json()["slots"]
    assert len(client.get("/api/dashboard").json()["appointments"])==1

def test_invalid_date(client):
    assert client.post("/api/book",json={"day":"2000-01-01","slot":"08:00","service":"control"}).status_code==422

def test_persistence(tmp_path):
    p=tmp_path/"shared.sqlite"
    a=TestClient(create_app(p))
    a.post("/api/chat",json={"intent":"human"})
    b=TestClient(create_app(p))
    assert b.get("/api/dashboard").json()["pending"]==1

def test_empty_dashboard(client):
    assert client.get("/api/dashboard").json()["mean_processing_ms"] is None
