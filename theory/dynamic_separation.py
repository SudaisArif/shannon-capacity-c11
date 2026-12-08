"""Exact node-specific compatibility, followed by terminal-only augmentation.

The upstream certificate is data; no upstream executable is imported.
Written independently during this research attempt.
"""
import json
from pathlib import Path
from itertools import product, combinations
from math import prod
from decimal import Decimal, localcontext

HERE = Path(__file__).resolve().parent

def conflicts(a, b, rels):
    return all(not r[x][y] for x,y,r in zip(a,b,rels))

def base_conflict(a,b,n,d):
    return all(((a//n**i-b//n**i)%n) in (0,1,n-1) for i in range(d))

def analyze(cert, check_global=True):
    A=len(cert['sep']); global_sep=cert['sep']
    weights={}; separation={}; dimensions={}; stats=[]
    for name,rows in cert['bases'].items():
        weights[name]=list(map(len, rows)); dimensions[name]=cert['base_dimension']
        for row in rows:
            for x,y in combinations(row,2):
                assert not base_conflict(x,y,cert['n'],cert['base_dimension'])
        separation[name]=[[not any(base_conflict(x,y,cert['n'],cert['base_dimension'])
                                  for x in row for y in other) for other in rows]
                          for row in rows]
    for node in cert['nodes']:
        name=node['name']; children=node['children']; rows=cert['tables'][node['table']]
        rels=[separation[x] for x in children]
        ws=[weights[x] for x in children]
        supported=[[tuple(x) for x in row if all(w[a]>0 for w,a in zip(ws,x))] for row in rows]
        for row in supported:
            assert len(set(row))==len(row)
            for x,y in combinations(row,2):
                assert not conflicts(x,y,rels), (name,x,y)
        weights[name]=[sum(prod(w[a] for w,a in zip(ws,x)) for x in row) for row in supported]
        dimensions[name]=sum(dimensions[x] for x in children)
        local=[[not any(conflicts(x,y,rels) for x in row for y in other) for other in supported]
               for row in supported]
        separation[name]=local
        improvements=[(a,b) for a in range(len(rows)) for b in range(a+1,len(rows))
                      if weights[name][a] and weights[name][b] and local[a][b] and not global_sep[a][b]]
        if len(rows)==A and check_global:
            for a in range(A):
                for b in range(A):
                    assert not global_sep[a][b] or local[a][b],(name,a,b)
        stats.append({'node':name, 'dimension':dimensions[name],
                      'support':sum(x>0 for x in weights[name]),
                      'extra_separated_supported_pairs':improvements})
    assert weights[cert['root']][0]==int(cert['M'])
    return weights,separation,dimensions,stats

def augment_terminal(cert, weights, separation):
    root=cert['nodes'][-1]; children=root['children']; rows=cert['tables'][root['table']]
    rels=[separation[x] for x in children]; ws=[weights[x] for x in children]
    existing=[tuple(x) for x in rows[0]]
    A=len(cert['sep']); q=len(children)
    inv=[[0]*A for _ in range(q)]
    def add(x,index):
        for i,label in enumerate(x):
            for a in range(A):
                if not rels[i][a][label]: inv[i][a] |= 1<<index
    for j,x in enumerate(existing):add(x,j)
    supports=[[i for i,w in enumerate(weights[name]) if w] for name in children]
    seen=set(existing); candidates=[]
    for x in product(*supports):
        if x not in seen:
            hit=inv[0][x[0]]
            for i in range(1,q):hit &= inv[i][x[i]]
            if not hit:candidates.append((prod(w[a] for w,a in zip(ws,x)),x))
    candidates.sort(reverse=True)
    accepted=[]
    for weight,x in candidates:
        if all(not conflicts(x,y,rels) for _,y in accepted):
            accepted.append((weight,x));add(x,len(existing)+len(accepted)-1)
    return candidates,accepted

def main():
    cert=json.loads((HERE/'c11_baseline.json').read_text())
    weights,sep,dims,stats=analyze(cert)
    candidates, accepted=augment_terminal(cert,weights,sep)
    M=int(cert['M']); new=M+sum(w for w,_ in accepted)
    result={'scope':'Exact node-specific separation and terminal-only greedy augmentation',
            'baseline_M':str(M),'dimension':cert['dimension'], 'candidate_count':len(candidates),
            'accepted':[{'weight':str(w),'tuple':x} for w,x in accepted], 'new_M':str(new),'nodes':stats}
    with localcontext() as ctx:
        ctx.prec=70
        result['baseline_root']=str(Decimal(M)**(Decimal(1)/cert['dimension']))
        result['new_root']=str(Decimal(new)**(Decimal(1)/cert['dimension']))
    (HERE/'dynamic_separation_result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='nodes'},indent=2))
    print('Additional supported separation pairs:',sum(len(x['extra_separated_supported_pairs']) for x in stats))
    for x in stats:
        if x['extra_separated_supported_pairs']:print(x['node'],x['extra_separated_supported_pairs'])

if __name__=='__main__':main()
