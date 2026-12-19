"""Recover integer confusion counts, then test operating costs under label shift."""
from pathlib import Path
import json, argparse
data=json.loads(Path(__file__).with_name('trials.json').read_text())

def counts(r,p,n):
    # accuracy gives tp+tn, balanced accuracy gives tp/p+tn/n.
    if p==n: raise ValueError('Equal class counts are underdetermined')
    correct=round((n+p)*r['accuracy'])
    tp=round((2*r['balanced_accuracy']-correct/n)/(1/p-1/n))
    tn=correct-tp
    if not (0<=tp<=p and 0<=tn<=n and abs((tp/p+tn/n)/2-r['balanced_accuracy'])<1e-9):
        raise ValueError('Metrics are inconsistent or rounded too heavily')
    return p-tp,n-tn

def report(cohort,miss,rate):
    rows=data[cohort]
    # The majority classifier always predicts negative on both test sets.
    n=round(20000*rows[0]['accuracy'])
    p=20000-n
    rate=p/20000 if rate is None else rate
    assert 0<=rate<=1 and miss>=0
    choices=[]
    print(cohort,'positives',p,'negatives',n)
    for r in rows:
        if r['model']=='constant': continue
        fn,fp=counts(r,p,n)
        loss=20000*(rate*miss*fn/p+(1-rate)*fp/n)
        choices.append((loss,r['model'],r['rows']))
        print(f"{r['model']:9} {r['rows']:8}  missed {fn:4}  false alarms {fp:4}  cost {loss:.1f}")
    print('Minimum cost',min(choices))

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--miss',type=float,default=1)
    a.add_argument('--rate',type=float)
    opt=a.parse_args()
    for c in data: report(c,opt.miss,opt.rate)
