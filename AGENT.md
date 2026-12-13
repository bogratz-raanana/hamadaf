# Instructions for the scheduled run (every 3 hours)

This repo is a personal reference library ("המדף") for a Hebrew-speaking video creator.
The site (`index.html`, served by Vercel from `main`) reads everything from `data/`. You never
touch `index.html` in a scheduled run; you only add data.

Each run does at most two jobs, in this order, then stops:

1. **Build pending categories**: every entry in `data/categories.json` with `"status": "pending"`.
2. **Daily refresh**: only if `data/meta.json` → `lastRefresh` is before today (local date, Asia/Jerusalem).

If neither applies, **exit immediately: no searches, no commit**. That is the normal case.

## Tools and budget

- Search with the vidIQ connector: `vidiq_instagram_tiktok_outlier_search` (5 credits per call,
  however many results). Ask for many results per call rather than making many calls.
- Budget per run: category build ≤ 3 calls per category; daily refresh ≤ 2 calls. Never more.
- If vidIQ is unavailable or out of credits, write nothing for that job, and leave the category `pending`.
- Do not call `vidiq_watch_shortform_content` or any other paid tool.

## Job 1: build a category

For each pending category (`slug`, `name`, `brief`):

1. Turn `name` + `brief` into 3 searches, each with `resultsPerPlatform: 15`, `viewsMin: 20000`,
   `datePostedAfter`: 6 months before today, and an `audienceQuery` that fits the brief:
   - `embeddingType: "concept"`: what the video is (e.g. "opening title sequence for a web series").
   - `embeddingType: "hook"`: what the first 3 seconds look like.
   - `embeddingType: "format"`: the production template.
2. Curate **15–25** real videos (see "Curating"). Give each `"cats": ["<slug>"]`.
3. Write **6–10 technique cards** for this style (see "Technique cards"), ids `<slug>-t1`, `<slug>-t2`, …,
   also with `"cats": ["<slug>"]`. Where one of your curated videos demonstrates a technique, set `"demo"` to its id.
4. Look through existing `data/refs.json` and add the slug to `cats` of any existing entry that clearly fits.
5. Set the category's `"status": "ready"` and write `"summary"`: one Hebrew sentence on what the page covers.

## Job 2: daily refresh

1. Read `topicCursor` from `data/meta.json`. Take the next **2** topics from the list below (wrap around),
   one search each, `resultsPerPlatform: 20`, `datePostedAfter`: 45 days before today, `viewsMin: 50000`.
2. Curate **10–20** new videos in total. If a ready category fits a video, add its slug to `cats`.
3. Set `lastRefresh` to today and advance `topicCursor` by 2.

Topics (rotate through all of them):
1. first-second visual hooks and pattern interrupts (hook)
2. seamless transitions: whip pans, match cuts, object-to-lens transitions (format)
3. kinetic typography and animated captions over video (format)
4. talking-head reels with creative VFX, 3D objects, pop-up UI (format)
5. event recap / community gathering / wedding highlight reels (format)
6. short Torah lessons, rabbis, Jewish holidays and Jewish community content (concept; audience Jewish/Israeli)
7. podcast or lecture clips with bold captions and title bars (format)
8. cinematic b-roll montages synced to music (format)
9. creative product showcase: macro, stop motion, ASMR (format)
10. AI-generated short films and AI storytelling (format)
11. explainer videos with motion graphics, maps or green screen (format)
12. comedy skits and relatable POV with fast cuts (format)
13. Israeli / Hebrew-language creators, any style (concept; audience Israel, descriptionLanguage ["he"])
14. behind-the-scenes "how I filmed this" split-screen reveals (format)

## Curating

Keep a video only if all of these hold:
- It teaches something about **how** the video is made: a hook, an edit, text, motion, sound or a format the
  user could reuse. A generic static talking head with plain captions is not enough unless the category asks for it.
- It is not political, sexual, hateful, gory, or mocking a group, and is not a clip lifted from a film or TV show.
- Its id is not already in `data/refs.json` (`tt-<videoId>` / `ig-<shortcode>`).
- At most 2 videos from the same creator per run.

## Entry formats

Real video (TikTok `p: "tt"`, Instagram `p: "ig"`):

```json
{"id":"tt-7705938448355740958","p":"tt","vid":"7705938448355740958","h":"rabbiraps","v":"2.7M","x":"65.7","ty":"format",
 "t":"״רבי, מאיפה אתה?״ — ראיונות בכנס","d":"ניגשים לרבנים בכנס ענק ושואלים שאלה אחת.",
 "tags":["יהדות","אירוע","קצב-מהיר"],
 "hook":"Creator walks up to a rabbi in a crowd: 'Rabbi, where you from?' …",
 "tpl":"Rapid-fire handheld interview montage at a large gathering …","pace":"Fast","aud":"Voice only",
 "real":1,"url":"https://www.tiktok.com/@rabbiraps/video/7705938448355740958","added":"2026-12-08","cats":[]}
```

- `id`: `tt-` + the numeric video id, or `ig-` + the reel shortcode. `vid` is that id/shortcode, and it must appear in `url`.
- Instagram `url`: `https://www.instagram.com/reel/<shortcode>/`. TikTok `url`: the URL exactly as vidIQ returned it.
- `v`: views as vidIQ shows them (e.g. `"1.2M"`); `x`: the outlier multiple as a string (e.g. `"81"`).
- `t`: a short Hebrew title that names the technique, not the topic. `d`: one Hebrew sentence on what you see and why it works.
- `hook`, `tpl`, `pace`, `aud`: from vidIQ's `hook_0_3s`, `format.template`, `execution.pacing`, `audio.audio_mix`, condensed, in English.
- `ty`: one of `hook script edit text fx thumb format sound creator ai product` (`skill` and `music` are for the sections below).
- `pv`: `"live"` for every real video.
- `tags`: 2–5, prefer existing ones: קצב-מהיר, סינמטי, טקסט-גדול, מוזיקה, אירוע, B-roll, טוקינג-הד, לולאה, מוצר, אנימציה,
  הסבר, הומור, רגש, סקרנות, סטוריטלינג, שורטס, תוצאה-קודם, מינימליסטי, סדרה, טרנדים, מצלמה-אחת, AI, יהדות, פודקאסט.
- `added`: today's date.

Technique card (no video of its own):

```json
{"id":"c12-t1","ty":"text","t":"שם הפרק בטיפוגרפיה זזה","d":"משפט בעברית: מה זה.",
 "take":"הוראות ביצוע קונקרטיות לעורך / לקלוד קוד: תזמונים בשניות, גדלים, צבעים, תנועה, סאונד.",
 "ex":"איפה רואים את זה","tags":["טקסט-גדול","סדרה"],"q":"english youtube search query","added":"2026-12-08","cats":["c12"],"demo":"tt-…"}
```

Write `take` as instructions someone could follow without seeing an example. Use `demo` only with an id that exists.
A technique card with a `demo` gets `"pv":"live"`; without one it gets `"pv":"pending"` (see "A preview for every item").

## A preview for every item

No item may appear on the site as text only. Every entry in `data/refs.json` has a visual source:
`real` (its own embed), `demo` (an existing real video that shows it), `yt` (music), or `preview`
(a file in `previews/`). An item without one has `"pv":"pending"` and shows the "פריוויו בהכנה" badge;
`scripts/validate.py` enforces this.

- **Techniques and creators**: in a scheduled run, if a search returns a video that clearly demonstrates a
  pending technique, add the video and set the technique's `demo` to it and `pv` to `"live"`. No extra searches for this.
- **Skills** (`"ty":"skill"`, field `skill` = the Claude Code skill name): rendered only in an interactive
  session, never in a scheduled run, and only when `demo/demo-clip.mp4` exists (5 seconds, 9:16, the user talking to camera):
  1. Run the skill (`/<skill>`) on `demo/demo-clip.mp4` with its default look.
  2. Run `/render-check` on the result: no holes in the body or hands, no cut-off text, no text over the face,
     Hebrew right-to-left. Fix and re-render until it passes. If it can't pass, set `"pv":"failed"` and say why.
  3. Save a 5-second, 540×960, H.264, muted, under 2 MB loop to `previews/<id>.mp4`
     (`ffmpeg -i out.mp4 -t 5 -vf scale=540:960 -an -c:v libx264 -crf 28 -movflags +faststart previews/<id>.mp4`).
  4. Set `"preview":"previews/<id>.mp4"` and `"pv":"ready"` on the skill, and on every technique whose `skill` points to it and has no `demo`.

## Music library

Entries with `"ty":"music"` (ids `mu-<youtubeId>`): `artist`, `song`, `yt` (11 chars), `url`, `tempo`, `mood[]`, `inst[]`,
`voc`, `fits[]`, `rights` (`"protected"` unless the user says the song is free), `chorus` (second where the chorus starts),
`bpm` (null until measured locally by `tools/local_worker.py bpm`), `pv:"live"`.
Never download audio or video from YouTube. Original music in a song's style is made with Eleven Music from the tags only,
never with the artist's or song's name.

## Saving

1. Append new entries to the **start** of the array in `data/refs.json`. Keep the file's style: one JSON object per line.
2. Run `python3 scripts/validate.py`. Fix every problem it lists; never commit while it fails.
3. Commit to `main` with a message like `Refresh: 14 new refs` or `Category c12: 22 refs`, and push.
   GitHub Pages publishes within a minute or two.
4. End with one short line: what was added. If you exited early, say "nothing to do".
