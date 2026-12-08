"""Exact two-vertex substitutions in factors of size at most 26 in physical factors of pinned C7 side books.

Search only; exported candidates must pass the unmodified upstream verifier.
The objective is the exact mass of the published outer rectangle construction.
"""
from search_factor_extensions import *
from math import prod
from itertools import combinations
from decimal import Decimal, localcontext

def mass(counts):
    r=load(UP/'upstream/data/rectangles.json.gz')
    rules=load(UP/'upstream/data/rules.json')
    labels='BNADOHV'; flip={'A':'D','D':'A','H':'V','V':'H'}
    seed=dict(zip(labels,[359,322,19,26,8,8,8]))
    def rule(name,fs):
        return {a:sum(prod(fs[i][v] for i,v in enumerate(w)) for w in rules[name][a]) for a in labels}
    nodes=[]; widths=[]
    for rec in r['nodes']:
        op,*args=rec
        if op=='b': s=seed.copy(); width=5
        elif op=='f':
            a=args[0];s={c:nodes[a][flip.get(c,c)] for c in labels}; width=widths[a]
        else:
            l,rr=args[:2];a,b=nodes[l],nodes[rr];s=rule('S2a',[a,b]);width=widths[l]+widths[rr]
            if op=='h':
                source,hm,vm=args[2:];x=nodes[source]
                def side(mode):
                    return (a['N']+a['A']+a['D'],a['A']+a['D']) if mode=='own' else tuple(map(int,counts[str(widths[l]//5)]))
                jh,qh=side(hm);jv,qv=side(vm)
                s['N']=x['N']*b['N']+qh*b['D']+qv*b['A']
                s['A']=x['A']*b['N']+(jh-qh)*b['D']
                s['D']=x['D']*b['N']+(jv-qv)*b['A']
        nodes.append(s);widths.append(width)
    reps=[nodes[q[0]] if len(q)==1 else rule('S3b',[nodes[i] for i in q]) for q in r['representations']]
    weights=[reps[i][a] for i,a in r['tokens']]
    tail=[prod(weights[x] for x in t) for t in r['tail_triples']]
    tw=[sum(tail[t] for t in temp) for temp in r['templates']]
    return sum(prod(weights[x] for x in p[:7])*tw[p[7]] for p in r['parents'])

def optimize(data):
    cert,F,books,coords,near,nm,sep=data
    baseline=mass(cert['sideCounts']);assert baseline==int(cert['M'])
    basecat=[]
    even=nm[1];odd=nm[2]|nm[3]
    for a,b,c,d,e in coords:
        y=a+7*((2-c)%7)+49*e+343*b+2401*((2-d)%7)
        basecat.append(((even>>y)&1)+2*((odd>>y)&1))
    catmasks=[sum(1<<i for i,c in enumerate(basecat) if c==j) for j in range(4)]
    feat=[(0,0,0),(1,1,1),(1,1,-1),(1,0,0)]
    W=[(len(f),*(sum(feat[basecat[x]][j] for x in f) for j in range(3))) for f in F]
    removal=[]
    for f in F:
        opts=[]
        if len(f)<=26:
            ownmask=sum(1<<x for x in f)
            for x,y in combinations(f,2):
                forbidden=0
                for z in f:
                    if z not in (x,y):forbidden|=near[z]
                opts.append((x,y,forbidden|ownmask))
        removal.append(opts)
    cache={}; bests={}; positive=0
    for k,book in books.items():
        n=len(book);nf=len(F);cols=[[0]*nf for _ in range(k)]
        for i,row in enumerate(book):
            for j,a in enumerate(row):cols[j][a]|=1<<i
        con=[[sum(cols[j][b] for b in range(nf) if not sep[a][b]) for a in range(nf)] for j in range(k)]
        best=None
        for i,row in enumerate(book):
            prefix=[(1<<n)-1]
            for j,a in enumerate(row):prefix.append(prefix[-1]&con[j][a])
            suffix=(1<<n)-1
            for j in range(k-1,-1,-1):
                f=row[j];blockers=prefix[j]&suffix&~(1<<i)
                req=sum(1<<b for b in range(nf) if blockers&cols[j][b]);key=(f,req)
                if key not in cache:
                    forbidden=0
                    for b in bits(req):forbidden|=nm[b]
                    allowed=FULL&~forbidden
                    opts={}
                    for x,y,rest_forbidden in removal[f]:
                        possible=allowed&~rest_forbidden
                        if possible.bit_count()<2:continue
                        ps=list(bits(possible))
                        for pi,p in enumerate(ps):
                            for q in ps[:pi]:
                                if (near[p]>>q)&1:continue
                                delta=tuple(feat[basecat[p]][z]+feat[basecat[q]][z]
                                            -feat[basecat[x]][z]-feat[basecat[y]][z] for z in range(3))
                                if any(delta):opts.setdefault(delta,((x,y),(p,q)))
                    cache[key]=opts
                if cache[key]:
                    others=row[:j]+row[j+1:]
                    u,v,d=(prod(W[a][t] for a in others) for t in (1,2,3))
                    for (du,dv,dd),(x,y) in cache[key].items():
                        delta2=-2*u*du+v*dv-d*dd
                        assert delta2%2==0
                        delta=delta2//2
                        if delta>0:
                            positive+=1
                            if best is None or delta>best['delta_Q']:
                                best={'book':k,'row':i,'column':j,'old_factor':f,
                                      'remove':x,'add':y,'delta_Q':delta,'required_factors':list(bits(req))}
                suffix&=con[j][row[j]]
        if best:
            counts={k:list(v) for k,v in cert['sideCounts'].items()}
            counts[str(k)][1]=str(int(counts[str(k)][1])+best['delta_Q'])
            best['mass']=str(mass(counts));best['mass_gain']=str(int(best['mass'])-baseline)
            bests[k]=best
        print('book',k,'best',best,'contexts',len(cache),'positive',positive,flush=True)
    report={'baseline_mass':str(baseline),'context_count':len(cache),'positive_moves':positive,'best_by_book':bests}
    (HERE/'two_swap_report.json').write_text(json.dumps(report,indent=2)+'\n')
    if bests:
        best=max(bests.values(),key=lambda x:int(x['mass']))
        out=json.loads(json.dumps(cert));k=str(best['book'])
        newfactor=[x for x in F[best['old_factor']] if x not in best['remove']]+list(best['add'])
        fi=8+len(out['factors']);out['factors'].append(newfactor)
        out['edits'][k].append([best['row'],best['column'],fi])
        out['sideCounts'][k][1]=str(int(out['sideCounts'][k][1])+best['delta_Q'])
        out['M']=best['mass']
        with localcontext() as ctx:
            ctx.prec=100;r=(Decimal(out['M']).ln()/700).exp()
            root=str(r)[:32];out['root']=root
        (HERE/'candidate_two_swap.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
        print('CANDIDATE ROOT',out['root'],flush=True)

if __name__=='__main__':
    start=time.time();optimize(setup());print('ELAPSED',time.time()-start)
