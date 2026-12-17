<p align="center">
  <img src="assets/readme/cg-favicon.gif" alt="CG" width="72">
</p>

<h1 align="center">Chandransh Gupta — Portfolio</h1>

<h3 align="center">A zero-framework, blueprint-inspired personal portfolio built from JSON data and static templates.</h3>

<p align="center">
  <b>Plain HTML, CSS &amp; vanilla JS</b> · <b>deterministic Python builder</b> · <b>self-hosted fonts &amp; assets</b> · <b>strict CSP</b> · <b>NDA redaction built in</b>
</p>

<p align="center">
  <a href="https://chandranshgupta.github.io">Live site</a> ·
  <a href="#screenshots">Screenshots</a> ·
  <a href="#how-it-fits-together">Architecture</a> ·
  <a href="#commands">Commands</a>
</p>

| Highlight | What it does |
|---|---|
| **Zero runtime dependencies** | Plain HTML5, CSS3, and vanilla JavaScript—no React, no bundler, no third-party CDN calls |
| **Data-driven static build** | `build.py` compiles `data/*.json` and `src/*.template.html` into deterministic static HTML, XML, Markdown, and JSON-LD |
| **Day &amp; night themes** | Blueprint light and deep-navy dark themes persisted in `localStorage`, with an interactive ASCII portrait on `<canvas>` |
| **Fast keyboard navigation** | `Ctrl+K` / `⌘K` command palette for instant project jump, section navigation, theme toggle, and external links |
| **Standalone project pages** | Every public project gets its own `/projects/<slug>/` page with per-project Open Graph image, canonical URL, and JSON-LD |
| **NDA-aware redaction** | `full: true` projects and `redact: true` timeline entries are suppressed from generated pages, sitemaps, Markdown, and `llms*.txt` |
| **Search &amp; AI discovery** | Generates `sitemap.xml`, `robots.txt`, `index.md`, `llms.txt`, `llms-full.txt`, and `site.webmanifest` automatically |
| **Strict security posture** | `<meta>` CSP (`script-src 'self'`, `object-src 'none'`, `base-uri 'none'`, `form-action 'none'`), `noopener` on external links, and automated security tests |

## Screenshots

| Day theme (Blueprint) | Night theme |
|---|---|
| ![Portfolio home page in light theme](assets/readme/home-light.png) | ![Portfolio home page in dark theme](assets/readme/home-dark.png) |

| Project detail sheet (`#project-01`) | Command palette (`Ctrl+K`) |
|---|---|
| ![Project modal sheet overlay](assets/readme/project-sheet.png) | ![Command palette quick navigation](assets/readme/command-palette.png) |

![Standalone project page at /projects/sarvadrishti/](assets/readme/project-page.png)

## Design & trade-offs

- **No framework, no build bloat.** Everything runs directly in the browser with vanilla JS, CSS custom properties, and a lightweight same-origin Web Worker (`assets/js/favicon-clock.js`) for the animated favicon and tab title.
- **Deterministic generation.** Running `python build.py` twice produces byte-identical output across `index.html`, `404.html`, `projects/*/index.html`, `sitemap.xml`, `robots.txt`, `llms.txt`, `llms-full.txt`, `index.md`, and `site.webmanifest`.
- **Self-hosted everything.** Fonts (`fonts/archivo-latin.woff2`, `fonts/newsreader-latin.woff2`), scripts, styles, and project screenshots live in the repository—no external analytics, trackers, or third-party font CDNs.
- **Honest trade-offs:**
  - Generated HTML/discovery files are committed to git so GitHub Pages can serve the repository root as-is (`.nojekyll`).
  - `tools/make_assets.py` uses Pillow and `C:/Windows/Fonts/consola.ttf` locally to render `og-cover.jpg` and the PNG/ICO icon set.
  - Because GitHub Pages serves static files without custom response-header config in-repo, CSP is enforced via `<meta http-equiv="Content-Security-Policy">` (which cannot set `frame-ancestors` or transport headers like HSTS).

## How it fits together

| Path | Role |
|---|---|
| `data/site.json`, `data/projects.json`, `data/timeline.json` | Single source of truth for bio, projects, timeline, and FAQ |
| `src/index.template.html`, `src/project.template.html` | HTML5 shells with strict `<meta>` CSP and template markers |
| `build.py` | Deterministic static generator for pages, JSON-LD, `sitemap.xml`, `robots.txt`, `llms*.txt`, `index.md`, `404.html`, and `site.webmanifest` |
| `tools/make_assets.py` | Offline Pillow generator for `og-cover.jpg`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, and `favicon.ico` |
| `assets/css/site.css` | Blueprint grid, typography, day/night theme tokens, and responsive layout |
| `assets/js/app.js` | Modal sheet (`#project-<no>`), command palette (`Ctrl+K`), filters, theme toggle, and `#ascii` canvas |
| `assets/js/favicon-animate.js`, `favicon-clock.js`, `tab-title.js` | Same-origin Web Worker timer and animated favicon/tab title |
| `img/` | Project screenshots (client work and internal details redacted before commit) |
| `tests/` | 7 `unittest` suites covering data integrity, home/project pages, discovery outputs, icons/OG tags, title rotation, and security invariants |

## Commands

```powershell
python build.py                              # rebuild all HTML, XML, Markdown, and manifest outputs
python tools/make_assets.py                  # regenerate og-cover.jpg and root icon files
python -m unittest discover -s tests -t .    # run all 7 test suites
python -m http.server                        # preview locally at http://localhost:8000
```

## Verification

The test suite (`tests/test_assets.py`, `tests/test_data.py`, `tests/test_discovery.py`, `tests/test_home.py`, `tests/test_pages.py`, `tests/test_security.py`, `tests/test_title.py`) checks:
- Strict `<meta>` CSP, zero inline scripts/styles/event handlers, and no `eval`/`new Function`/`document.write`/`insertAdjacentHTML`.
- `rel="noopener"` on every `target="_blank"` link and `window.open()` call, plus host allowlisting on external URLs.
- No `</` breakout in embedded JSON/JSON-LD script blocks.
- Suppression of `full: true` NDA projects from generated pages, sitemaps, Markdown, and `llms*.txt`, and no private files (`.env`, `*.key`, `*.pem`, `docs/`, `.local.`, `.superpowers/`) tracked in git.
