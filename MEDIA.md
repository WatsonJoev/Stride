# Exercise media manifest

## Source

Animations come from the public repository **hasaneyldrm/exercises-dataset** (https://github.com/hasaneyldrm/exercises-dataset).
The repository's *code, data and instruction text* are MIT. Its **media (GIFs and thumbnails) is © Gym visual** (https://gymvisual.com/), included there with the rights holder's permission at 180×180 only.

## How Stride uses it (and why)

- Stride **does not copy or bundle any of the media.** There are no GIFs in this zip or in the page.
- The app loads each animation live from `raw.githubusercontent.com` (falling back to `cdn.jsdelivr.net/gh/...`) when you open an exercise, shows it at its native 180×180, and prints "© Gym visual · gymvisual.com" under every one, as the repository requires.
- The service worker keeps animations you have already viewed in your own browser cache, so they replay offline. Nothing is redistributed.
- Gym visual's terms (https://gymvisual.com/content/3-terms-and-conditions-of-use) prohibit redistributing media and say sensitive topics such as health need written permission. The repository states that cloning it is not a licence. For a private app for your own use this is low risk, but **if you ever publish or share Stride with other people, get permission or a licence from Gym visual first.**

## Mapping (31 of 34 exercises)

Each pick was checked by looking at the frames. "Closest" means the dataset has no exact variation.

| Stride exercise | Dataset id and name | Match |
|---|---|---|
| Machine chest press | 0577 lever chest press | exact |
| Incline machine press | 1299 lever incline chest press | exact |
| Lat pulldown | 2330 cable lat pulldown full range of motion | exact |
| Neutral-grip pulldown | 0818 twin handle parallel grip lat pulldown | exact |
| Chest-supported row | 1350 lever seated row | exact |
| Machine row | 0588 lever narrow grip seated row | exact |
| Seated dumbbell shoulder press | 0405 dumbbell seated shoulder press | exact |
| Seated lateral raise | 0396 dumbbell seated lateral raise | exact |
| Cable face pull | 0203 cable rear delt row (with rope) | closest |
| Reverse pec deck | 0602 lever seated reverse fly | exact |
| Cable triceps pushdown | 0201 cable pushdown | exact |
| Seated cable overhead extension | 0194 cable overhead triceps extension (rope) | closest (standing) |
| Seated dumbbell curl | 0391 dumbbell seated curl | exact |
| Seated hammer curl | 1648 dumbbell alternate seated hammer curl | exact |
| Dead bug | 0276 dead bug | exact |
| Side plank (from knees) | 0705 side bridge v. 2 | closest (straight legs) |
| Goblet box squat | 1760 dumbbell goblet squat | closest (no box) |
| Leg press | 1463 sled 45° leg press (side pov) | exact |
| Seated leg curl | 0599 lever seated leg curl | exact |
| Leg extension | 0585 lever leg extension | exact |
| Glute bridge | 3013 low glute bridge on floor | exact |
| Cable pull-through | 0196 cable pull through (with rope) | exact |
| 45° back extension | 0489 hyperextension | exact |
| Low step-up | 0431 dumbbell step-up | closest (dumbbells, no rail) |
| Supported split squat | 2368 split squats | closest (no support) |
| Machine hip abduction | 0597 lever seated hip abduction | exact |
| Seated calf raise | 0594 lever seated calf raise | exact |
| Supported calf raise | 1373 bodyweight standing calf raise | exact |
| Incline push-up | 0493 incline push-up | exact |
| Wall push-up | 0659 push-up (wall) | exact |
| Band or towel row | 0990 band one arm twisting seated row | closest |

**No animation exists in the dataset** for bird dog, box sit-to-stand and machine hip thrust. Stride shows "No animation exists for this exercise in the library" and the written cues rather than an unrelated clip.

## Earlier versions

Stride 3 (ChatGPT) linked 11 Wikimedia Commons clips. Six that I checked did not exist, so none were kept.

## Limits

- Needs internet the first time you open each animation. The in-chat preview of the page blocks remote images, so animations only show in the standalone file or the PWA.
- GitHub or jsDelivr being down or blocked shows a text fallback; the app keeps working.
