"""Check data/*.json before every commit. Exit 1 with a list of problems."""
import json, re, sys

TYPES = {"hook","script","edit","text","fx","thumb","format","sound","creator","ai","product","skill","music"}
PV = {"live","ready","pending","failed"}
errs = []
refs = json.load(open("data/refs.json", encoding="utf-8"))
cats = json.load(open("data/categories.json", encoding="utf-8"))
slugs = {c["slug"] for c in cats}
seen = set()
for i, r in enumerate(refs):
    where = f"refs[{i}] {r.get('id')}"
    for k in ("id", "ty", "t", "d", "tags"):
        if not r.get(k):
            errs.append(f"{where}: missing {k}")
    if r.get("id") in seen:
        errs.append(f"{where}: duplicate id")
    seen.add(r.get("id"))
    if r.get("ty") not in TYPES:
        errs.append(f"{where}: bad ty {r.get('ty')}")
    if not isinstance(r.get("tags"), list):
        errs.append(f"{where}: tags must be a list")
    if r.get("url") and not str(r["url"]).startswith("https://"):
        errs.append(f"{where}: url must start with https://")
    if r.get("real"):
        p, vid, url = r.get("p"), str(r.get("vid", "")), r.get("url", "")
        if p == "tt":
            if not re.fullmatch(r"\d{15,22}", vid) or vid not in url:
                errs.append(f"{where}: TikTok vid/url mismatch")
            if r["id"] != f"tt-{vid}":
                errs.append(f"{where}: id must be tt-<vid>")
        elif p == "ig":
            if not re.fullmatch(r"[\w-]{6,20}", vid) or vid not in url:
                errs.append(f"{where}: Instagram vid/url mismatch")
            if r["id"] != f"ig-{vid}":
                errs.append(f"{where}: id must be ig-<vid>")
        else:
            errs.append(f"{where}: p must be tt or ig")
        for k in ("h", "v", "x", "hook", "tpl"):
            if not r.get(k):
                errs.append(f"{where}: real ref missing {k}")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(r.get("added", ""))):
        errs.append(f"{where}: added must be YYYY-MM-DD")
    for s in r.get("cats", []):
        if s not in slugs:
            errs.append(f"{where}: unknown category {s}")
    if r.get("demo") and r["demo"] not in {x.get("id") for x in refs}:
        errs.append(f"{where}: demo points to missing id")
    if r.get("skill") and r.get("ty") != "skill" and r["skill"] not in {x.get("id") for x in refs}:
        errs.append(f"{where}: skill points to missing id")
    if r.get("pv") not in PV:
        errs.append(f"{where}: pv must be one of {sorted(PV)}")
    visual = r.get("real") or r.get("demo") or r.get("yt") or r.get("preview")
    if visual and r.get("pv") == "pending":
        errs.append(f"{where}: has a preview but pv is pending")
    if not visual and r.get("pv") not in ("pending", "failed"):
        errs.append(f"{where}: no visual source (real/demo/yt/preview) - pv must be pending")
    if r.get("preview") and not re.fullmatch(r"previews/[\w.-]+\.(mp4|webp|jpg|png)", r["preview"]):
        errs.append(f"{where}: preview must be previews/<file>.mp4|webp|jpg|png")
    if r.get("ty") == "music":
        if not re.fullmatch(r"[\w-]{11}", str(r.get("yt", ""))):
            errs.append(f"{where}: music needs an 11-char YouTube id in yt")
        if r.get("rights") not in ("protected", "free"):
            errs.append(f"{where}: rights must be protected or free")
        for k in ("artist", "song", "mood", "inst", "fits"):
            if not r.get(k):
                errs.append(f"{where}: music missing {k}")
    if r.get("ty") == "skill" and not r.get("skill"):
        errs.append(f"{where}: skill item needs the skill name")
for c in cats:
    if c.get("status") not in ("pending", "ready"):
        errs.append(f"category {c.get('slug')}: status must be pending or ready")
json.load(open("data/meta.json", encoding="utf-8"))
if errs:
    print("\n".join(errs[:80]))
    sys.exit(1)
print(f"ok: {len(refs)} refs, {len(cats)} categories")
