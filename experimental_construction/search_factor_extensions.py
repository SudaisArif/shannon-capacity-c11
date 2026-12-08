"""Exact local extension search on LaVerdi's pinned 700-coordinate construction.

This research code uses the published certificate as data. It tests whether a
single physical factor in one side-book rectangle can be augmented by a point,
while retaining separation from every other rectangle. No novelty is assumed.
"""
from pathlib import Path
from itertools import product
import json,gzip,time

HERE=Path(__file__).resolve().parent
UP=HERE/'upstream_laverdi'
ALPHABET='BNADOHVZ'
N=7**5
FULL=(1<<N)-1

def load(path):
    raw=path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix=='.gz' else raw)

def bits(mask):
    while mask:
        bit=mask&-mask
        yield bit.bit_length()-1
        mask-=bit

def geometry():
    coords=[tuple((x//7**i)%7 for i in range(5)) for x in range(N)]
    near=[]
    for x in coords:
        ids=[0]
        for i,a in enumerate(x):
            ids=[q+((a+t)%7)*7**i for q in ids for t in (-1,0,1)]
        near.append(sum(1<<q for q in ids))
    return coords,near

def setup():
    cert=load(UP/'candidate_cert.json')
    seed=load(UP/'upstream/data/bpz_seed.json')
    codes=load(UP/'upstream/data/side_codes.json.gz')
    coords,near=geometry()
    def neighborhood(xs):
        out=0
        for x in xs: out|=near[x]
        return out
    H,V=neighborhood(seed['PH']),neighborhood(seed['PV'])
    O=[x[0] for x in seed['private_pairs']]
    N0=[x for x in seed['X'] if not ((H|V)>>x)&1]
    A=[x for x in seed['X'] if (V>>x)&1]
    D=[x for x in seed['X'] if (H>>x)&1]
    Z=[x for x in N0 if x not in (4092,15643)]+[6494,15685]
    F=[[x for x in seed['I0'] if x not in set(O)],N0,A,D,O,seed['PH'],seed['PV'],Z]+cert['factors']
    pm=[sum(1<<x for x in f) for f in F]
    nm=[neighborhood(f) for f in F]
    sep=[[not(nm[a]&pm[b]) for b in range(len(F))] for a in range(len(F))]
    rows={int(k):[[ALPHABET.index(x) for x in w] for w in val] for k,val in codes.items()}
    for k in rows:
        for i,j,a in cert['edits'][str(k)]:rows[k][i][j]=a
    return cert,F,rows,coords,near,nm,sep

def scan(cert,F,rows,coords,near,nm,sep):
    cache={}; attempts=0; candidates=[]
    for k,book in rows.items():
        n=len(book); nf=len(F)
        cols=[[0]*nf for _ in range(k)]
        for i,row in enumerate(book):
            for j,a in enumerate(row):cols[j][a]|=1<<i
        con=[[sum(cols[j][b] for b in range(nf) if not sep[a][b]) for a in range(nf)] for j in range(k)]
        for i,row in enumerate(book):
            prefix=[(1<<n)-1]
            for j,a in enumerate(row):prefix.append(prefix[-1]&con[j][a])
            suffix=(1<<n)-1
            for j in range(k-1,-1,-1):
                blockers=prefix[j]&suffix&~(1<<i)
                req=sum(1<<b for b in range(nf) if blockers&cols[j][b])
                key=(row[j],req)
                if key not in cache:
                    forbidden=nm[row[j]]
                    for b in bits(req):forbidden|=nm[b]
                    cache[key]=FULL&~forbidden
                if cache[key]:
                    candidates.append({'book':k,'row':i,'column':j,'factor':row[j],
                                       'required_factors':list(bits(req)),
                                       'addable_points':list(bits(cache[key]))})
                suffix&=con[j][row[j]]
                attempts+=1
        print('book',k,'positions',attempts,'unique_constraints',len(cache),'extensions',len(candidates),flush=True)
    return {'positions':attempts,'unique_constraints':len(cache),'extensions':candidates}

if __name__=='__main__':
    start=time.time(); data=setup(); report=scan(*data)
    report['elapsed_seconds']=time.time()-start
    (HERE/'factor_extension_scan.json').write_text(json.dumps(report,indent=2)+'\n')
    print('DONE',report['positions'],len(report['extensions']),report['elapsed_seconds'])
