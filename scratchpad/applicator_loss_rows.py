"""For each dev provision the applicator moves from >=tau to <tau: print the ops that fired on it (row + instruction + payload)."""
import json
from source.parse import pipeline, ledd_apply, replay
from source.eval import gate, metrics
CASES = [("1982-12-17-86","§5b"),("1982-12-17-86","§11"),("1997-06-13-44","§3-6"),("1997-06-13-44","§6-14"),
         ("2007-06-29-75","§5-5a"),("2007-06-29-75","§19-3"),("1959-10-23-3",None)]
apps = ledd_apply.load_applications()
for dk, para in CASES:
    ops = pipeline.load_ops("lov/"+dk)
    for o in ops:
        if para and o.get("para") != para: continue
        k = ledd_apply.op_key(dk, o.get("instruction"), o.get("new_text"))
        r = apps.get((dk, k)) if isinstance(apps, dict) else None
        if r is None: continue
        print(f"== {dk} {o.get('para')} {o.get('date')} {o.get('act')}")
        print("  INSTR:", (o.get("instruction") or "")[:300].replace("\n"," "))
        print("  NEW  :", (o.get("new_text") or "")[:300].replace("\n"," "))
        print("  ROW  :", {k2: (v[:80] if isinstance(v,str) else v) for k2,v in r.items() if k2 not in ("op_key","target_law")})
