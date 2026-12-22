"""Run python3 study.py with Python 3.9+ in this directory."""
import csv
import random
from statistics import mean
from upstream import _propagate

def upstream(d, children, delta, alpha=.4):
    return _propagate(d, children, alpha, delta, 20)[0]

def alternative(d, children, delta, alpha=.4):
    """DAG inputs in child-first insertion order. All dependencies are scored.
    Interpolate each child's direct and effective trust before aggregating.
    The residual weight stays with the child. Keep upstream rounding.
    """
    e = {}
    for v, direct in d.items():
        deps = children.get(v, [])
        if not deps:
            e[v] = direct
            continue
        signals = [(1-delta)*d[c] + delta*e[c] for c in deps]
        inherited = sum(signals) / len(signals)
        e[v] = round(alpha*direct + (1-alpha)*inherited, 2)
    return e

def checks():
    children = {'A':['B'], 'B':['C']}
    d = {'C':10., 'B':0., 'A':0.}
    for delta in [.2,.8]:
        assert upstream(d, children, delta) == {'A':3.6,'B':6.,'C':10.}
    assert upstream(d, children, .8, .6)['A'] == 1.6
    assert alternative(d, children, .2)['A'] == .72
    assert alternative(d, children, .8)['A'] == 2.88
    assert alternative(d, children, 1.) == upstream(d, children, .8)
    assert alternative(d, children, 0.)['A'] == 0.
    print('Chain checks passed: upstream 3.60/3.60, alternative 0.72/2.88')

def graph(n, seed):
    rng = random.Random(seed)
    width = n//8
    edges = [(v, c) for v in range(width,n)
             for c in rng.sample(range((v//width-1)*width, (v//width)*width),3)]
    rng.shuffle(edges)
    children = {}
    for v,c in edges:
        children.setdefault(v,[]).append(c)
    return {v:round(rng.uniform(0,10),2) for v in range(n)}, children

def top(values, nodes, k):
    return set(sorted(nodes, key=lambda v:(values[v],v))[:k])

def main():
    checks()
    with open('results.csv','w',newline='') as f:
        out = csv.writer(f)
        out.writerow('nodes seed upstream_delta_changes alt_delta_changes changed_at_08 k all_replaced nonleaf_replaced nonleaf_alt_delta_replaced all_alt_delta_replaced upstream_top_leaves alt08_top_leaves alt02_top_leaves'.split())
        for n in (1000,10000,100000):
            k = n//100
            for seed in (42,123,456,789,2026):
                d,g = graph(n,seed)
                a = upstream(d,g,.2)
                b = upstream(d,g,.8)
                x = alternative(d,g,.2)
                y = alternative(d,g,.8)
                def changes(p,q):
                    return sum(p[v]!=q[v] for v in d)
                def replaced(p,q,nodes):
                    return len(top(p,nodes,k)-top(q,nodes,k))
                row=[n,seed,changes(a,b),changes(x,y),changes(b,y),k,
                     replaced(b,y,d),replaced(b,y,g),replaced(x,y,g),replaced(x,y,d),
                     *[sum(v not in g for v in top(model,d,k)) for model in (b,y,x)]]
                print(*row,flush=True)
                out.writerow(row)
                f.flush()

if __name__ == '__main__':
    main()
