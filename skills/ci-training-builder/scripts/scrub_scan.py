"""OCR every image in the given folders and look for any name on the deny list; prints each hit and exits 1 if there is one.

Usage: python scrub_scan.py --deny deny_names.txt [--deny more.txt] [--allow "Our Brand"] FOLDER [FOLDER ...]
Deny files: one name per line, # comments. Names shorter than 4 letters are skipped (too many false hits).
Needs: pip install rapidocr-onnxruntime
"""
import argparse, glob, os, re, sys

from rapidocr_onnxruntime import RapidOCR


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s.lower())).strip()


def load(files):
    out = []
    for f in files:
        for ln in open(f, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#") and len(norm(ln)) >= 4:
                out.append(ln)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--deny", action="append", required=True); ap.add_argument("--allow", action="append", default=[])
    ap.add_argument("folders", nargs="+")
    a = ap.parse_args()
    deny = [(d, norm(d)) for d in load(a.deny)]
    allow = [norm(x) for x in a.allow]
    imgs = sorted(p for f in a.folders for ext in ("png", "jpg", "jpeg") for p in glob.glob(os.path.join(f, f"*.{ext}")))
    if not imgs:
        sys.exit("no images found: nothing was checked")
    ocr, hits = RapidOCR(), 0
    for p in imgs:
        res, _ = ocr(p)
        text = " " + " | ".join(norm(r[1]) for r in (res or [])) + " "
        for x in allow:
            text = text.replace(x, " ")
        for raw, n in deny:
            if re.search(r"(?<![a-z0-9])" + re.escape(n) + r"(?![a-z0-9])", text):
                hits += 1
                print(f"HIT  {os.path.basename(p)}: {raw}")
    print(f"SCRUB SCAN: {len(imgs)} images, {len(deny)} names, {hits} hits")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
