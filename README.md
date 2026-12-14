# Stride 2 — personal training app

A mobile-first fitness coach for one person: a 27-year-old software engineer in India (180 cm, 89 kg, 38 in waist), who works nights and has lower back pain. No backend, no accounts, no subscriptions. All data stays in the browser (localStorage).

## What's inside

| Path | What it is |
|---|---|
| `index.html` | Standalone app. Open it directly in any modern browser. |
| `pwa/` | Installable PWA build: same app + manifest, service worker, icons. Works offline after first load. |
| `data/exercises.json` | 34 exercises with muscles, rest, weight step, form cues, common mistakes and an alternative. |
| `data/programme.json` | Four plans, the weekly schedule, 24-week phases and deload weeks. |
| `data/meal-plan.json` | South Indian meal plan with kcal, protein, carbs and fat per meal. |
| `MEDIA.md` | Where the exercise animations come from, the licence position and the exercise-to-animation mapping. |
| `tests/run_tests.py` | 69 browser checks (Playwright). |
| `build.py` | Rebuilds `pwa/index.html` from `index.html`. |

## Run locally

```bash
cd pwa && python3 -m http.server 8080   # open http://localhost:8080
```
The service worker needs `http://localhost` or HTTPS. Opening `index.html` as a file still works, just without offline install.

## Deploy (free)

Upload the contents of `pwa/` to any static host: GitHub Pages, Netlify, Cloudflare Pages or Vercel. On Android Chrome, use **Install app**. On iPhone Safari, use **Share → Add to Home Screen**. When you change files, bump `VERSION` in `pwa/sw.js` so phones fetch the update.

## Tests

```bash
pip install playwright && playwright install chromium
python3 tests/run_tests.py            # tests index.html
SHOTS=./shots python3 tests/run_tests.py
```
The tests cover reminder timing and smart-skips, snooze, system notifications (stubbed), the calendar file, animation mapping against the dataset, programme logic, progression, weekly streaks, v1→v2 migration, backup validation, CSV injection, the guided-workout timers (with a fake clock), recovery after a reload, pause, swap, the desk-reset timer, dark mode and layout overflow at 360/390 px.

## Data and backups

- Storage key `stride-v2`. On first load, Stride 3 (ChatGPT) data under `stride-fitness-v1` is migrated automatically. Plan numbers and exercise names are mapped to the new ids.
- **More → Download backup** gives full JSON; **Restore** validates and migrates before replacing anything.
- **Workouts CSV** gives one row per set. **Health CSV** gives one row per day (weight, waist, BMI, steps, sleep, nap, water, desk breaks, meals, habits). Both carry a UTF-8 BOM for Excel, and cells starting with `= + @` are escaped.
- Inside the Claude artifact viewer, file downloads are blocked by the sandbox. Use **Copy backup** there, or use the PWA build.

## Training logic

- **Weekly split:** Mon Upper A, Tue Lower A, Wed optional home, Thu Upper B, Fri Lower B, Sat optional home/cardio, Sun rest. A missed gym day can be moved to any other day that week (Today shows a catch-up prompt).
- **Phases:** Re-entry (weeks 1–4) 2×12–15 at RIR 3–4 → Build (5–10) 3×10–12 → Strength (11–18) compounds 8–10 → Consolidate (19–24) compounds 4×6–8. Deloads in weeks 10, 18 and 24.
- **Pain-aware:** if back pain averages 4/10 or more over the last 3 sessions, ranges are held at Build level. Hip-hinge exercises stay locked until the physio box is ticked. Loaded gym days need the clearance box.
- **Progression:** if every set hit the top of the range and pain didn't rise 2+ points, suggest the smallest weight step. If any set fell below the range, hold the weight. If pain rose, suggest about 10% lighter. Suggestions only pre-fill the inputs; you can always edit them.
- **Time available:** 30 min = top 4 priorities (always including core), 45 = 5, 60 = 7, 90/120 = all plus more cardio and mobility, never more lifting.
- **Streak:** any 4 gym sessions Mon–Sun. The current week doesn't break the streak until it's over. Home and rest days never count against you.

## Reminders

More → Reminders. Turn on, allow notifications, set quiet hours (default 3:00–8:30 AM), and tune each one:

| Reminder | Default | Skips itself when… |
|---|---|---|
| Weigh-in and waist | 8:45 AM | already logged today |
| Breakfast / lunch / pre-workout / post-workout / dinner | 9:00, 12:30, 3:00, 5:00, 8:30 | that meal is ticked |
| Nap | 1:00 PM | never |
| Gym | 3:15 PM (names today's workout) | rest day or already trained |
| Desk break | every 50 min, 5:30 PM–2:30 AM | you took a break recently or a workout is running |
| Water | every 2 h, 9:30 AM–11 PM | you are on pace or hit the goal |
| Wind-down | 2:25 AM | never |
| Weekly backup | Sunday 11:00 AM | never |
| Night snack | 11:30 PM, off by default | ticked |

Cards appear at the top of every screen with one-tap actions (Ate it, +250 ml, Start reset, Snooze 10 min). If the page is hidden, a system notification is raised as well; tapping it opens the right tab. A reminder more than an hour late (45 min for the gym) is not shown, so opening the app at 4 PM won't replay breakfast.

**Honest limit:** a web app can only fire while it is open or alive in the background. Phones freeze idle web apps. For alerts that always arrive, use **Calendar alarms (.ics)** in the same section: it makes repeating events with alarms you can import into Google Calendar or your phone calendar. Times are floating (your device's local time).

## Browser-dependent features

Wake lock (Chrome, Edge, Safari 16.4+), vibration (Android only; iOS ignores it), sound cues (after the first tap), system notifications (need permission; on iPhone only for an installed Home Screen app). The app works without any of these.

## Known limitations

- Exercise animations are loaded live from the exercises-dataset repo (© Gym visual) and are not bundled; see `MEDIA.md` for the licence position. 31 of 34 exercises have one; 7 are marked "closest movement".
- Reminders fire only while the app is open or alive in the background, because there's no backend for push. Use the calendar file for guaranteed alerts.
- Calorie and macro values are estimates from standard Indian food composition values; cooking varies.
- This is not medical advice. Get your back assessed before loaded training.
