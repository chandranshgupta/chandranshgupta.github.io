# Chandransh Gupta: portfolio

Live at https://chandranshgupta.github.io

Plain HTML, CSS and JavaScript. There is no framework. A small Python script writes the pages from data files.

## How it fits together

- `data/projects.json`, `data/timeline.json`, `data/site.json` hold every fact on the site. Edit these to add or change a project, a timeline entry or an FAQ answer.
- `src/index.template.html` and `src/project.template.html` are the page shells.
- `build.py` writes `index.html`, one page per project in `projects/`, `sitemap.xml`, `robots.txt`, `llms.txt`, `llms-full.txt`, `index.md`, `404.html` and `site.webmanifest`. Running it twice gives identical files.
- `assets/css/site.css` and `assets/js/*.js` are the styles and scripts. The page policy allows no inline scripts or styles.
- `tools/make_assets.py` draws the share image (`og-cover.jpg`) and the icons.
- `img/` holds the project screenshots. Client work and internal details are redacted before a screenshot is added.

## Commands

```
python build.py                  # rebuild every generated file
python tools/make_assets.py      # redraw the share image and icons
python -m unittest discover -s tests -t .   # run all checks
python -m http.server            # preview at http://localhost:8000
```

Generated files are committed, because GitHub Pages serves them as they are.
