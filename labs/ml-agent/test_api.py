import json
import pytest
from fastapi.testclient import TestClient
from api import app
from pipeline import ART
client=TestClient(app)

def test_metrics():
    data=json.loads((ART/"metrics.json").read_text())
    assert (data["train_size"], data["test_size"]) == (450,150)
    for model in data["models"].values():
        assert all(0<=x<=1 for x in model.values())
        assert model["roc_auc"] > .7

def test_health():
    assert client.get("/health").json()["models"] == ["logistic","neural"]

def test_predict():
    r=client.post("/predict",json={"age_hours":20,"events":3,"importance":1})
    assert r.status_code==200 and r.json()["human_review_required"]
    assert set(r.json()["probabilities"])=={"logistic","neural"}

def test_invalid_features():
    assert client.post("/predict",json={"age_hours":-1,"events":3,"importance":1}).status_code==422

def test_retrieval():
    assert client.post("/retrieve",json={"text":"privacy personal data"}).json()["sources"][0]["source"]=="P2"

def test_abstention():
    assert client.post("/retrieve",json={"text":"astronomy lunar"}).json()["abstain"]

def test_agent_allowed():
    assert client.post("/agent",json={"tool":"retrieve_policy","query":{"text":"retry transient"}}).json()["write"] is False

def test_agent_unknown():
    assert client.post("/agent",json={"tool":"send_email"}).status_code==422

def test_agent_mismatch():
    assert client.post("/agent",json={"tool":"predict_risk","query":{"text":"x"}}).status_code==400
