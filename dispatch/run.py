"""Batch scheduler for a single serial worker. All timestamps in seconds."""
import json,argparse,math
from pathlib import Path
data=json.loads(Path(__file__).with_name('trials.json').read_text())

def plan(jobs,slack=1.0):
    # EDF order is optimal for simultaneous arrivals. Round runtimes up.
    states={0:(0,[])}
    for deadline,name in sorted(jobs):
        nxt={}
        for elapsed,(score,history) in states.items():
            for r in data[name]:
                if r['model']!='tabpfn4':continue
                end=elapsed+math.ceil(slack*r['seconds'])
                points=score+round(20000*r['accuracy'])
                if end<=deadline and (end not in nxt or nxt[end][0]<points):
                    nxt[end]=(points,history+[(name,r['rows'],end)])
        states=nxt
    if not states:return None
    return max(states.values(),key=lambda v:(v[0],-v[1][-1][2]))

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--seconds',type=int,default=130)
    a.add_argument('--reserve',type=float,default=0.2)
    a.add_argument('--jobs',type=Path,help='JSON array of [deadline, cohort] pairs')
    opt=a.parse_args()
    jobs=json.loads(opt.jobs.read_text()) if opt.jobs else [(opt.seconds,c) for c in ['week','month','month','month']]
    if not jobs or not 0<=opt.reserve<=10: a.error('Need jobs and 0 to 10 reserve')
    best=plan(jobs,1+opt.reserve)
    if best is None:raise SystemExit('No plan fits. Split the queue or extend the deadline.')
    print('Expected correct (proxy)',best[0])
    for cohort,size,end in best[1]:print(cohort,size,'finish by',end)
    for mode in ['smallest','largest']:
        rows=[sorted((r for r in data[c] if r['model']=='tabpfn4'),key=lambda r:r['rows'])[0 if mode=='smallest' else -1] for _,c in sorted(jobs)]
        print(mode,'seconds',sum(math.ceil((1+opt.reserve)*r['seconds']) for r in rows),'score',sum(round(20000*r['accuracy']) for r in rows))
