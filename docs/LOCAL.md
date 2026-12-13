# עבודה מקומית על המחשב האישי

האתר (Vercel) והריפו עושים את רוב העבודה. מה שצריך קבצים מהמחשב שלך רץ מ-`tools/local_worker.py`.
הסקריפט עובד גם ב-Windows וגם ב-Mac. הסשן בענן לא יכול לגשת לתיקיות במחשב שלך, אז מריצים אותו מקלוד קוד שפתוח על המחשב עצמו, או ישירות מהטרמינל.

## התקנה (פעם אחת, Windows)

1. מתקינים Python 3: `winget install Python.Python.3.12`
2. מתקינים git ו-ffmpeg: `winget install Git.Git Gyan.FFmpeg`
3. מתקינים numpy (בשביל מדידת BPM): `python -m pip install numpy`
4. משכפלים את הריפו: `git clone https://github.com/bogratz-raanana/hamadaf` ונכנסים לתיקייה.

התיקייה של OneDrive נמצאת אוטומטית (משתנה הסביבה `OneDrive` של Windows), והספרים נשמרים ב-`OneDrive\הסטודיו\<שם הסדרה>\`.
אם הסטודיו נמצא במקום אחר: `setx HAMADAF_STUDIO "D:\OneDrive\הסטודיו"`.

## הפקודות

| פקודה | מה היא עושה |
|---|---|
| `python tools/local_worker.py sync` | מושכת את הריפו ומעתיקה כל ספר סדרה ל-`הסטודיו\<סדרה>\series-book.json`, עם כל פרטי הרפרנסים |
| `python tools/local_worker.py preview <id> <קובץ וידאו> --start 3` | חותכת 5 שניות 9:16 בלי סאונד ל-`previews/<id>.mp4` ומסמנת את הפריט "מוכן" |
| `python tools/local_worker.py bpm <id> <קובץ שמע>` | מודדת BPM משיר ששמור אצלך ורושמת אותו במדף |
| `python tools/local_worker.py eleven <id> --seconds 60 --series <slug>` | יוצרת מוזיקה מקורית בסגנון של שיר מהספרייה (רק מהתגיות, בלי שם האמן) |
| `python tools/local_worker.py publish` | בודקת את הנתונים, עושה קומיט ו-push. Vercel מעדכן את האתר תוך דקה |

ה-id של פריט מופיע בכתובת כשפותחים אותו באתר (`#r-<id>`).

## מפתח ElevenLabs

רק על המחשב שלך, אף פעם לא באתר ולא בריפו:
`setx ELEVENLABS_API_KEY "..."` (ואז פותחים טרמינל חדש). בלי מפתח, הפקודה מדפיסה את הבקשה להדבקה ידנית ב-Eleven Music.

## הרצה אוטומטית

כדי שהספרים יגיעו ל-OneDrive בלי לזכור: Task Scheduler → Create Basic Task → Daily (או כל שעה) →
Program: `python`, Arguments: `tools\local_worker.py sync`, Start in: תיקיית הריפו.

## מה לא עושים

- לא מורידים שירים או סרטונים מיוטיוב. את ה-BPM מודדים רק מקובץ שכבר יש לך.
- רינדור סקילים על קליפ הדמו כבד. אם המחשב איטי, עושים את זה בסשן בענן (AGENT.md, "A preview for every item").
