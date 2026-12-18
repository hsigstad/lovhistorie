"""A/B the ledd applicator (data/applications.jsonl) per provision, on today's text and on the 2005 CD gold.

Usage: python scratchpad/applicator_ab.py on|off OUT.json
Scores every statutory provision of every law that has application rows: similarity of the reconstruction
to (a) the current NLOD text (as_of today) and (b) the 2005 Lovdata-CD gold (as_of 2005-12-31, only
provisions with a real gold body). 'off' points ledd_apply at a missing file, so replay just flags those ops.
"""
import json
import sys
from pathlib import Path

from source.parse import pipeline, ledd_apply
from source.eval import gate, metrics
from source.eval.pit_corpus import GOLD_DIR, _is_title_only

mode, out = sys.argv[1], sys.argv[2]
if mode == "off":
    ledd_apply.APPLICATIONS = Path("/nonexistent/applications.jsonl")
ledd_apply.reset_cache()
laws = sorted({json.loads(l)["target_law"] for l in open("data/applications.jsonl")})
res = {}
for i, dk in enumerate(laws):
    law = "lov/" + dk
    rec = {"tau": gate.TAU_OCR if pipeline.is_ocr_base(law) else gate.TAU, "today": {}, "y2005": {}}
    cur = gate.current_provisions(dk) or {}
    try:
        recon = gate.reconstruct_current(law)[0]
        for p, t in cur.items():
            if t and not metrics.is_convention_annex(p):
                rec["today"][p] = round(metrics.similarity(recon.get(p, ""), t), 4)
    except Exception as e:
        rec["err_today"] = repr(e)[:120]
    gp = GOLD_DIR / f"{dk}.json"
    if gp.exists():
        gold = json.load(open(gp, encoding="utf-8"))
        try:
            r05 = pipeline.reconstruct(law, "2005-12-31")[0]
            for p, t in gold.items():
                if p in cur and t and not _is_title_only(t) and not metrics.is_convention_annex(p):
                    rec["y2005"][p] = round(metrics.similarity(r05.get(p, ""), t), 4)
        except Exception as e:
            rec["err_2005"] = repr(e)[:120]
    res[dk] = rec
    if (i + 1) % 25 == 0:
        print(f"{mode} {i + 1}/{len(laws)}", flush=True)
json.dump(res, open(out, "w"))
print(f"{mode} done: {len(res)} laws")
