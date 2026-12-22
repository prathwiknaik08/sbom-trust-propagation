import csv
from statistics import mean

def read(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f))

old, new = read('reference.csv'), read('results.csv')
assert len(old) == len(new) == 15
for a,b in zip(old,new):
    assert all(b[key] == value for key,value in a.items()), (a,b)
print('All 15 reference rows reproduced.')
for n in ('1000','10000','100000'):
    rows = [r for r in new if r['nodes']==n]
    print(n, 'nodes; k =', rows[0]['k'])
    for key in ('all_replaced','nonleaf_replaced','all_alt_delta_replaced',
                'nonleaf_alt_delta_replaced','upstream_top_leaves',
                'alt08_top_leaves','alt02_top_leaves'):
        print(key, '%.2f%%' % mean(100*int(r[key])/int(r['k']) for r in rows))
