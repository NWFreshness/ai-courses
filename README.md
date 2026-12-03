# AI Courses

Self-contained courses on AI engineering, published with GitHub Pages.

**Read them:** https://nwfreshness.github.io/ai-courses/

| Course | What it covers |
|---|---|
| [LLM Engineering](https://nwfreshness.github.io/ai-courses/llm-engineering/) | 8 weeks of LLM products, from API calls to RAG, fine-tuning and agents; syllabus follows Ed Donner's [llm_engineering](https://github.com/ed-donner/llm_engineering) |
| [Agentic AI](https://nwfreshness.github.io/ai-courses/agents/) | 6 weeks of agents: a loop by hand, five frameworks, MCP and a multi-agent capstone; syllabus follows Ed Donner's [agents](https://github.com/ed-donner/agents) |
| [Harness Engineering](https://nwfreshness.github.io/ai-courses/harness-engineering/) | Building production-grade agent harnesses |
| [AI Forward Deployed Engineer](https://nwfreshness.github.io/ai-courses/ai-fde/) | 3 weeks, one client project: a claims agent that's evaluated, durable, secured, deployed to AWS and handed over; syllabus follows Ed Donner's [undercover](https://github.com/ed-donner/undercover) |
| [Applied AI for Small Business](https://nwfreshness.github.io/ai-courses/smb-ai/) | 3 weeks, one client: find, prove, build and run AI that pays for itself in a small business, and do it as a consulting practice; researched against 2026 data, prices and law |
| [Proving Ground: Portfolio Projects](https://nwfreshness.github.io/ai-courses/projects/) | Five projects, two client demos and two capstones (private and public sector) that prove the other courses' skills with evals, demo scripts and agent kits |

Every course works on phones, saves progress in the browser, has a hands-on simulator and a "Build it with an agent" kit in every module, and has no external dependencies. The hub page shows progress across all of them.

To help it stick, the [Review page](https://nwfreshness.github.io/ai-courses/review/) runs a spaced-repetition deck of recall cards (a module's cards join when you mark it complete) and a mixed quiz across every course. Each course also ends every section with a mixed review drawn from all earlier modules, weighted toward questions you've missed. Progress can be exported and imported to move it between devices.

## Layout

```
build.py                    builds everything into site/
engine/head.html            shared page shell: CSS, sidebar, top bar
engine/tail.html            shared scripts: navigation, quizzes, progress, animation
engine/sims.js              toolkit for the hands-on simulators (sliders, toggles, logs, charts)
engine/mixed.js             mixed-review quizzes, shared by the courses and the Review page
hub/index.html              the course list
hub/review.html             the Review page: spaced-repetition deck, mixed quiz, export/import
courses/<slug>/course.json  title, colors, storage key, hero type, hub card
courses/<slug>/course.css   optional course-specific styles
courses/<slug>/m00.html …   the course's sections, in file-name order
courses/<slug>/sims.js      optional: the course's simulators
courses/<slug>/agent-kits.md optional: per-module briefs, review prompts and checklists for coding agents
courses/<slug>/cards.md     optional: recall cards for the Review page, per module
```

## Working on it

```sh
python3 build.py                      # writes site/
python3 -m http.server 8000 -d site   # then open http://localhost:8000
```

Use a local server rather than opening the files directly, so links between courses resolve.

## Adding a course

1. Copy an existing folder in `courses/` to `courses/<new-slug>/`.
2. Edit `course.json`: `slug`, `title`, `subtitle`, a unique `storage` key (progress is stored under it), `hero` (`loom`, `tokens`, `trace`, `queue`, `day` or `matrix`, or add a new hero function in `build.py`), and the hub card fields (`accent`, `blurb`, `time`, `motif`).
3. Write sections as `m00.html` (start page), `m01.html`, … Each is a `<section class="module" id="…" data-title="…" data-wire="…" data-group="…">`. Sections with ids `m0`, `m1`, … count as modules for progress.
4. Code samples can be written plain inside `<code class="hl-py">`, `hl-sh` or `hl-yaml`; the build adds syntax coloring.
5. For a simulator, add `<div class="sim" data-sim="name" data-title="…" data-lede="…" style="--wire:var(--w3)"></div>` to a module and `Sim.register("name", function (body) { … })` to the course's `sims.js`.
6. For agent kits, add an `agent-kits.md` with a `=== setup | …` section (intro, then `--- brief` holding the starter AGENTS.md) and one `=== m3 | What you build` section per module with `--- brief`, `--- review` and `--- check` (one `- item` per line). The build puts each kit before the module's takeaways.
7. For recall cards, add a `cards.md` with one `=== m3` line per module, then `Q:` and `A:` lines (backticks become code). A card's schedule is keyed by its question, so rewording one resets it. Module quizzes need no extra work: the build gathers them for the mixed reviews, which appear at the end of each `data-group` section once two new quizzes have arrived since the last one.
8. Run `python3 build.py` and push. The workflow in `.github/workflows/pages.yml` rebuilds and deploys on every push to `main`.

## GitHub Pages setup (one time)

Repo **Settings → Pages → Source: GitHub Actions**. Don't choose either of the suggested starter workflows; this repo already has its own.
