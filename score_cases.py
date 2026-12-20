"""Rebuild the browser forecasts and out-of-fold checks using the two demo tables."""
import csv, json
from pathlib import Path
import numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, brier_score_loss
from tabpfn import TabPFNClassifier

def score(folder, features, target):
    rows = list(csv.DictReader(Path(folder, 'example.csv').open()))
    known = [r for r in rows if r[target]]
    future = [r for r in rows if not r[target]]
    def matrix(records):
        return np.array([[float(r[f]) for f in features] for r in records])
    X = matrix(known)
    y = np.array([int(r[target]) for r in known])
    def predict(train, test):
        model = TabPFNClassifier(device='cpu', N_ensemble_configurations=3, seed=17)
        model.fit(X[train], y[train])
        return model.predict_proba(test)[:,1]
    p = predict(np.arange(len(y)),matrix(future))
    predictions = np.zeros(len(y))
    prior = np.zeros(len(y))
    for train, test in StratifiedKFold(5, shuffle=True, random_state=17).split(X,y):
        predictions[test] = predict(train,X[test])
        prior[test] = y[train].mean()
    result = dict(cases=[dict(row, risk=float(v)) for row,v in zip(future,p)],
                  auc=roc_auc_score(y,predictions), brier=brier_score_loss(y,predictions),
                  baseline=brier_score_loss(y,prior),
                  folds=[dict(id=r['id'],label=int(t),prediction=float(v),prior=float(b))
                         for r,t,v,b in zip(known,y,predictions,prior)])
    Path(folder,'scores.json').write_text(json.dumps(result,indent=2)+'\n')
    print(folder, p, result['auc'],result['brier'],result['baseline'])

if __name__ == '__main__':
    score('parts',['wear','hours','vibration'],'failed')
    score('orchard',['heat','brix','age_days'],'spoiled')
