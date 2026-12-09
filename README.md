# Health4U – Grade 8 Health

Health4U is an interactive Grade 8 Health course for students in Nepal, based on the CDC Nepal Basic Education Curriculum 2077 (Grade 8 Health). It works like a short online course: five modules, 63 lessons, practice quizzes, labelled medical illustrations, 3D models and a fit-to-screen present mode for the classroom.

## Modules

| Module | Topic | Curriculum codes |
|---|---|---|
| 1 | Human Body: nervous system, endocrine glands, reproductive systems | C1.1–C1.3 |
| 2 | Community Health and Mental Health | C2.1–C2.7 |
| 3 | Nutrition and Food Security | C3.1–C3.3 |
| 4 | Disease, Safety and First Aid | C4.1–C4.6 |
| 5 | Sexual and Reproductive Health | C5.1–C5.5 |

Each module has lesson groups (one per curriculum topic) followed by a review group: key terms, common mistakes, worked examples, a practice quiz, a one-page revision card and sources.

## Opening the site

- **From a folder (no internet needed):** unzip the site and double-click `index.html`. Everything, including the 3D models, works offline.
- **On the web:** upload all files and folders to any static host, for example GitHub Pages. Keep the folder structure as it is.

Use a current version of Chrome, Edge, Firefox or Safari.

## Features

- **Course home, module pages and item pages**, with progress ticks, "Go to next item", estimated study time and a resume button.
- **Labelled medical illustrations** (OpenStax, Servier Medical Art, DBCLS) with explore and label-quiz modes.
- **3D models** of the brain, endocrine glands, heart and lungs, and spine. Tap *Interact* to rotate and select parts.
- **Interactives**: sorters, simulations (CPR rhythm, insulin, airway, water seal), a hazard map, an evacuation drill, charts with current Nepal data and more.
- **Practice quizzes** with instant feedback. A quiz counts as complete at 80% correct.
- **Present mode** for smart boards and projectors (on each module page). Every slide fits the screen with no scrolling. Use Previous/Next, the arrow keys, Page Up/Page Down (presentation clickers), swipe, or press F for full screen and Esc to exit.
- **Printable notes** for each module and a one-page revision card.
- **Revision mode** and **search** across lessons, key terms and curriculum codes.
- **Settings:** light or dark theme, text size, and Lite mode (flat diagrams instead of 3D for slow devices).
- **Teacher mode:** open `index.html#teacher` or add `?teacher=1` to the address. It shows a curriculum coverage map, a time plan, curriculum codes on every lesson and the class activities list.

## Privacy

There are no accounts and no tracking. Progress and settings are saved only in the browser on that device, and *Settings → Reset progress* clears them.

## Folder structure

```
index.html            the whole app (HTML, CSS and JavaScript in one file)
figs/                 medical icons and safety signs (SVG and PNG)
photos/               OpenStax illustrations (JPG); photos/sm/ holds smaller copies for phones
models/               3D models (.gltf.json, plus .gltf.js copies for offline use),
                      three.min.js (r128) and GLTFLoader.js
```

## Editing the content (source files)

`index.html` is generated from the `src/` folder by `build.py`. To change content, edit the files in `src/` and rebuild:

```
python3 build.py
```

`build.py` needs Python 3 and Pillow (`pip install pillow`). It reads the picture sizes so images keep their space while loading.

| File | What it holds |
|---|---|
| `00_head.html`, `10_body.html`, `15_components.css` | Page shell, colours and styles |
| `20_core.js` | Shared helpers: text formatting, blocks, helplines, settings, progress |
| `21_tools.js` | Diagram labelling, quizzes, sorters, 3D loader, lightbox |
| `23_app.js` | Course home, module and item pages, sidebar, search, settings, present mode, teacher mode |
| `30_curriculum.js` | Curriculum items, activities and assessments, with codes |
| `36_auth.js`, `38_figs.js` | Medical illustration settings and the picture list with credits |
| `37_present.js` | Present mode slides and fit-to-screen scaling |
| `39_sources.js` | Sources for each module and the review date |
| `4N_a_unitN.js` | Lessons, key terms, mistakes, worked examples, practice and tasks for module N |
| `4N_b_unitN_ix.js` | Interactives for module N |
| `45_c_figplace.js` | Where each illustration appears in the lessons |
| `45_d_keys.js` | The "Quick look" key points for every lesson |
| `99_boot.js` | Start-up and click handling |

## Data and fact sources

Facts, laws and helpline numbers were last checked in December 2026. Main sources:

- CDC Nepal, Basic Education Curriculum 2077 (Grade 8 Health)
- Nepal Demographic and Health Survey 2022 (child and women's nutrition, anaemia)
- Nepal Burden of Disease 2019, Nepal Health Research Council and Ministry of Health and Population (causes of death); IHME 2023 estimates via Our World in Data
- Global Hunger Index 2026 (Welthungerhilfe and Concern Worldwide)
- World Health Organization fact sheets; IFRC First Aid Guidelines; Nepal Law Commission (acts and penalties)

Each module's *Sources* page lists its sources with links.

## Credits and licences

| Material | Source | Licence |
|---|---|---|
| Anatomy illustrations | OpenStax, *Anatomy and Physiology 2e* | CC BY 4.0 |
| Medical icons | Servier Medical Art (via Bioicons) | CC BY 3.0 |
| People and health-care scenes | DBCLS (via Bioicons) | CC BY 4.0 |
| Some icons | Xi Chen, Fabian Mikulasch, KeHan (via Bioicons) | CC0 |
| Safety signs | ISO 7010 drawings from Wikimedia Commons, via the isosigns package by Ben Steinhauer | LPPL 1.3c |
| 3D anatomy models | BodyParts3D, © The Database Center for Life Science | CC BY-SA 2.1 Japan |
| 3D engine | three.js r128 and GLTFLoader | MIT |

The *Image credits* page in the app lists every illustration and its source.

## Content notes

The reproductive health lessons use schematic diagrams and medical illustrations only. Helplines shown in the app: 1098 (Child Helpline), 1166 (mental health support), 1145 (National Women Commission), 1143 (sexual and reproductive health advice), 102 (ambulance), 100 (police), 101 (fire brigade).

Health information in Health4U is for learning. For personal health questions, talk to a parent, a teacher or a health worker.

---

Designed by Rajat
