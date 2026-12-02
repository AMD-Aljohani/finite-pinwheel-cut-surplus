"""Fresh checks: chronological exact cover independent of normal form;
constructive unbounded-width-one families; FPT shortcut obstructions."""
import itertools as it, random, time, json
from functools import lru_cache
from fractions import Fraction
from collections import Counter
from pathlib import Path
from duplicate_dp import solve

def validate(d,s):
    if s is None or len(s)!=2*len(d):return False
    p=[[] for _ in d]
    for i,j in enumerate(s,1):
        if not 0<=j<len(d):return False
        p[j].append(i)
    return all(len(q)==2 and q[0]<=v and q[1]-q[0]<=v for q,v in zip(p,d))

def exact_cover(d):
    # Pick the least-flexible uncovered slot; assign both actual chronological visits.
    n=len(d); values=sorted(set(d)); cnt=tuple(d.count(x) for x in values)
    pairs=[[(k,(1<<i)|(1<<j)) for k,v in enumerate(values)
             for i in range(min(v,2*n)) for j in range(i+1,min(2*n,i+v+1)) if i==s or j==s] for s in range(2*n)]
    @lru_cache(None)
    def rec(mask, counts):
        if not mask:return True
        opts=min(([ (k,p) for k,p in pairs[s] if counts[k] and p&mask==p] for s in range(2*n) if mask>>s&1),key=len)
        for k,p in opts:
            c=list(counts);c[k]-=1
            if rec(mask^p,tuple(c)):return True
        return False
    return rec((1<<(2*n))-1,cnt)

def discretize(d):
    a=[]
    for v in reversed(sorted(d)):a.append(min(v,a[-1]-1) if a else v)
    return a[::-1]
def params(d):
    a=discretize(d);m=Counter(d);p=set(a);q=0;b=0;run=0;maxrun=0
    # Count on every event, no loop to maximum deadline (which may have thousands of bits).
    prev=None
    for x in sorted(p|set(m)):
        if q>0 and prev is not None:run+=x-prev
        else:run=0
        q+=(x in p)-m[x];b=max(b,q);maxrun=max(maxrun,run);prev=x
        assert q>=0
    assert q==0 and set(m)<=p and b<=len(d)-len(m)
    return b,maxrun

def residual(d):
    v=sorted(d)
    while v and v[-1]>=2*len(v):v.pop()
    return v

def schedule_from_pairs(d,edges):
    a={x for x,y in edges};assert len(a)==len(d)
    ids={v:[i for i,x in enumerate(d) if x==v] for v in set(d)}
    t=sorted(set(range(1,2*len(d)+1))-a);s=[-1]*(2*len(d))
    for (x,y),z in zip(sorted(edges,key=sum),t):
        assert x<=y and x+y>=z
        j=ids[y].pop();s[x-1]=s[z-1]=j
    assert validate(d,s)
    return s

def scalable(r):
    assert r%2==0 and r>=4
    n=6*r;h=2*r-1;L=3*r;a=list(range(h+1,h+n+1))
    d=a[1:L]+[a[L-1]]+[a[j] for j in range(L+1,n,2) for _ in range(2)]
    assert discretize(d)==a and len(d)==n
    k=n-len(set(d));b,run=params(d);assert b==1 and k==1+(n-L)//2 and run==L-1
    t=sorted(set(range(1,2*n+1))-set(a))
    assert not all(x+y>=z for x,y,z in zip(a,d,t))
    # Repair precisely three capacities in the sorted assignment.
    edges=list(zip(a,d));i=h
    x=a[i];edges[i:i+3]=[(x,x+3),(x+1,x+1),(x+2,x+2)]
    s=schedule_from_pairs(d,edges);assert max(d)<2*n
    assert sum(Fraction(1,v) for v in d)>1
    return dict(r=r,n=n,k=k,b=b,longest_positive_cut_block=run,sorted_assignment_feasible=False,constructive_schedule=s,deadlines=d)

def padded(m,kind):
    assert m%2==0 and m>=4
    # Shift PM by m, then the SODA Theorem 10 padding. All targets above A.
    A=list(range(m+1,2*m+1));D=A[1:]+[A[-1]]
    if kind=='long_edge':
        base=[(1,m)]+[(j,j) for j in range(2,m+1)]
    else:
        base=[(j,j+1) for j in range(1,m)]+[(m,m)]
    E=[(a+m,d+m) for a,d in base];T=set(map(sum,E));assert len(T)==m and min(T)>2*m
    S=list(range(1,m,2));L=sorted(set(range(2*m+1,4*m+1))-T)
    d=S+D+L;edges=[(x,x) for x in S+L]+E
    assert sorted(a for a,v in edges)==discretize(d)
    assert params(d)[0]==1 and len(d)-len(set(d))==1 and max(d)<2*len(d)
    s=schedule_from_pairs(d,edges)
    # Exhaustively enumerate all forward assignments for small m to verify forced properties.
    checks=None
    if m<=10:
        M=Counter(D);paths=[]
        def dfs(i,e):
            if i==m:
                if set(map(sum,e))==T and len(set(map(sum,e)))==m:paths.append(e[:])
                return
            a=A[i]
            for v in M:
                if v>=a and M[v]:
                    M[v]-=1;dfs(i+1,e+[(a,v)]);M[v]+=1
        dfs(0,[]);assert paths
        if kind=='long_edge':assert all(e[0]==(m+1,2*m) for e in paths)
        else:assert all(sum(a!=v for a,v in e)==m-1 for e in paths)
        checks=len(paths)
    return dict(m=m,n=len(d),kind=kind,deadlines=d,schedule=s,small_exact_feasible_assignments=checks)

start=time.process_time();small=[]
for n in range(1,6):
    count=yes=0
    for d in it.combinations_with_replacement(range(1,2*n+3),n):
        b,_=params(d);br,_=params(residual(d));assert br<=b
        s=solve(d);v=exact_cover(d);assert (s is not None)==v,(d,s,v)
        if v:assert validate(d,s);yes+=1
        count+=1
    small.append(dict(n=n,total=count,yes=yes,no=count-yes))
print('exact cover',small,flush=True)
rng=random.Random(723);large=0
for i in range(200):
    d=[rng.randint(1,15) for _ in range(5)]+[2**(128+i*20),2**(256+i*20)]
    rng.shuffle(d);b,_=params(d);br,_=params(residual(d));assert br<=b
    s=solve(d);v=exact_cover(d);assert (s is not None)==v
    if v:assert validate(d,s)
    large+=1
families=[scalable(r) for r in [4,8,16,32,64,128]]
obstructions=[padded(m,kind) for m in [4,6,8,10,20,40] for kind in ['long_edge','many_edges']]
print('large',large,'scalable',[(f['n'],f['k'],f['longest_positive_cut_block']) for f in families], 'obstructions',len(obstructions),flush=True)
r=dict(small_exact_cover=small,large_binary_deadlines=large,scalable=families,fpt_shortcut_obstructions=obstructions,cpu_seconds=time.process_time()-start)
Path(__file__).with_name('audit_results.json').write_text(json.dumps(r,indent=2));print('CPU seconds',r['cpu_seconds'])
