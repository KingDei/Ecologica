import json
import subprocess
import sys
import pytest
from triage import train,classify,validate,analyze,FIELDS

@pytest.fixture(scope="module")
def model_metrics():
    return train()

def sample(*values):
    return dict(zip(FIELDS,values))

def test_holdout(model_metrics):
    _,m=model_metrics
    assert (m["train"],m["test"])==(300,100)
    assert 0<=m["f1"]<=1 and m["accuracy"]>.7
    assert sum(map(sum,m["confusion_matrix"]))==100

def test_few_indicators(model_metrics):
    result=classify(sample(0,0,0,0),model_metrics[0])
    assert result["priority"]=="routine"
    assert 0<=result["probability_synthetic"]<=1

def test_policy_forces_handoff(model_metrics):
    result=classify(sample(0,0,1,0),model_metrics[0])
    assert result["human_review"]
    assert "policy notice (fictional)" in result["reasons"]

def test_multi_indicator(model_metrics):
    assert classify(sample(15,1,0,1),model_metrics[0])["human_review"]

def test_explanation_has_all_indicators(model_metrics):
    assert set(classify(sample(3,0,1,0),model_metrics[0])["model_logit_contributions"])==set(FIELDS)

def test_invalid_fields():
    with pytest.raises(ValueError):
        validate({"name":"synthetic"})

def test_invalid_range():
    with pytest.raises(ValueError):
        validate(sample(21,0,0,0))

def test_cli():
    output=subprocess.check_output([sys.executable,"triage.py","analyze","alerts.csv"],text=True)
    data=json.loads(output)
    assert len(data)==4 and data[1]["human_review"]
    faq=json.loads(subprocess.check_output([sys.executable,"triage.py","faq","handoff"],text=True))
    assert faq["human_review"]
