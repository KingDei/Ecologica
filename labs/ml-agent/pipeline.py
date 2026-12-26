"""Reproducible synthetic operational risk classification."""
import json
from pathlib import Path
import sqlite3
import sys
import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

ART = Path(__file__).with_name("artifacts")

def etl():
    ART.mkdir(exist_ok=True)
    rng = np.random.default_rng(42)
    size = 600
    age = rng.uniform(0, 48, size)
    events = rng.integers(0, 8, size)
    importance = rng.integers(0, 2, size)
    noise = rng.normal(0, .8, size)
    label = (age / 12 + events / 3 + importance * 1.5 + noise > 4).astype(int)
    with sqlite3.connect(ART / "synthetic.sqlite") as db:
        db.executescript("""
        DROP TABLE IF EXISTS labels;
        DROP TABLE IF EXISTS signals;
        CREATE TABLE signals(id INTEGER PRIMARY KEY, age_hours REAL, events INTEGER, importance INTEGER);
        CREATE TABLE labels(signal_id INTEGER PRIMARY KEY REFERENCES signals(id), risk INTEGER);
        """)
        db.executemany("INSERT INTO signals VALUES (?,?,?,?)",
                      [(i,float(age[i]),int(events[i]),int(importance[i])) for i in range(size)])
        db.executemany("INSERT INTO labels VALUES (?,?)", [(i,int(label[i])) for i in range(size)])
        rows = db.execute("""SELECT age_hours,events,importance,risk FROM signals
                            JOIN labels ON signals.id=labels.signal_id ORDER BY id""").fetchall()
    arr = np.asarray(rows)
    np.savez(ART / "features.npz", X=arr[:,:3], y=arr[:,3].astype(int))

def train():
    data = np.load(ART / "features.npz")
    X_train,X_test,y_train,y_test = train_test_split(data["X"],data["y"],test_size=.25,random_state=42,stratify=data["y"])
    models = {
      "logistic":make_pipeline(StandardScaler(),LogisticRegression(random_state=42)),
      "neural":make_pipeline(StandardScaler(),MLPClassifier(hidden_layer_sizes=(12,6),max_iter=600,random_state=42)),
    }
    metrics = {"train_size":len(y_train),"test_size":len(y_test),"models":{}}
    for name, model in models.items():
        model.fit(X_train,y_train)
        predictions = model.predict(X_test)
        metrics["models"][name] = {"accuracy":float(accuracy_score(y_test,predictions)),
          "f1":float(f1_score(y_test,predictions)), "roc_auc":float(roc_auc_score(y_test,model.predict_proba(X_test)[:,1]))}
    joblib.dump(models,ART / "models.joblib")
    (ART / "metrics.json").write_text(json.dumps(metrics,indent=2))
    return metrics

if __name__ == "__main__":
    if sys.argv[1:] == ["etl"]: etl()
    elif sys.argv[1:] == ["train"]: print(json.dumps(train(),indent=2))
    else: raise SystemExit("Use etl or train")
