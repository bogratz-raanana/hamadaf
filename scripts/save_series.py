"""Save a series book (from a GitHub issue "ספר סדרה: <name>") to data/series/<slug>.json.

The issue body holds the book as JSON (in a ```json fence or bare), as the site's
"שמור לריפו" button writes it. Only known fields are kept; versions are merged by
number so no earlier version is lost.
"""
import json, os, re, sys

DIR = "data/series"
ROLES = {"main", "alt", "open", "behind", "fx", "music", "captions", "thumb", "inspo"}


def s(v, n):
    return str(v if v is not None else "")[:n]


def clean_items(items):
    out = []
    for x in items if isinstance(items, list) else []:
        if not isinstance(x, dict) or not re.fullmatch(r"[\w\-]{1,80}", str(x.get("id", ""))):
            continue
        it = {"id": x["id"], "role": x.get("role") if x.get("role") in ROLES else "inspo", "note": s(x.get("note"), 300)}
        if x.get("protectedOk"):
            it["protectedOk"] = True
        if x.get("music") == "eleven":
            it["music"] = "eleven"
        out.append(it)
    return out[:80]


def clean_meta(m):
    m = m if isinstance(m, dict) else {}
    return {"name": s(m.get("name"), 60), "speaker": s(m.get("speaker"), 60), "topic": s(m.get("topic"), 140),
            "len": int(m.get("len") or 60) if str(m.get("len") or "60").isdigit() else 60, "fmt": s(m.get("fmt") or "9:16", 8)}


def parse(body):
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", body, re.S)
    txt = m.group(1) if m else body[body.find("{"): body.rfind("}") + 1]
    return json.loads(txt)


def main():
    body = os.environ.get("BODY") or ""
    try:
        b = parse(body)
    except Exception as e:  # noqa: BLE001
        print(f"error: no valid JSON in the issue body ({e})")
        sys.exit(1)
    slug = str(b.get("slug", ""))
    if b.get("schema") != "hamadaf.series-book/1" or not re.fullmatch(r"s-[a-z0-9]{4,16}", slug):
        print("error: not a series book (schema/slug)")
        sys.exit(1)
    meta = clean_meta(b)
    if not meta["name"]:
        meta["name"] = re.sub(r"^\s*ספר סדרה:\s*", "", os.environ.get("TITLE", "")).strip()[:60] or slug
    path = os.path.join(DIR, slug + ".json")
    old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    versions = {v["v"]: v for v in old.get("versions", []) if isinstance(v, dict) and isinstance(v.get("v"), int)}
    for v in b.get("versions") or []:
        if isinstance(v, dict) and isinstance(v.get("v"), int) and 0 < v["v"] < 1000:
            versions[v["v"]] = {"v": v["v"], "date": s(v.get("date"), 30), "meta": clean_meta(v.get("meta")),
                                "items": clean_items(v.get("items")), "missing": [s(x, 60) for x in (v.get("missing") or [])][:6]}
    eps = []
    for e in (b.get("episodes") or [])[:500]:
        if isinstance(e, dict):
            ep = {"n": int(e.get("n") or len(eps) + 1), "date": s(e.get("date"), 10), "title": s(e.get("title"), 100),
                  "ref": s(e.get("ref"), 80), "music": s(e.get("music"), 80)}
            if e.get("protectedUse"):
                ep["protectedUse"] = True
            if e.get("eleven"):
                ep["eleven"] = True
            eps.append(ep)
    book = {"schema": "hamadaf.series-book/1", "slug": slug, **meta,
            "status": b.get("status") if b.get("status") in ("open", "closed", "editing") else "closed",
            "created": s(b.get("created") or old.get("created"), 30), "updated": s(b.get("updated"), 30),
            "issue": int(os.environ.get("NUM") or 0),
            "rules": [s(r, 160) for r in (b.get("rules") or [])][:40], "episodes": eps,
            "items": clean_items(b.get("items")), "versions": [versions[k] for k in sorted(versions)]}
    os.makedirs(DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(book, f, ensure_ascii=False, indent=1)
        f.write("\n")
    ix_path = os.path.join(DIR, "index.json")
    ix = json.load(open(ix_path, encoding="utf-8")) if os.path.exists(ix_path) else []
    ix = [e for e in ix if e.get("slug") != slug] + [{"slug": slug, "name": book["name"], "updated": book["updated"], "versions": len(book["versions"])}]
    with open(ix_path, "w", encoding="utf-8") as f:
        json.dump(sorted(ix, key=lambda e: e["slug"]), f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"saved {path}: {len(book['versions'])} versions, {len(book['items'])} items, {len(eps)} episodes")


if __name__ == "__main__":
    main()
