# Notes on the website

The marketing site of [Trempé for iOS](../training-ios), a paid workout journal: plain HTML, CSS and
JavaScript, no dependency, published on GitHub Pages. English at the root, French in `fr/`. The app will be in both
languages at launch; its screens here are still the French ones, and the English FAQ says so.

```
src/                 The words of each page, and the sharing image. The French pages are in src/fr/
assets/              site.css, site.js, timer.js, plates.js, fonts, icons, the film, the routines' photos, screens
scripts/build.py     Writes the pages (Python's standard library only). Its settings are at the top
scripts/english.py   The English words of the lists, the frame and the titles
scripts/capture-screens.sh   Captures the app's screens in a simulator of its own
scripts/og.sh        Renders the sharing image
```

The HTML at the root, `support/`, `privacy/`, `terms/` and `fr/` is generated: edit `src/`, then

```sh
python3 scripts/build.py
python3 -m http.server 8000   # http://localhost:8000
```

A change of words is made twice: `src/home.html` and `src/fr/home.html`, the lists of `english.py` and `build.py`, and
the two halves of `WORDS` in `site.js`.

`site.css` is written inside each page by the build, so a change of style also needs one.

## Settings, at the top of scripts/build.py

- `NAME`: also drawn in `src/name.svg`, its letters spread to fill the width, which the sharing image uses (run `scripts/og.sh` after).
- `BASE_URL`: `https://trempeapp.com/`. The build writes the domain in `CNAME`, for GitHub Pages.
- `APP_STORE_ID`: empty before the launch, when the page says « Coming soon ».
  Once set, these words become buttons that lead to the App Store and the smart banner appears.

The site never mentions a price: the App Store does.

## The page

After instrument.com: the name across the page, a film under it, and a page whose colour changes as it is read
(`data-tone`: white, coral, white, black, gray). Archivo at its widest for the name and the numbers, Instrument
Serif for the sentences, Instrument Sans for the rest. Square corners,
and one colour: coral, with black, white and gray.

- **The film**, `assets/video/fentes.mp4`, is six seconds that loop: the picture in black and white and, below it at
  half size, the outline of the person. `site.js` draws the room, two lines of type, then the person over them.
  The type is uncovered in place, and changes each time the clip starts again. `scenes`, in `WORDS`, holds the words.
  A part of Mixkit's clip 52110
  (https://mixkit.co/free-stock-video/a-young-woman-clad-in-black-workout-attire-exercise-at-52110/).
- `fentes-small.mp4` is the same film for phones, 960 pixels wide: `swift scripts/small-film.swift` writes it.
- **The routines' photos**, `assets/routines/`, are frames of Mixkit's clips 52112, 44414, 5048, 44436, 40234, 40237,
  780, 40245, 52108, 44410, 52316 and 731, in black and white. The loops of the formats, `assets/formats/`, come
  from 52088, 44435, 40248, 40245, 44414, 735, 52102 and 52118. Every clip's page gives it the Mixkit Stock Video Free
  License, which allows commercial use.
- **Two cards for two people**: those who build their routines from A to Z, and those who just note « jambes ».
  Each has something to touch, a small routine builder and the quick log. Nothing is stored.
- **The timers** (`tabata`, `emom`, `amrap` in `src/`) share `assets/timer.js` with the home page. `TIMERS` in `build.py` holds
  their fields. Their settings live in the page's address, nothing is stored.
- **The plate calculator** (`disques` in `src/`) uses `assets/plates.js`. Its plates, bar and order follow the app's `Load.swift`;
  `BARS` in `build.py` writes the tables of usual loads.
- **The guides** (`choisir`, `sans-materiel`) are listed in `GUIDES` with their publication day. Their sessions follow
  `RoutineLibrary.swift` and `FormatGuide.swift`, and their buttons open a timer already set.
- **`llms.txt`** is written by the build from the pages' titles, their descriptions, the FAQ and `LINKS`, the tools' settings.
- The screens have a `-small` twin, 480 pixels wide, for phones: `cwebp -q 82 -resize 480 0 builder.webp -o builder-small.webp`.
- **« Lancer un vrai Tabata »** starts four minutes which follow the clock, beep, and keep the screen on where
  the browser allows it.
- The routines come from the app's `RoutineLibrary.swift`: keep `ROUTINES` in `build.py` in step.
- `FORMATS` and `EXERCISES` in `build.py` follow the app's `WorkoutFormat.swift` and `Exercise.swift`.

The carousel can be paused, and everything is still under « Reduce motion ».

## Publishing

Push to `main` with Settings › Pages › Source set to « GitHub Actions ».
With that source GitHub ignores the `CNAME` file: also write `trempeapp.com` in Settings › Pages › Custom domain, and
point the domain's DNS records to GitHub Pages.
