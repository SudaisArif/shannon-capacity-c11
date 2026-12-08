"""Search additions to nonempty internal rows preserving exact node relations.
Does not modify the stable terminal-only certificate.
"""
import json
import sys
from pathlib import Path
from itertools import product
from math import prod
from decimal import Decimal, localcontext
import dynamic_separation as d

def additions(node,cert,weights,sep):
    children=node['children'];rows=cert['tables'][node['table']]
    q=len(children);A=len(cert['sep']);rels=[sep[ch] for ch in children]
    ws=[weights[ch] for ch in children]; ownsep=sep[node['name']]
    supports=[[a for a,w in enumerate(v) if w] for v in ws]
    tuples=list(product(*supports))
    proposals=[]
    for rowid,row in enumerate(rows):
        if not weights[node['name']][rowid]:continue
        constraints=[tuple(x) for b,r in enumerate(rows) if b==rowid or ownsep[rowid][b] for x in r
                     if all(w[a]>0 for w,a in zip(ws,x))]
        inv=[[0]*A for _ in range(q)]
        for j,x in enumerate(constraints):
            for i,label in enumerate(x):
                for a in range(A):
                    if not rels[i][a][label]:inv[i][a]|=1<<j
        for x in tuples:
            hit=inv[0][x[0]]
            for i in range(1,q):hit &= inv[i][x[i]]
            if not hit:
                proposals.append((prod(w[a] for w,a in zip(ws,x)),rowid,x))
    proposals.sort(reverse=True)
    accepted=[]
    for weight,row,x in proposals:
        if all(not d.conflicts(x,y,rels) for _,b,y in accepted if b==row or ownsep[row][b]):
            accepted.append((weight,row,x))
    return accepted,len(proposals)

def main():
    cert=json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv)>1 else json.loads((d.HERE/'c11_dynamic_candidate.json').read_text())
    old=int(cert['M']); original=cert['M']; logs=[]
    weights,sep,dims,stats=d.analyze(cert,check_global=False)
    for node in cert['nodes'][:-1]:
        found,nprop=additions(node,cert,weights,sep)
        if found:
            for w,a,x in found:cert['tables'][node['table']][a].append(list(x))
            # Recompute weights independently of the stale asserted total.
            tmpweights={k:list(map(len,v)) for k,v in cert['bases'].items()}
            for v in cert['nodes']:
                tmpweights[v['name']]=[sum(prod(tmpweights[ch][a] for ch,a in zip(v['children'],x)) for x in row)
                                       for row in cert['tables'][v['table']]]
            cert['M']=str(tmpweights[cert['root']][0])
            w2,s2,di,st=d.analyze(cert,check_global=False)
            # Every off-diagonal relation is unchanged if supported rows only grow.
            for name in sep:
                assert sep[name]==s2[name],name
            weights,sep=w2,s2
            logs.append({'node':node['name'],'proposals':nprop,'accepted':[{'row':a,'tuple':x,'weight':str(w)} for w,a,x in found], 'M':cert['M']})
            print(node['name'],nprop,len(found),flush=True)
    cands,terminal=d.augment_terminal(cert,weights,sep)
    for w,x in terminal:cert['tables'][cert['nodes'][-1]['table']][0].append(list(x))
    cert['M']=str(int(cert['M'])+sum(w for w,x in terminal))
    d.analyze(cert,check_global=False)
    cert['incumbent_M']=original
    cert['incumbent_dimension']=cert['dimension']
    scale=10**30
    lo,hi=0,cert['n']*scale+1
    target=int(cert['M'])*scale**cert['dimension']
    while hi-lo>1:
        mid=(lo+hi)//2
        if mid**cert['dimension']<target:lo=mid
        else:hi=mid
    cert['Lnum']=str(lo);cert['Lden']=str(scale)
    result={'baseline_M':original,'new_M':cert['M'],'internal_changes':logs,'terminal_added':[x for _,x in terminal]}
    with localcontext() as ctx:
        ctx.prec=70;result['root']=str(Decimal(cert['M'])**(Decimal(1)/cert['dimension']))
    (d.HERE/('sparks_internal_augmentation_result.json' if len(sys.argv)>1 else 'internal_augmentation_result.json')).write_text(json.dumps(result,indent=2)+'\n')
    (d.HERE/('sparks_internal_candidate.json' if len(sys.argv)>1 else 'c11_internal_candidate.json')).write_text(json.dumps(cert,separators=(',',':'))+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
