"""Strictly defensive offline classifier for invented security alerts."""
import argparse
import json
import csv
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
import numpy as np

FIELDS=("failed_logins","new_device","policy_notice","unusual_hour")
FAQ={
 "triage":"Review the alert reason, preserve available evidence, and verify context with authorized staff.",
 "privacy":"Do not send real credentials, identifying information, or private logs to this lab.",
 "handoff":"Escalate any uncertain or elevated-priority case to a human security analyst.",
}

def validate(row):
    if set(row)!=set(FIELDS):
        raise ValueError("Expected exactly four fictional indicator fields")
    values=[]
    for k in FIELDS:
        v=row[k]
        if isinstance(v,str) and v.isascii() and v.isdecimal():
            v=int(v)
        if type(v)!=int or not 0<=v<=(20 if k=="failed_logins" else 1):
            raise ValueError("Invalid indicator range")
        values.append(v)
    return values

def synthetic_dataset():
    rng=np.random.default_rng(17)
    X=np.column_stack([rng.integers(0,21,400),rng.integers(0,2,(400,3))])
    # A noisy invented prioritization rule, not real attacks or user data.
    y=(X[:,0]*.19+X[:,1]*1.2+X[:,2]*2+X[:,3]*.7+rng.normal(0,.6,400)>3.8).astype(int)
    return X,y

def train():
    X,y=synthetic_dataset()
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.25,random_state=17,stratify=y)
    model=LogisticRegression(random_state=17,max_iter=1000).fit(Xtr,ytr)
    pred=model.predict(Xte)
    return model,{"train":len(ytr),"test":len(yte),"accuracy":float(accuracy_score(yte,pred)),
        "f1":float(f1_score(yte,pred)),"confusion_matrix":confusion_matrix(yte,pred,labels=[0,1]).tolist()}

def classify(row,model):
    vals=validate(row)
    score=float(model.predict_proba([vals])[0,1])
    contributions={k:round(float(c*v),3) for k,v,c in zip(FIELDS,vals,model.coef_[0])}
    # Review queue follows a simple conservative policy independent of model output.
    reasons=[]
    if vals[0]>=10: reasons.append("many failed logins (fictional)")
    if vals[2]: reasons.append("policy notice (fictional)")
    if vals[1] and vals[3]: reasons.append("new device at unusual hour (fictional)")
    if score>=.50: reasons.append("synthetic ML score >= 0.50")
    return {"priority":"review" if reasons else "routine","human_review":bool(reasons),
            "probability_synthetic":round(score,4),"reasons":reasons,
            "model_logit_contributions":contributions,
            "model_intercept":round(float(model.intercept_[0]),3)}

def analyze(path,model):
    with Path(path).open(newline="",encoding="utf-8") as stream:
        reader=csv.DictReader(stream)
        if reader.fieldnames!=list(FIELDS):
            raise ValueError("Unexpected CSV header")
        return [{"row":i, **classify(row,model)} for i,row in enumerate(reader,1)]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("evaluate")
    a=sub.add_parser("analyze")
    a.add_argument("file")
    f=sub.add_parser("faq")
    f.add_argument("topic",choices=list(FAQ))
    args=p.parse_args()
    if args.cmd=="faq":
        print(json.dumps({"message":FAQ[args.topic],"human_review":args.topic=="handoff"}))
        return
    model,metrics=train()
    print(json.dumps(metrics if args.cmd=="evaluate" else analyze(args.file,model),indent=2))
if __name__=="__main__":
    main()
