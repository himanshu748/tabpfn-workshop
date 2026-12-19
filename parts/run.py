"""Small CSV agent. A local language model routes questions. TabPFN scores new rows."""
from pathlib import Path
import argparse, csv
import numpy as np
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer

domain='spare part failures'
features=['wear', 'hours', 'vibration']
target='failed'

def decide(rows,probs,budget):
    options={0:(0,[])}
    for r,p in zip(rows,probs):
        cost=int(r['cost'])
        if cost<=0:raise ValueError('Cost must be positive')
        for spent,(value,items) in list(options.items()):
            new=spent+cost
            gain=value+p*float(r['downtime'])
            if new<=budget and gain>options.get(new,(-1,))[0]:
                options[new]=(gain,items+[r['id']])
    spent,(best,items)=max(options.items(),key=lambda item:item[1][0])
    print('Stock',items,'cost',spent,'expected hours covered',round(float(best),2))

def route(question):
    name='Qwen/Qwen2.5-0.5B-Instruct'
    tok=AutoTokenizer.from_pretrained(name)
    llm=AutoModelForCausalLM.from_pretrained(name,use_safetensors=True,torch_dtype=torch.bfloat16)
    prompt=f"""Classify a question about {domain}. Answer A for a forecast on unseen rows, B for a fact about known rows.
Will a new batch fail? A
How many failures were recorded? B
Which items are likely to fail? A
What was the historical failure rate? B
{question}"""
    ids=tok.apply_chat_template([{'role':'user','content':prompt}],add_generation_prompt=True,return_tensors='pt')
    with torch.no_grad():
        scores=llm(ids).logits[0,-1,[tok.encode(x,add_special_tokens=False)[0] for x in ('A','B')]].softmax(0)
    return float(scores[0])

def ask(file,question,budget):
    with open(file) as stream:
        rows=list(csv.DictReader(stream))
    if not rows or len(rows)>1000: raise ValueError('Need between 1 and 1000 rows')
    if not set(features+[target,'id'])<=set(rows[0]):raise ValueError('Check column names')
    known=[r for r in rows if r[target]!='']
    new=[r for r in rows if r[target]=='']
    if {r[target] for r in known}!={'0','1'}:raise ValueError('Need both 0 and 1 in history')
    print(question)
    q=question.lower()
    past=any(w in q for w in ('historical','recorded','previous','past '))
    future=any(w in q for w in ('likely','forecast','will ','predict','future'))
    if past and future:return print('Please separate the historical and forecast questions.')
    if past and any(w in q for w in ('how many','count','rate','fraction')):
        y=sum(int(r[target]) for r in known)
        print(f'Historical count | {y}/{len(known)} positive rows ({y/len(known):.1%})')
        return
    prob=route(question)
    print(f'Qwen forecast preference {prob:.3f} | target {target}')
    if abs(prob-.5)<.05:return print('Please specify historical count or forecast.')
    if prob<.5:
        y=sum(int(r[target]) for r in known)
        print(f'Lookup | {y}/{len(known)} positive history rows ({y/len(known):.1%})')
        return
    if not new:raise ValueError('Leave future targets blank')
    def X(rs):
        x=np.array([[float(r[k]) for k in features] for r in rs])
        if not np.isfinite(x).all():raise ValueError('Missing or infinite predictors')
        return x
    from tabpfn import TabPFNClassifier
    m=TabPFNClassifier(device='cpu',N_ensemble_configurations=3,seed=17)
    m.fit(X(known),np.array([int(r[target]) for r in known]))
    p=m.predict_proba(X(new))[:,1]
    print(f'TabPFN | {len(known)} labelled rows, {len(new)} open cases')
    print('Highest risks', ', '.join(f"{new[i]['id']} {p[i]:.3f}" for i in np.argsort(-p)[:3]))
    decide(new,p,budget)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('csv')
    p.add_argument('question')
    p.add_argument('--budget',type=int,default=8)
    opt=p.parse_args()
    if not 0<=opt.budget<=1000:p.error('invalid budget')
    ask(opt.csv,opt.question,opt.budget)
