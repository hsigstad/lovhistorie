"""Count applicator rows whose instruction adds a NEW unit ('nytt annet punktum skal lyde') but whose row replaces."""
import json, re
from collections import Counter
from source.parse import pipeline, ledd_apply
NEW = re.compile(r"\bnye?t?t?\s+(?:(første|fyrste|1\.)|[a-zæøå]+)?\s*(punktum|ledd|nr\.?|bokstav)\b", re.I)
apps = ledd_apply.load_applications()
laws = sorted({k[0] for k in apps})
c = Counter(); ex = []
for dk in laws:
    for o in pipeline.load_ops("lov/" + dk):
        r = apps.get((dk, ledd_apply.op_key(dk, o.get("instruction"), o.get("new_text"))))
        if not r: continue
        ins = o.get("instruction") or ""
        m = NEW.search(ins)
        if not m: continue
        same = r.get("span_start_anchor") == r.get("span_end_anchor")
        c[(r["op_kind"], same, bool(m.group(1)), len(re.findall(r"lyde", ins)))] += 1
        if r["op_kind"] == "replace" and len(ex) < 15: ex.append((dk, ins[:120], same))
for k, v in sorted(c.items(), key=lambda x: -x[1]): print(k, v)
for e in ex: print(e)
