"""Classify what the applicator's edits DO, per changed provision (vs today's text).

Usage: python scratchpad/applicator_edits.py AB_ON.json AB_OFF.json OUT.json
For each provision whose similarity changed between on/off, reconstruct it both ways and split the
texts into sentence-ish units. ADDED = units only in 'on'; REMOVED = units only in 'off'. A unit is
'in truth' if it fuzzily matches (sim >= 0.85) some unit of the current text. A correct edit adds
truth units and removes non-truth (superseded) units; a mislocation removes truth units / adds
units the truth lacks.
"""
import json
import re
import sys
from pathlib import Path

from source.parse import pipeline, ledd_apply
from source.eval import gate, metrics

on, off = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
REAL = ledd_apply.APPLICATIONS


def units(t):
    return [u.strip() for u in re.split(r"(?<=[.;:])\s+|\n+", t or "") if len(u.strip()) >= 25]


def in_truth(u, tunits):
    return any(metrics.similarity(u, v) >= 0.85 for v in tunits)


def recon(law, apps_on):
    ledd_apply.APPLICATIONS = REAL if apps_on else Path("/nonexistent.jsonl")
    ledd_apply.reset_cache()
    return pipeline.reconstruct(law)[0]


out = {}
for dk in on:
    changed = [p for p in on[dk]["today"] if p in off[dk]["today"]
               and abs(on[dk]["today"][p] - off[dk]["today"][p]) > 1e-4]
    if not changed:
        continue
    law = "lov/" + dk
    r_on, r_off = recon(law, True), recon(law, False)
    cur = gate.current_provisions(dk)
    for p in changed:
        uo, uf, tu = units(r_on.get(p, "")), units(r_off.get(p, "")), units(cur.get(p, ""))
        so, sf = set(uo), set(uf)
        added = [u for u in uo if u not in sf]
        removed = [u for u in uf if u not in so]
        # pair a removed unit with its edited version (sim >= 0.85) -> MODIFIED; judge by closeness to truth
        mod_better = mod_worse = 0
        used = set()
        pure_removed = []
        for u in removed:
            best = max(((metrics.similarity(u, a), j) for j, a in enumerate(added) if j not in used), default=(0, None))
            if best[0] >= 0.85:
                used.add(best[1])
                a = added[best[1]]
                bt_old = max((metrics.similarity(u, v) for v in tu), default=0)
                bt_new = max((metrics.similarity(a, v) for v in tu), default=0)
                if bt_new > bt_old + 1e-3: mod_better += 1
                elif bt_new < bt_old - 1e-3: mod_worse += 1
            else:
                pure_removed.append(u)
        pure_added = [a for j, a in enumerate(added) if j not in used]
        out[f"{dk} {p}"] = {
            "delta": round(on[dk]["today"][p] - off[dk]["today"][p], 4),
            "mod_better": mod_better, "mod_worse": mod_worse,
            "added_true": sum(in_truth(u, tu) for u in pure_added), "added_false": sum(not in_truth(u, tu) for u in pure_added),
            "removed_true": sum(in_truth(u, tu) for u in pure_removed), "removed_false": sum(not in_truth(u, tu) for u in pure_removed),
            "ex_removed_true": [u[:160] for u in pure_removed if in_truth(u, tu)][:2],
            "ex_added_false": [u[:160] for u in pure_added if not in_truth(u, tu)][:2],
            "len_on": len(r_on.get(p, "")), "len_off": len(r_off.get(p, "")), "len_cur": len(cur.get(p, "")),
        }
json.dump(out, open(sys.argv[3], "w"))
print("done", len(out))
