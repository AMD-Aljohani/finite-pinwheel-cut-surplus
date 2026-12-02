from duplicate_dp import solve,verify
from itertools import combinations_with_replacement
from functools import lru_cache
from collections import Counter
import random, time, json
from pathlib import Path

def exact(d):
    n=len(d)
    @lru_cache(None)
    def dfs(state):
        t=1+sum(2 if x==-1 else 1 if x else 0 for x in state)
        if t==2*n+1:return ()
        if any(t>(d[i] if x==0 else x+d[i]) for i,x in enumerate(state) if x!=-1):return None
        seen=set()
        for i,x in enumerate(state):
            if x==-1 or (d[i],x) in seen:continue
            seen.add((d[i],x)); new=list(state);new[i]=t if x==0 else -1
            r=dfs(tuple(new))
            if r is not None:return (i,)+r
        return None
    return dfs((0,)*n)

def sorted_construction(d):
    n=len(d);a=[0]*n;bound=2*n+1
    for i in range(n-1,-1,-1):a[i]=bound=min(d[i],bound-1)
    if a[0]<=0:return False
    t=sorted(set(range(1,2*n+1))-set(a))
    return all(x+y>=z for x,y,z in zip(a,d,t))

def perm_oracle(d):
    n=len(d);a=[0]*n;bound=2*n+1
    for i in range(n-1,-1,-1):a[i]=bound=min(d[i],bound-1)
    if a[0]<=0:return False
    t=sorted(set(range(1,2*n+1))-set(a));remaining=Counter(d);sums=[]
    def dfs(i):
        if i<0:return all(x>=y for x,y in zip(sorted(sums),t))
        for v in remaining:
            if remaining[v] and v>=a[i]:
                remaining[v]-=1;sums.append(v+a[i]);ok=dfs(i-1);sums.pop();remaining[v]+=1
                if ok:return True
        return False
    return dfs(n-1)

start=time.process_time(); summary=[]; witness=None
for n in range(1,7):
    count=yes=no=0
    for d in combinations_with_replacement(range(1,2*n+3),n):
        r=solve(d);e=exact(d)
        assert (r is not None)==(e is not None),(d,r,e)
        if r is not None:
            assert verify(d,r);yes+=1
            if witness is None and len(set(d))==n-1 and max(d)<2*n and not sorted_construction(d):witness={'d':d,'schedule':r}
        else:no+=1
        count+=1
    row=dict(n=n,checked=count,feasible=yes,infeasible=no);summary.append(row);print(row,flush=True)
rng=random.Random(5342);extra=[]
for n in [8,12,20,30]:
    count=yes=no=0;maxstates=0
    for q in range(50):
        h=rng.randrange(0,n);d=list(range(h+1,h+n+1));k=1+q%2
        for _ in range(k):
            unique=[x for x,c in Counter(d).items() if c==1 and x<d[-1]]
            x=rng.choice(unique);d.remove(x);d.append(rng.choice([y for y in set(d) if y>x]));d.sort()
        stats={};r=solve(d,stats)
        if n<=12:
            e=perm_oracle(d);assert (r is not None)==e,(d,r,e)
        if r is not None:assert verify(d,r);yes+=1
        else:no+=1
        if witness is None and r is not None and len(set(d))==n-1 and not sorted_construction(d):witness={'d':d,'schedule':r}
        maxstates=max(maxstates,stats.get('maxstates',0));count+=1
    row=dict(n=n,checked=count,feasible=yes,infeasible=no,exact_assignment_crosscheck=n<=12,maxstates=maxstates);extra.append(row);print(row,flush=True)
print('witness',witness,flush=True)
res=dict(small=summary,structural=extra,greedy_failure_one_duplicate=witness,cpu_seconds=time.process_time()-start)
Path(__file__).with_name('verification.json').write_text(json.dumps(res,indent=2));print('CPU seconds',res['cpu_seconds'])
