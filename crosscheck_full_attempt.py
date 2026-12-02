from duplicate_dp import solve, verify
from collections import Counter
from itertools import combinations_with_replacement
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import coo_matrix
import json,time,random
from pathlib import Path

def independent_milp(d):
    # Separate exact-cover model over actual chronological pairs, NOT discretized primaries.
    n=len(d);counts=Counter(d);vals=sorted(counts); rows=[];cols=[];triples=[]
    for k,v in enumerate(vals):
        for a in range(1,min(v,2*n-1)+1):
            for b in range(a+1,min(2*n,a+v)+1):
                j=len(triples);triples.append((k,a,b));rows.extend((a-1,b-1,2*n+k));cols.extend((j,j,j))
    mat=coo_matrix((np.ones(len(rows)),(rows,cols)),shape=(2*n+len(vals),len(triples))).tocsc()
    rhs=np.array([1]*(2*n)+[counts[v] for v in vals]);res=milp(np.zeros(len(triples)),integrality=np.ones(len(triples)),bounds=Bounds(0,1),constraints=LinearConstraint(mat,rhs,rhs),options={'time_limit':3.0})
    if res.status==0:
        ids={v:[i for i,x in enumerate(d) if x==v] for v in vals};out=[-1]*(2*n)
        for (k,a,b),value in zip(triples,res.x):
            if value>.5: i=ids[vals[k]].pop();out[a-1]=out[b-1]=i
        assert verify(d,out);return 0,out
    return int(res.status),None

def width(d):
    n=len(d);a=[0]*n;prev=2*n+1
    for i in range(n-1,-1,-1):a[i]=prev=min(prev-1,d[i])
    return max(sum(v<=x for v in a)-sum(v<=x for v in d) for x in range(2*n+1))

start=time.process_time();rng=random.Random(5342);rows=[];counts=Counter();samples=[]
for n in [8,12,20,30]:
    for q in range(50):
        h=rng.randrange(0,n);d=list(range(h+1,h+n+1));k=1+q%2
        for _ in range(k):
            unique=[x for x,c in Counter(d).items() if c==1 and x<d[-1]]
            x=rng.choice(unique);d.remove(x);d.append(rng.choice([y for y in set(d) if y>x]));d.sort()
        s=solve(d);status,other=independent_milp(d);counts[status]+=1
        if status in (0,2):assert (s is not None)==(status==0),(d,status)
        if s is not None:assert verify(d,s)
        rows.append({'d':d,'dp_feasible':s is not None,'milp_status':status,'dp_schedule':s,'milp_schedule':other})
    print(n,dict(counts),flush=True)
# Width-one families can have arbitrarily many duplicate copies and large clusters.
for n in [20,40,80,120]:
    for h in [0,n//4,n//3,n//2,n-2]:
        d=tuple(v for j in range(1,n//2+1) for v in (h+2*j,h+2*j));stats={};s=solve(d,stats)
        assert width(d)==1
        if s is not None:assert verify(d,s)
        samples.append({'n':n,'h':h,'k':n//2,'b':1,'feasible':s is not None,'stats':stats,'schedule':s})
# Huge deadlines, reordered labels: independently validate the preprocessing witnesses.
for q in range(100):
    d=[rng.randint(1,12) for _ in range(5)]+[10**80,10**90];rng.shuffle(d);s=solve(d)
    if s is not None:assert verify(d,s)
res={'chronological_milp_status_counts':dict(counts),'cases':rows,'width_one_families':samples,'large_deadline_checks':100,'cpu_seconds':time.process_time()-start}
Path(__file__).with_name('crosscheck.json').write_text(json.dumps(res,indent=2));print('CPU seconds',res['cpu_seconds'])
