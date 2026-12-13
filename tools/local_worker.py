#!/usr/bin/env python3
"""Local worker for המדף: runs on your own computer (Windows or Mac), never in the browser.

Commands (run from the repo folder):
  python tools/local_worker.py sync                     pull the repo and copy every series book to OneDrive
  python tools/local_worker.py preview <id> <video> [--start 3.5]
                                                        cut a 5-second 9:16 preview loop to previews/<id>.mp4
  python tools/local_worker.py bpm <id> <audio-file>    measure BPM of a song you have locally, write it to refs.json
  python tools/local_worker.py eleven <id> [--seconds 60] [--series <slug>]
                                                        make original music in a song's style with Eleven Music
                                                        (needs ELEVENLABS_API_KEY in your environment)
  python tools/local_worker.py publish                  validate, commit and push previews/ and data/

Needs: Python 3.9+, git, ffmpeg on PATH. Optional: numpy (for bpm).
Never downloads anything from YouTube. See docs/LOCAL.md.
"""
import argparse, json, os, re, shutil, subprocess, sys, urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFS = ROOT / "data" / "refs.json"
SERIES = ROOT / "data" / "series"
ROLE_HE = {"main": "סגנון ראשי", "alt": "סגנון חלופי", "open": "אפקט לפתיח", "behind": "אנימציה מאחורי הדובר",
           "fx": "אפקט באמצע", "music": "מוזיקה", "captions": "כתוביות", "thumb": "תמבנייל", "inspo": "השראה כללית"}


def run(*cmd, check=True):
    print("$", " ".join(str(c) for c in cmd))
    return subprocess.run([str(c) for c in cmd], cwd=ROOT, check=check, text=True, capture_output=False)


def need(tool):
    if not shutil.which(tool):
        sys.exit(f"{tool} not found on PATH. Install it first (see docs/LOCAL.md).")


def load_refs():
    return json.loads(REFS.read_text(encoding="utf-8"))


def save_refs(refs):
    REFS.write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in refs) + "\n]\n", encoding="utf-8")


def ref(refs, rid):
    for r in refs:
        if r["id"] == rid:
            return r
    sys.exit(f"no item with id {rid} in data/refs.json")


def onedrive_root():
    if os.environ.get("HAMADAF_STUDIO"):
        return Path(os.environ["HAMADAF_STUDIO"]).expanduser()
    for k in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
        v = os.environ.get(k)
        if v and Path(v).exists():
            return Path(v) / "הסטודיו"
    mac = Path.home() / "Library" / "CloudStorage"
    if mac.exists():
        for d in mac.glob("OneDrive*"):
            return d / "הסטודיו"
    sys.exit("OneDrive folder not found. Set HAMADAF_STUDIO to your studio folder (see docs/LOCAL.md).")


def safe_name(s):
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", s).strip().rstrip(".") or "series"


# ---------- sync ----------
def cmd_sync(a):
    run("git", "pull", "--ff-only", check=False)
    refs = {r["id"]: r for r in load_refs()}
    studio = onedrive_root()
    books = sorted(SERIES.glob("s-*.json")) if SERIES.exists() else []
    if not books:
        print("no series books in data/series yet (save one from the site with 'שמור לריפו').")
    for p in books:
        b = json.loads(p.read_text(encoding="utf-8"))

        def expand(items):
            out = []
            for x in items:
                r = refs.get(x["id"], {})
                out.append({**x, "role_he": ROLE_HE.get(x["role"], x["role"]), "title": r.get("t", ""), "type": r.get("ty", ""),
                            "url": r.get("url", ""), "skill": r.get("skill", "") if r.get("ty") == "skill" else refs.get(r.get("skill", ""), {}).get("skill", ""), "take": r.get("take", ""),
                            **({"rights": r.get("rights"), "artist": r.get("artist"), "song": r.get("song")} if r.get("ty") == "music" else {}),
                            **({"demo_url": refs.get(r["demo"], {}).get("url", "")} if r.get("demo") else {})})
            return out
        b["items"] = expand(b.get("items", []))
        for v in b.get("versions", []):
            v["items"] = expand(v.get("items", []))
        b["studio"] = {"upload": f"00_להעלאה/{b['name']}/<date>/", "review": "02_לאישור", "no_publish": "Shabbat"}
        d = studio / safe_name(b["name"])
        d.mkdir(parents=True, exist_ok=True)
        (d / "series-book.json").write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"synced {b['name']} → {d / 'series-book.json'}")


# ---------- preview ----------
def cmd_preview(a):
    need("ffmpeg")
    refs = load_refs()
    r = ref(refs, a.id)
    src = Path(a.video).expanduser().resolve()
    if not src.exists():
        sys.exit(f"file not found: {src}")
    out = ROOT / "previews" / f"{a.id}.mp4"
    out.parent.mkdir(exist_ok=True)
    vf = "scale=540:960:force_original_aspect_ratio=increase,crop=540:960,fps=30"
    run("ffmpeg", "-y", "-loglevel", "error", "-ss", a.start, "-i", src, "-t", "5", "-vf", vf, "-an",
        "-c:v", "libx264", "-crf", "28", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out)
    size = out.stat().st_size
    if size > 2_500_000:
        print(f"warning: {size // 1024} KB is large for the site; try a calmer 5 seconds.")
    r["preview"] = f"previews/{a.id}.mp4"
    r["pv"] = "ready"
    save_refs(refs)
    print(f"saved {out} ({size // 1024} KB) and set pv=ready on {a.id}. Check it, then: python tools/local_worker.py publish")


# ---------- bpm ----------
def measure_bpm(path):
    need("ffmpeg")
    try:
        import numpy as np
    except ImportError:
        sys.exit("bpm needs numpy: python -m pip install numpy")
    sr = 11025
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-t", "120", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    if len(x) < sr * 10:
        sys.exit("the audio is shorter than 10 seconds")
    hop, win = 256, 1024
    frames = np.lib.stride_tricks.sliding_window_view(x, win)[::hop] * np.hanning(win)
    mag = np.log1p(np.abs(np.fft.rfft(frames, axis=1)))
    flux = np.maximum(0, np.diff(mag, axis=0)).sum(axis=1)
    flux = flux - flux.mean()
    ac = np.correlate(flux, flux, mode="full")[len(flux) - 1:]
    fps = sr / hop
    lags = np.arange(len(ac))
    bpms = 60 * fps / np.maximum(lags, 1)
    ok = (bpms >= 60) & (bpms <= 180)
    w = ac * np.exp(-0.5 * (np.log2(bpms / 110) / 0.9) ** 2)  # mild preference for 80–150
    lag = int(lags[ok][np.argmax(w[ok])])
    y0, y1, y2 = ac[lag - 1], ac[lag], ac[lag + 1]  # sub-frame peak (parabolic)
    den = y0 - 2 * y1 + y2
    lag = lag + (0.5 * (y0 - y2) / den if den else 0)
    return round(60 * fps / lag)


def cmd_bpm(a):
    refs = load_refs()
    r = ref(refs, a.id)
    bpm = measure_bpm(Path(a.audio).expanduser())
    r["bpm"] = int(bpm)
    save_refs(refs)
    print(f"{r.get('t')}: {bpm} BPM (saved). The site's wave now moves at this tempo.")


# ---------- eleven ----------
EN = {"אופטימי": "optimistic", "חגיגי": "festive", "מרגש": "emotional", "מרומם": "uplifting", "מתפלל": "prayerful, devotional",
      "שמח": "joyful", "שקט": "calm, intimate", "גיטרה": "guitar", "גיטרה אקוסטית": "acoustic guitar", "גיטרה חשמלית": "electric guitar",
      "גיטרות": "guitars", "גיטרות אקוסטיות": "acoustic guitars", "חצוצרה": "trumpet", "יוקללה": "ukulele", "כינורות": "violins",
      "מחיאות כפיים": "hand claps", "מיתרים": "strings", "מקהלה": "choir", "סאז": "saz", "סקסופון": "saxophone", "פסנתר": "piano",
      "צ׳לו": "cello", "קאנון": "qanun", "קולות": "vocal harmonies", "קלידים": "keys", "קמנצ׳ה": "kamancheh", "שריקה": "whistling",
      "תופים": "drums", "תזמורת": "orchestra", "תכנותים": "programmed beats",
      "ניגון בלי מילים": "wordless vocal melody (nigun-style humming, no lyrics)", "עם שירה": "instrumental only, no vocals",
      "עם שירה ומקהלה": "instrumental with a wordless choir pad, no lyrics"}
TEMPO = {"איטי": "slow, around 70 BPM", "איטי-בינוני": "slow to medium, around 82 BPM", "בינוני": "medium, around 95 BPM",
         "בינוני-מהיר": "medium-fast, around 110 BPM", "מהיר": "fast, around 125 BPM"}
FITS = {"הוק": "a punchy first 3 seconds that grabs attention", "סיום": "a clear, satisfying ending", "סיכום": "a warm summarizing outro",
        "סיכום טועמיה": "a warm community-evening recap", "רקע לדיבור": "sitting under a talking voice without masking it"}


def eleven_prompt(r, secs):
    tr = lambda a: [EN.get(x, x) for x in (a or [])]
    tempo = TEMPO.get(r.get("tempo"), "medium") + (f" ({r['bpm']} BPM)" if r.get("bpm") else "")
    return "\n".join([
        f"Original instrumental track, {secs} seconds, for a vertical (9:16) short video with a speaker talking over it.",
        f"Mood: {', '.join(tr(r.get('mood'))) or 'uplifting'}.",
        f"Tempo: {tempo}.",
        f"Instruments: {', '.join(tr(r.get('inst'))) or 'acoustic guitar, light drums'}.",
        f"Vocals: {EN.get(r.get('voc'), 'no vocals')}.",
        "Style: contemporary Jewish-Israeli pop with Middle-Eastern color, warm and modern production.",
        f"Structure: {'; '.join(FITS.get(f, f) for f in r.get('fits') or []) or 'intro, build, release'}; keep the mid-range clear for speech.",
        "Do not imitate any specific existing song, melody or artist."])


def cmd_eleven(a):
    refs = load_refs()
    r = ref(refs, a.id)
    if r.get("ty") != "music":
        sys.exit(f"{a.id} is not a song")
    prompt = eleven_prompt(r, a.seconds)
    print(prompt, "\n")
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("ELEVENLABS_API_KEY is not set. Paste the prompt above into Eleven Music, or set the key (docs/LOCAL.md).")
    req = urllib.request.Request("https://api.elevenlabs.io/v1/music", method="POST",
                                 data=json.dumps({"prompt": prompt, "music_length_ms": a.seconds * 1000}).encode(),
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=600) as resp:
        audio = resp.read()
    if a.series:
        p = SERIES / f"{a.series}.json"
        name = json.loads(p.read_text(encoding="utf-8"))["name"] if p.exists() else a.series
        out_dir = onedrive_root() / safe_name(name) / "music"
    else:
        out_dir = ROOT / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"eleven-{a.id}-{date.today().isoformat()}.mp3"
    out.write_bytes(audio)
    print(f"saved {out} ({len(audio) // 1024} KB)")


def cmd_publish(a):
    run(sys.executable, "scripts/validate.py")
    run("git", "add", "previews", "data")
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode == 0:
        print("nothing to publish")
        return
    run("git", "commit", "-m", "Local worker: previews and data")
    run("git", "pull", "--rebase")
    run("git", "push")
    print("pushed. Vercel publishes the site in about a minute.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sync")
    p = sub.add_parser("preview"); p.add_argument("id"); p.add_argument("video"); p.add_argument("--start", default="0")
    p = sub.add_parser("bpm"); p.add_argument("id"); p.add_argument("audio")
    p = sub.add_parser("eleven"); p.add_argument("id"); p.add_argument("--seconds", type=int, default=60); p.add_argument("--series")
    sub.add_parser("publish")
    a = ap.parse_args()
    {"sync": cmd_sync, "preview": cmd_preview, "bpm": cmd_bpm, "eleven": cmd_eleven, "publish": cmd_publish}[a.cmd](a)


if __name__ == "__main__":
    main()
