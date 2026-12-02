"""Exact event-sweep Position Matching, binary-encoded values.
Uses ordinary dicts; deterministic worst-case analysis uses balanced trees.
No enumeration of numerical horizon. Returns (primary,deadline,target) triples.
"""
from collections import Counter,defaultdict

def solve_pm(D,T):
    n=len(D)
    if len(T)!=n or len(set(T))!=n:raise ValueError('distinct targets required')
    if not n:return []
    D=sorted(D);T=sorted(T);A=[]
    for d in reversed(D):A.append(min(d,A[-1]-1) if A else d)
    A=A[::-1];aset=set(A);m=Counter(D)
    checks=defaultdict(list)
    for i,t in enumerate(T):
        z=t-1;checks[z//2].append((z,i))
    events=sorted(aset|set(m)|set(checks));layers=[{():None}];Q=P=0
    for x in events:
        Q+=m[x];P+=x in aset;layer={}
        for state in layers[-1]:
            e=sum(d==x for a,d in state)
            live=tuple((a,d) for a,d in state if d>x)
            r=m[x]-e
            if x not in aset:opts=[None] if r==0 else []
            elif r==1:opts=[x]
            elif r==0:opts=[d for d in m if d>x and sum(v==d for a,v in live)<m[d]]
            else:opts=[]
            for d in opts:
                edge=None if d is None else (x,d)
                nxt=live+((edge,) if edge is not None and d>x else ())
                assert len(nxt)==P-Q
                if all(Q+sum(a+v<=z for a,v in nxt)<=i for z,i in checks[x]):
                    layer.setdefault(nxt,(state,edge))
        if not layer:return None
        layers.append(layer)
    state=();edges=[]
    for layer in layers[:0:-1]:
        state,edge=layer[state]
        if edge is not None:edges.append(edge)
    edges.sort(key=sum)
    triples=[(a,d,t) for (a,d),t in zip(edges,T)]
    assert len(triples)==n and all(a<=d and a+d>=t for a,d,t in triples)
    return triples
