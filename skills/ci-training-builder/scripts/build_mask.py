"""Fill mask.js with the name lists and dollar factor from names.json and write the ready-to-paste masking script.

Usage: python build_mask.py names.json [--out mask_ready.js]
names.json: {"people": ["First Last"], "vendors": ["Vendor Name"], "places": [["Real School", "Sample School"]], "factor": 0.7}
"""
import argparse, json, os

HERE = os.path.dirname(os.path.abspath(__file__))

ap = argparse.ArgumentParser()
ap.add_argument("names"); ap.add_argument("--out", default="mask_ready.js")
a = ap.parse_args()
cfg = json.load(open(a.names, encoding="utf-8"))
factor = float(cfg.get("factor", 0.7))
if not 0 < factor < 1:
    raise SystemExit("factor should be between 0 and 1 so real amounts cannot be read back")
js = open(os.path.join(HERE, "mask.js"), encoding="utf-8").read()
js = (js.replace("__PEOPLE__", json.dumps(cfg.get("people", []))).replace("__VENDORS__", json.dumps(cfg.get("vendors", [])))
        .replace("__PLACES__", json.dumps(cfg.get("places", []))).replace("__FACTOR__", repr(factor)))
open(a.out, "w", encoding="utf-8").write(js)
print(f"{a.out}: {len(cfg.get('people', []))} people, {len(cfg.get('vendors', []))} vendors, {len(cfg.get('places', []))} places, factor {factor}")
