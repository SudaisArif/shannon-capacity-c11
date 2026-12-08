"""Direct physical-word audit of the small six-dimensional C11 DAG nodes.

Uses no verifier or search imports and does not trust the supplied label
separation matrix. Expands all rectangular unions in the first 6D node and
checks actual words by enumerating their 3^6 closed-neighborhood points.
"""
import json,time
from pathlib import Path
from itertools import product

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent

def main():
    start=time.time()
    cert=json.loads((ROOT/'theory/sparks_internal_candidate.json').read_text())
    n=cert['n']; d=cert['base_dimension']; B=cert['bases']['v']
    # Decode using repeated divmod, independently of the verifier's pairwise rule.
    def coords(x):
        out=[]
        for _ in range(d):x,a=divmod(x,n);out.append(a)
        assert x==0
        return tuple(out)
    families=[list(map(coords,f)) for f in B]
    reports=[]
    for node in cert['nodes']:
        if node['name']!='n1':continue
        assert node['children']==['v','v']
        for label,rects in enumerate(cert['tables'][node['table']]):
            words=set(); sum_of_products=0
            for a,b in rects:
                part={x+y for x,y in product(families[a],families[b])}
                assert len(part)==len(families[a])*len(families[b])
                assert words.isdisjoint(part),('overlapping physical rectangles',label)
                words.update(part);sum_of_products+=len(part)
            assert len(words)==sum_of_products
            if not words:continue
            # Checking a neighborhood against the whole set includes equal words.
            for word in words:
                hood=product(*[tuple((a+t)%n for t in (-1,0,1)) for a in word])
                for other in hood:
                    assert other==word or other not in words,('physical confusion',label,word,other)
            reports.append({'node':node['name'],'label':label,'physical_words':len(words),
                            'neighborhood_points_checked':len(words)*3**(2*d)})
    report={'certificate':'theory/sparks_internal_candidate.json',
            'direct_physical_expansion':True,'valid':True,'families':reports,
            'total_physical_words':sum(x['physical_words'] for x in reports),
            'total_neighborhood_points':sum(x['neighborhood_points_checked'] for x in reports),
            'elapsed_seconds':time.time()-start,
            'limitation':'Direct expansion checks n1 only, not the enormous213Droot; full root uses exact recursive proof.'}
    (HERE/'c11_physical_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
