"""Append a category request (from a GitHub issue) to data/categories.json."""
import datetime, json, os, re

PATH = "data/categories.json"
cats = json.load(open(PATH, encoding="utf-8"))
num = int(os.environ["NUM"])
name = re.sub(r"^\s*קטגוריה:\s*", "", os.environ.get("TITLE", "")).strip()[:60]
brief = (os.environ.get("BODY") or "").strip()[:600]
if brief == "-":
    brief = ""
if name and not any(c.get("issue") == num for c in cats):
    cats.append({
        "slug": f"c{num}",
        "name": name,
        "brief": brief,
        "status": "pending",
        "issue": num,
        "created": datetime.date.today().isoformat(),
    })
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(cats, f, ensure_ascii=False, indent=1)
        f.write("\n")
