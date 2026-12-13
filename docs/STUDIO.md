# חוזה ספר הסדרה (לסטודיו השבועי)

ספר סדרה נבנה באתר, נשמר בריפו ב-`data/series/<slug>.json` (דרך issue בשם `ספר סדרה: <שם>` ו-workflow `series-book`),
ומועתק ל-OneDrive עם `tools/local_worker.py sync`.

## הקובץ

```json
{
 "schema": "hamadaf.series-book/1",
 "slug": "s-mj4abc1", "name": "דקה של אמונה", "speaker": "הרב טבדי", "topic": "…", "len": 60, "fmt": "9:16",
 "status": "closed | editing | open", "created": "ISO", "updated": "ISO",
 "rules": ["…"],
 "items": [{"id": "<ref id>", "role": "main|alt|open|behind|fx|music|captions|thumb|inspo", "note": "…",
            "protectedOk": true, "music": "eleven"}],
 "versions": [{"v": 1, "date": "ISO", "meta": {…}, "items": […], "missing": ["אין עדיין מוזיקה"]}],
 "episodes": [{"n": 1, "date": "YYYY-MM-DD", "title": "…", "ref": "<id or empty = אוטומטי>", "music": "<id or empty>",
               "protectedUse": true, "eleven": true}]
}
```

- `items` הוא המצב הנוכחי. `versions` שומר כל סגירה ("סגור לספר סדרה"); גרסה לא נמחקת לעולם.
- `protectedOk`: המשתמש בחר "להשתמש בכל זאת" בשיר מוגן. חייב להופיע ליד הפרק ביומן (`protectedUse`).
- `music: "eleven"`: לייצר מוזיקה מקורית בסגנון השיר (ברירת המחדל). הבקשה ל-Eleven Music נבנית מהתגיות בלבד.
- בעותק שב-OneDrive כל פריט מורחב: `role_he`, `title`, `type`, `url`, `skill`, `take`, ולשירים `rights`, `artist`, `song`.

## הסטודיו

- הפלט של כל פרק: `OneDrive/הסטודיו/<סדרה>/00_להעלאה/<תאריך>/`, ואחרי עריכה `02_לאישור`.
- לא מפרסמים בשבת.
- אחרי כל רינדור: `/render-check` (בלי חורים, בלי טקסט חתוך, בלי טקסט על הפנים, עברית מימין לשמאל).
- כשבפרק כתוב "אוטומטי": בוחרים את הרפרנס מ-`main`/`alt` ואת המוזיקה מ-`music` לפי הנושא.
