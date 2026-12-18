import sys
from source.parse import ledd_apply as L, pipeline
from source.eval import gate
dk, para = sys.argv[1], sys.argv[2]
orig = L._tighten
def spy(prov, a, b, pay):
    x, y = orig(prov, a, b, pay)
    if (x, y) != (a, b) and para in st["para"]:
        print("---TIGHTEN\n SPAN:", prov[a:b][:500].replace("\n"," "), "\n KEPT:", prov[x:y][:300].replace("\n"," "), "\n PAY :", pay[:300].replace("\n"," "))
    return x, y
L._tighten = spy
st = {"para": ""}
import source.parse.replay as R
_o = R._apply_change_type
def w(doc, op, *a, **k):
    st["para"] = op.get("para") or ""; return _o(doc, op, *a, **k)
R._apply_change_type = w
rec = gate.reconstruct_current("lov/" + dk)[0]
print("RECON:", rec.get(para, "")[:600].replace("\n", " ")); print("CUR  :", gate.current_provisions(dk)[para][:600].replace("\n", " "))
