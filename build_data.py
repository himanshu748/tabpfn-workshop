"""Run at repository root after changing any benchmark input."""
import json, csv, runpy
from pathlib import Path

def read(name):
    return json.loads(Path(name).read_text())

data = dict(taxi=read('dispatch/trials.json'), trials=read('serve/session.json'),
            bench=list(csv.DictReader(open('guard/bench.csv'))),
            drift=read('crew/drift.json'), mixed=read('crew/mixed.json'))
for name in ['parts','orchard']:
    scores=read(name+'/scores.json')
    del scores['folds']
    data[name]=scores
serve=runpy.run_path('serve/run.py')
for row in data['trials']:
    if row['status']=='ok':
        row['rates'],=serve['rates'](row)
triage=runpy.run_path('triage/run.py')
data['queues']={}
for name,(acc,f1,ap) in triage['runs'].items():
    counts,=triage['feasible'](acc,f1)
    data['queues'][name]=counts
data['views']={name:[sorted(flags),ap,roc] for name,(flags,ap,roc) in runpy.run_path('schema/run.py')['views'].items()}
Path('evidence.js').write_text('const evidence = '+json.dumps(data,allow_nan=False)+';\n')
