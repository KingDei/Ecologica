"""Typed API with local retrieval and deterministic, guarded tool choices."""
from functools import lru_cache
from typing import Literal
import joblib
import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel, Field, ConfigDict
from pipeline import ART
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI(title="Synthetic ML Agent")
CORPUS = {"P1":"risk policy high urgency requires human review",
          "P2":"privacy policy do not record personal data",
          "P3":"retry policy transient error retry with backoff"}
vectorizer = TfidfVectorizer()
vectors = vectorizer.fit_transform(list(CORPUS.values()))

@lru_cache(maxsize=1)
def models():
    return joblib.load(ART / "models.joblib")

class Signals(BaseModel):
    model_config = ConfigDict(extra="forbid")
    age_hours: float = Field(ge=0,le=48)
    events: int = Field(ge=0,le=7,strict=True)
    importance: Literal[0,1]

class Query(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1,max_length=300)

class ToolRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["retrieve_policy","predict_risk"]
    query: Query | None = None
    signals: Signals | None = None

@app.get("/health")
def health():
    return {"status":"ok","models":sorted(models())}

@app.post("/predict")
def predict(signal: Signals):
    x = np.array([[signal.age_hours,signal.events,signal.importance]])
    return {"probabilities":{name:float(model.predict_proba(x)[0,1]) for name,model in models().items()},
            "human_review_required":True}

@app.post("/retrieve")
def retrieve(query: Query):
    scores = cosine_similarity(vectorizer.transform([query.text]),vectors)[0]
    matches = [{"source":key,"text":CORPUS[key],"score":float(score)} for key,score in zip(CORPUS,scores) if score>.20]
    return {"sources":sorted(matches,key=lambda x:-x["score"]),"abstain":not matches}

@app.post("/agent")
def agent(request: ToolRequest):
    if request.tool=="retrieve_policy" and request.query and request.signals is None:
        return {"tool":request.tool,"result":retrieve(request.query),"write":False}
    if request.tool=="predict_risk" and request.signals and request.query is None:
        return {"tool":request.tool,"result":predict(request.signals),"write":False}
    from fastapi import HTTPException
    raise HTTPException(400,"Invalid arguments")
