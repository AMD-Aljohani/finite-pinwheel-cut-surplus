from event_dp import solve_pm
from collections import Counter
from itertools import permutations, combinations_with_replacement, combinations
import random,time,json
from pathlib import Path

def oracle(d,t):
    a=[]
    for v in reversed(sorted(d)):a.append(min(v,a[-1]-1) if a else v)
    a=a[::-1];t=sorted(t)
    for p in set(permutations(d)):
        if all(x<=y for x,y in zip(a,p)) and all(x>=y for x,y in zip(sorted(x+y for x,y in zip(a,p)),t)):
            return True
    return False

def check(d,t):
    s=solve_pm(d,t);r=oracle(d,t);assert (s is not None)==r,(d,t,s,r)
    if s is not None:
        assert Counter(v for a,v,z in s)==Counter(d) and set(z for a,v,z in s)==set(t)
        assert len({a for a,v,z in s})==len(d) and all(a<=v and a+v>=z for a,v,z in s)
    return r

start=time.process_time();counts=[]
for n in range(1,5):
    total=yes=0
    for d in combinations_with_replacement(range(1,6),n):
        for t in combinations(range(1,11),n):
            yes+=check(d,t);total+=1
    counts.append(dict(n=n,total=total,yes=yes));print(counts[-1],flush=True)
rng=random.Random(816);large=0
for i in range(500):
    n=rng.randrange(1,8);offset=1<<(100+i*8);d=[rng.randrange(1,2*n+1) for _ in range(n)];t=rng.sample(range(1,4*n+1),n)
    r=check(d,t);assert check([v+offset for v in d],[z+2*offset for z in t])==r;large+=1
out=dict(exhaustive=counts,large_binary_shift_pairs=large,cpu_seconds=time.process_time()-start)
Path(__file__).with_name('event_results.json').write_text(json.dumps(out,indent=2));print(out)
