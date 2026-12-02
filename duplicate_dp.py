from collections import Counter

def solve(deadlines, stats=None):
    d=sorted((v,i) for i,v in enumerate(deadlines)); original_n=len(d)
    removed=[]
    while d and d[-1][0]>=2*len(d):removed.append(d.pop())
    n=len(d); out=[]
    if n:
        D=[v for v,i in d]; A=[0]*n; bound=2*n+1
        for i in range(n-1,-1,-1):A[i]=bound=min(D[i],bound-1)
        if A[0]<=0:return None
        aset=set(A); assert set(D)<=aset
        T=sorted(set(range(1,2*n+1))-aset); m=Counter(D); k=n-len(m)
        Q=P=0; targets=set(T); prefix=[0]
        for v in range(1,4*n+2):prefix.append(prefix[-1]+(v in targets))
        layers=[{():None}]; maxstates=1; transitions=0
        for x in range(1,2*n+1):
            Q+=m[x];P+=int(x in aset);nextlayer={}
            for state in layers[-1]:
                ends=sum(v==x for u,v in state)
                if ends>m[x]:continue
                live=tuple(e for e in state if e[1]>x)
                need=m[x]-ends
                if x not in aset:options=[None] if need==0 else []
                elif need==1:options=[x]
                elif need==0:options=[v for v in m if v>x and sum(w==v for u,w in live)<m[v]]
                else:options=[]
                for v in options:
                    edge=None if v is None else (x,v)
                    new=live+((edge,) if v is not None and v>x else ())
                    transitions+=1
                    assert len(new)==P-Q and len(new)<=k
                    if any(Q+sum(u+w<=z for u,w in new)>prefix[z] for z in (2*x,2*x+1)):continue
                    if new not in nextlayer:nextlayer[new]=(state,edge)
            layers.append(nextlayer);maxstates=max(maxstates,len(nextlayer))
            if not nextlayer:
                if stats is not None:stats.update(n=n,k=k,maxstates=maxstates,transitions=transitions)
                return None
        assert () in layers[-1]
        state=(); edges=[]
        for layer in layers[:0:-1]:
            state,edge=layer[state]
            if edge is not None:edges.append(edge)
        assert len(edges)==n
        edges.sort(key=lambda e:sum(e));out=[-1]*(2*n);ids={v:[] for v in m}
        for v,i in d:ids[v].append(i)
        for (a,v),t in zip(edges,T):
            assert a<=v and a+v>=t
            i=ids[v].pop();out[a-1]=out[t-1]=i
        if stats is not None:stats.update(n=n,k=k,maxstates=maxstates,transitions=transitions)
    for v,i in reversed(removed):out.extend([i,i])
    assert len(out)==2*original_n
    return out

def verify(d,s):
    if s is None:return False
    if len(s)!=2*len(d) or Counter(s)!=Counter({i:2 for i in range(len(d))}):return False
    for i,v in enumerate(d):
        a,b=[j for j,x in enumerate(s,1) if x==i]
        if a>v or b-a>v:return False
    return True
