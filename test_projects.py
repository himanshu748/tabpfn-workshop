"""Offline checks for the decision tools. Run from the repository root."""
import importlib.util, json, subprocess, sys
from pathlib import Path

def module(name):
    spec=importlib.util.spec_from_file_location(name,name+'/run.py')
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def data(name):
    return json.loads(Path(name).read_text())

missed=module('missed')
assert missed.counts(missed.data['month'][-1],8712,11288)==(1707,3102)
dispatch=module('dispatch')
assert dispatch.plan([(1,'month')]) is None
assert dispatch.plan([(130,'month')]*3+[(130,'week')],1.2)[0]==60477
assert list(module('uncertainty').bounds(8000,7741,7750))[0]==(9,0,.00390625)
assert module('guard').tolerates({'test_rows':'100','accuracy':'.77'},{'accuracy':'.8'},5)==(3,2)
assert module('serve').route(data('serve/session.json'),.26,0)['action']=='abstain'
assert module('schema').select(set(),1)=='events'
assert list(module('triage').feasible(.8565,.626))==[(267,35,284)]
assert module('inspection').sort(data('inspection/drift.json'),'TabPFN',0,0)==(0,0,135)
assert module('crew').dispatch(data('crew/drift.json'),'TabPFN',4,1,10)[1]==22
for d in Path('.').glob('*/run.py'):
    if d.parent.name in ('orchard','parts'):continue
    subprocess.run([sys.executable,str(d)],check=True,stdout=subprocess.DEVNULL)
assert subprocess.run([sys.executable,'gate/run.py','--metric','roc_auc'],stdout=subprocess.DEVNULL).returncode==1
print('Offline decision checks passed')
