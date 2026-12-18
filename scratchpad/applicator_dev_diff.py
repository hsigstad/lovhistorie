import sys
from pathlib import Path
from source.parse import ledd_apply, pipeline
from source.eval import gate, metrics
def score(apps):
    ledd_apply.APPLICATIONS = Path(apps); ledd_apply.reset_cache(); pipeline.reconstruct.cache_clear() if hasattr(pipeline.reconstruct,'cache_clear') else None
    out = {}
    for law, dk in gate.DEV_LAWS:
        cur = gate.current_provisions(dk) or {}
        rec = gate.reconstruct_current(law)[0]
        for p, t in cur.items():
            if t and not metrics.is_convention_annex(p):
                out[(dk, p)] = (metrics.similarity(rec.get(p, ""), t), rec.get(p, ""), t)
    return out
a = score("data/applications.jsonl"); b = score(sys.argv[1])
for k in a:
    sa, sb = a[k][0], b[k][0]
    if abs(sa - sb) > 1e-4:
        tau = gate.TAU_OCR if pipeline.is_ocr_base("lov/"+k[0]) else gate.TAU
        flag = "LOSS" if sa >= tau > sb else "GAIN" if sb >= tau > sa else ""
        print(f"{k[0]} {k[1]}: {sa:.3f} -> {sb:.3f} {flag}")
        if flag == "LOSS":
            print("   OFF:", a[k][1][:400].replace("\n"," ")); print("   ON :", b[k][1][:400].replace("\n"," ")); print("   CUR:", a[k][2][:400].replace("\n"," "))
