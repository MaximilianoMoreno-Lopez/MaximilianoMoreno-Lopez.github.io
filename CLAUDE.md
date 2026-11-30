# CLAUDE.md — Site Structure & Editing Guide

## Overview

Personal academic website for Maximiliano Moreno-López, built on the **Academic Pages** Jekyll theme and hosted on GitHub Pages. Research focus: climate policy, EU ETS2, distributional impacts, energy transitions.

- Live URL: `https://maximilianomoreno-lopez.github.io`
- Theme base: `academicpages/academicpages.github.io`
- Build: Jekyll (Ruby via `github-pages` gem) + npm (JS minification)

---

## Key Files & Directories

### Site Configuration

**`_config.yml`** — master site settings
- Site title, author info, social links, navigation, analytics
- Defines the four collections: `publications`, `talks`, `teaching`, `portfolio`
- Defines publication categories: `manuscripts`, `working_papers`, `conferences`
- Plugins: jekyll-feed, jekyll-paginate, jekyll-sitemap, jekyll-redirect-from, jemoji

### Content Collections

Each collection lives in its own directory. Every file uses YAML frontmatter.

---

#### `_pages/cv.md` — Curriculum Vitae

Layout: `archive`. Permalink: `/cv/`.
Contains static sections (Education, Experience, Skills, Awards) plus dynamic Jekyll loops that auto-pull entries from `_publications`, `_talks`, and `_teaching`.

```yaml
---
layout: archive
title: "Curriculum Vitae"
permalink: /cv/
author_profile: true
redirect_from:
  - /resume
---
```

---

#### `_publications/` — Research Papers

Filename convention: `YYYY-slug.md` (e.g., `2025-ets2-distributional.md`)

Required frontmatter fields:
```yaml
---
title: "Full paper title"
collection: publications
category: working_papers   # manuscripts | working_papers | conferences
permalink: /publication/YYYY-slug
excerpt: 'One-paragraph abstract shown in listings.'
date: YYYY-MM-DD
venue: 'Journal or venue name'
paperurl: 'https://...'    # leave '' if not yet available
citation: 'Author (Year). Title. Venue.'
---
```

Categories map to display groups defined in `_config.yml`, shown on `/publications/` in this order:
- `working_papers` → Work in Progress
- `conferences` → Policy Reports
- `manuscripts` → Journal Articles

---

#### `_teaching/` — Courses & Modules

Filename convention: `YYYY-institution-course.md`

Required frontmatter fields:
```yaml
---
title: "Course Name (Level)"
collection: teaching
type: "Undergraduate course"   # or Graduate course, Workshop, etc.
permalink: /teaching/slug
venue: "Institution, Faculty/Department"
date: YYYY-MM-DD
location: "City, Country"
---
```

`/teaching/` groups courses by the year of `date`, so a course taught in several years gets **one file per year** (e.g. `2025-sciencespo-mathematics.md` and `2026-sciencespo-mathematics.md`, with distinct permalinks). The optional `since: "YYYY"` field still renders a range next to a title but is no longer the preferred way. The collection has `output: false`: courses appear on `/teaching/` and the CV only, with no page per course.

---

#### `_talks/` — Presentations & Seminars

Filename convention: `YYYY-slug.md`

Required frontmatter fields:
```yaml
---
title: "Talk title"
collection: talks
type: "Seminar"   # Seminar | Conference | Workshop | Invited Talk
permalink: /talks/YYYY-slug
venue: "Institution or conference name"
date: YYYY-MM-DD
location: "City, Country"
---
```

The `markdown_generator/` directory contains Python scripts that auto-generate talk files from a spreadsheet/TSV — prefer that workflow for bulk additions.

---

#### `_data/resources.yml` — Teaching resources

Student-facing notes and handouts. They live on their own page, `/resources/` (`_pages/resources.html`), which has a nav entry; `/teaching/` only carries a link to it. The list is driven by `_data/resources.yml`:

```yaml
- title: "Resource title"
  course: "Mathematics"        # short label shown above the description
  description: "One sentence shown in the list."
  url: /resources/slug/        # internal permalink, or an external URL / /files/x.pdf
```

The handout itself is a normal page in `_pages/` (e.g. `_pages/resource-derivatives.md`) with a matching `permalink`.

**Practice sheets are generated, not hand-written.** `_pages/resource-derivatives-warmup.html`,
`resource-derivatives-100.html` and `resource-derivatives-second.html` are produced by
`tools/gen_practice.py`, which holds the exercise lists and computes every solution with sympy. `_pages/resource-lagrange-practice.html` comes from `tools/gen_lagrange.py` and `_pages/resource-partial-derivatives-practice.html` from `tools/gen_partials.py`, where statements and worked solutions are hand-written and every numeric answer is re-derived with sympy before the page is written. The three fractions-and-exponents sheets (`resource-fractions-exponents-starter|intermediate|upper.html`, under the note `resource-fractions-exponents.md`) come from `tools/gen_algebra.py`: each exercise carries its worked steps as LaTeX plus a sympy expression per step, and the script refuses to write anything unless every step equals the question (calculations), has the same solution set (equations) or equals f / f' (derivatives). Each solution shows one step per line (`<br>` between steps), so a long chain never runs past its card. Those sheets use `ol.practice-list--wide` (wider cards for the step chains), `.practice-instruction`, `.practice-var` and `.practice-tip`. In `gen_practice.py` the second-derivatives sheet (`resource-derivatives-second.html`) also uses `practice-list--wide`, because its answers are long.
The revision booklet (`_pages/resource-revision-booklet.html`, `/resources/revision-booklet/`) comes from `tools/gen_revision.py`, which parses the LaTeX sources in `tools/revision/` (`revision-booklet.tex` compiles to `files/revision-booklet.pdf`, linked only from the page itself, not from `resources.yml`; the solutions are web-only on purpose, so there is no solutions PDF): one card per top-level `\item`, `(a)`/`(b)` sub-items in `.rb-sub` grids (`multicols{N}` becomes `.rb-cols-N`), `\shorthint` and `\answer` as muted notes, and every pgfplots axis redrawn as an inline SVG coloured with the tokens. It re-checks the solutions with sympy and refuses to write if one disagrees or if the two files' numbering differs. Edit the `.tex`, recompile the questions PDF elsewhere if the statements changed (no TeX here), then re-run the script.
To add or fix an exercise, edit the list in that script and re-run it (`pip install sympy && python tools/gen_practice.py`);
do not edit the generated HTML. Each exercise renders as a card with the solution behind a `<details>` toggle,
typeset by MathJax only when opened (`tex2jax_ignore` keeps it out of the initial pass, since MathJax
mis-measures hidden content). The same reveal script lives in `_includes/practice-reveal.html` for the short practice blocks inside the handouts (`_pages/resource-derivatives.md`, `resource-lagrange.md`): a `div.practice#practice` with `ol.practice-list--long`, one `details.practice-sol` per item, then `{% include practice-reveal.html %}`. The script wires up every `div.practice` on the page and finds them by class, not by id: kramdown also gives the handouts' `## Practice` heading `id="practice"`, so `getElementById` would return the heading and no solution would ever be typeset.

`/resources/` groups entries under a heading per course. The section order is the `course_order` list at the top of `_pages/resources.html` (`"Microeconomics,Mathematics,Economics"`; `_pages/resource-micro-maths.md` is the Tutorial 1 companion for the Sciences Po micro course and the page to send students who ask for maths help); a course with no entries is skipped, and anything whose `course` is not on that list lands under **Other**.

**Maths on content pages:** MathJax 3 is loaded in `_includes/footer/custom.html`, only on pages under `/resources/` or with `mathjax: true` in their frontmatter, but kramdown turns `$$...$$` into `<script type="math/tex">`, which MathJax 3 no longer reads — the formula silently disappears. Write display maths as a raw HTML block instead:

```html
<div class="math-display">
\[ f'(x) = \lim_{h \to 0} \frac{f(x+h)-f(x)}{h} \]
</div>
```

Several independent formulas side by side go in one `<div class="math-display math-row">` with one `\[ ... \]` each: they wrap onto the next line instead of being clipped. Keep a row to two or three formulas so none is left alone on the second line, and split a long `A \Longrightarrow B` into two displays in a `.math-row` rather than one wide `\[ \]`.

Keep inline maths as plain Unicode text (*f′(x)*, *x²*, *∂U/∂x*).

**Search descriptions:** `_includes/seo.html` takes `page.description`, then the matching entry's `description` in `_data/resources.yml` (by `url`), then `page.excerpt`, then `site.description`. A resource page listed in `resources.yml` needs no `description:` of its own.

---

#### `_data/opportunities.yml` — Opportunities for students

`/opportunities/` (`_pages/opportunities.html`) lists programmes for students: travel, volunteering, scholarships, traineeships. One YAML entry each; fields are documented at the top of the data file. Two rules keep it from going stale: `when` is always recurring text (never a hard date), and an optional `next_deadline` is shown only while in the future, then hides itself. Programmes open to everyone are written in English (`lang: en`), Spanish-nationality schemes in Spanish (`lang: es`); the template switches its labels accordingly. Groups render in the `group_order` list at the top of the page.

---

#### `_portfolio/` — Projects & Apps

Filename convention: `portfolio-N-slug.md`

Required frontmatter fields:
```yaml
---
title: "Project title"
excerpt: "One-sentence description shown in grid."
collection: portfolio
---
```

Body: describe the project in markdown. Include tech stack, features, and links.

---

#### `_posts/` — Blog

Filename convention: `YYYY-MM-DD-slug.md`

Required frontmatter fields:
```yaml
---
title: 'Post title'
date: YYYY-MM-DD
permalink: /posts/YYYY/MM/slug/
tags:
  - tag1
  - tag2
---
```

---

### Styles

Look: warm charcoal text and headings (nothing blue, he rejected navy), terracotta as the only accent, warm off-white background, warm graphite dark mode, Fraunces (headings) + Inter (everything else). No em dashes, no arrow glyphs in copy.

**Colour tokens** live in `_sass/theme/_default_light.scss` (light) and `_sass/theme/_default_dark.scss` (dark) as CSS custom properties: `--bg`, `--surface`, `--text`, `--heading`, `--muted`, `--border`, `--accent`, `--accent-hover`, `--accent-soft`, `--code-bg`. The theme's own `--global-*` names are mapped onto them in the light file. To change a colour, edit the token; never hardcode a hex in `_custom.scss`. The Sass variables at the top of both theme files must stay identical (both files are imported; the later one wins).

**`_sass/_custom.scss`** is the only stylesheet to edit. It references tokens only, so dark mode needs no overrides there: do not add `html[data-theme="dark"]` blocks or `!important`. Sections in order: base, `.eyebrow` / `.pill` utilities, one 1200px rail, masthead, footer, sidebar, page content, listings, resources, practice sheets, buttons, home, responsive. Fonts load once in `_includes/head/custom.html` (not via `@import` in Sass).

**Home page** is `_pages/home.html` with `layout: home` (`_layouts/home.html`, no theme sidebar). Layout: a sticky profile column on the left (a small script at the end of `home.html` sets `--aside-top`, so a column taller than the screen scrolls until its last line is in view, then stays; photo, name, four linked affiliations under small-caps labels, two buttons, contact links) and a reading column on the right (lead paragraph and intro prose, scaled by `--fit`: a second script in `home.html` sets it between 0.8 and 0.95 on two-column screens so the closing quote ends just above the fixed contact bar; `.profile__main p` has `transition: none` because the theme animates every `p` and the script would otherwise measure the old size; research description with supervisors linked, four most recent publications via Liquid, teaching + resources mini lists, "Beyond research" with the Estrellas del Sur quote last). The affiliations live in `_data/affiliations.yml` (label, name, url, what), shared with the inner-page sidebar (`_includes/author-profile.html`, which shows label and name only, under a role line and above the contact links); edit that file when a role changes.

Reusable classes: `.eyebrow` (small-caps section label; `h2.teaching-level` is styled the same), `.pill` (outlined tag, used for PDF / Slides / BibTeX links), `.button--solid|ghost` (home CTAs), `.more` (text link that closes a list).

Do not edit vendor sass under `_sass/vendor/` or the theme internals in `_sass/include/`, `_sass/layout/`.

---

## Local Development

```bash
# Install Ruby dependencies
bundle install

# Serve with live reload
bundle exec jekyll serve --livereload

# Or with Docker
docker-compose up
```

JavaScript build (only needed after editing JS files):
```bash
npm install
npm run build:js
```

---

## Common Edits

| Task | File to edit |
|---|---|
| Add a paper | Create `_publications/YYYY-slug.md` |
| Add a talk | Create `_talks/YYYY-slug.md` |
| Add a course | Create `_teaching/YYYY-slug.md` |
| Add a project | Create `_portfolio/portfolio-N-slug.md` |
| Add a teaching resource | Create `_pages/resource-slug.md` + entry in `_data/resources.yml` |
| Add an opportunity (scholarship, programme) | Add an entry to `_data/opportunities.yml` (fields documented at the top of the file) |
| Update CV sections | Edit `_pages/cv.md` |
| Change nav links | Edit `_config.yml` → `navigation` |
| Change author info | Edit `_config.yml` → `author` block |
| Change site colors/fonts | Edit the tokens in `_sass/theme/_default_light.scss` / `_default_dark.scss`, then `_sass/_custom.scss` |
| Regenerate the favicon (MML monogram) | `python tools/make_favicon.py` (needs fonttools + pillow; downloads Fraunces itself) |
| Add a blog post | Create `_posts/YYYY-MM-DD-slug.md` |

---

## Notes

- All content files use YAML frontmatter delimited by `---`.
- Archive and CV pages auto-populate via Liquid loops — no manual listing needed.
- The `files/` directory holds downloadable assets (PDF CV, papers). Reference them as `/files/filename.pdf`. The theme's sample files (paper1-3.pdf, slides1-3.pdf, bibtex1.bib) have been removed, as have the template pages `/talkmap.html`, `/cv-json/` and `/terms/`.
- The theme's empty or stub pages (`talks`, `year-archive`, `category-archive`, `tag-archive`, `collection-archive`, `page-archive`, `sitemap.md`) carry `sitemap: false` so they stay out of sitemap.xml. Remove that line from `_pages/talks.html` once real talks are published.
- Images for content go in `images/`. Reference as `/images/filename.jpg`.
- The `_data/` directory holds structured data (navigation, author info overrides).
