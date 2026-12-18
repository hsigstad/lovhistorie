"""Compare two applicator_ab.py outputs per provision: python scratchpad/applicator_ab_compare.py A.json B.json"""
import json, sys
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2]))
for key in ("today", "y2005"):
    better = worse = gain = loss = 0; ds = []
    for dk in a:
        t = a[dk]["tau"]
        for p, sa in a[dk].get(key, {}).items():
            sb = b.get(dk, {}).get(key, {}).get(p)
            if sb is None or abs(sa - sb) < 1e-4: continue
            ds.append(sb - sa); better += sb > sa; worse += sb < sa
            gain += sa < t <= sb; loss += sb < t <= sa
    n = sum(len(a[dk].get(key, {})) for dk in a)
    print(key, f"changed {len(ds)} better {better} worse {worse} | over-tau +{gain} -{loss} net {gain - loss} | "
               f"mean over all {sum(ds) / max(n, 1) * 100:+.2f}pp (n={n})")
