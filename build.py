"""Builds the whole site from data/*.json and src/*.template.html.

Run:  python build.py
Writes: index.html (and, from later steps, project pages and discovery files).
Everything it writes is derived, so running it twice gives byte-identical files.
"""
import re
import glob, hashlib, html, json, os, shutil
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_URL = "https://chandranshgupta.github.io"
CSP = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'"
STATUS = {"public": "Public", "private": "Private", "dev": "Building"}
KIND = {"work": "Work", "award": "Award", "build": "Build", "learn": "Learning", "community": "Community"}
PIN = ('<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M7.5.8 11.2 4.5 9.7 6 8.4 5l-1.6 1.6.5 2.5L6 9.9 '
       '4.1 8 1 11.1.9 11l3.1-3.1L2.1 6l.8-1.3 2.5.5L7 3.6 6 2.3z"/></svg>')


def path(*parts):
    return os.path.join(ROOT, *parts)


def load(name):
    with open(path("data", name), encoding="utf8") as f:
        return json.load(f)


def visible(projects):
    # Hinglish: "hidden": true wale project kahin publish nahi hote; baaki ke number bina gap ke dobara lagte hain
    kept = [p for p in projects if not p.get("hidden")]
    new_no = {p["no"]: i for i, p in enumerate(kept, 1)}
    return [dict(p, no=new_no[p["no"]], related=[new_no[r] for r in p.get("related", []) if r in new_no]) for p in kept]


def asset_url(url):
    # Hinglish: CSS/JS URL me content hash, taaki file badalte hi browser aur service worker dono naya fetch karein
    with open(path(*url.lstrip("/").split("/")), "rb") as f:
        digest = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()[:8]
    return "%s?v=%s" % (url, digest)


def write(rel, text):
    if rel.endswith(".html"):
        text = re.sub(r'(href|src)="(/assets/(?:css|js)/[^"?]+)"', lambda m: '%s="%s"' % (m[1], asset_url(m[2])), text)
    full = path(*rel.split("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf8", newline="\n") as f:
        f.write(text)


def esc(s):
    return html.escape(str(s), quote=True)


def image_size(img):
    # Hinglish: missing screenshot pe clear error dene ke liye explicit file check
    img_path = path("img", img + ".jpg")
    if not os.path.isfile(img_path):
        raise FileNotFoundError(f"Missing screenshot image: {img_path}")
    with Image.open(img_path) as im:
        return im.size


def art_html(p, lead=False):
    """The picture frame of a project: a real screenshot, or a hatched panel for withheld ones."""
    if p.get("full"):
        return '<span class="art withheld empty">Withheld</span>'
    w, h = image_size(p["img"])
    contain = p.get("fit") == "contain"
    load = 'fetchpriority="high"' if lead else 'loading="lazy"'      # the lead image is the largest paint on a project page
    return ('<span class="art%s"><img class="%s" src="/img/%s.jpg" alt="Screenshot of %s" width="%d" height="%d" %s></span>'
            % (" on-black" if contain else "", "contain" if contain else "", p["img"], esc(p["title"]), w, h, load))


def card_html(p, i):
    name = "Withheld project" if p.get("full") else p["title"]
    pin = '<span class="pinmark">%sPinned</span>' % PIN if p.get("pinned") else ""
    badge = '<span class="badge">%s</span>' % esc(p["badge"]) if p.get("badge") else ""
    if p.get("full"):
        # Hinglish: screen reader ke liye sr-only text aur decorative bars pe aria-hidden
        text = ('<h3><span class="sr-only">Withheld project under NDA</span>'
                '<span class="redact-bar bw-62" aria-hidden="true"></span></h3>'
                '<p aria-hidden="true"><span class="redact-bar bw-94"></span>'
                '<span class="redact-bar bw-58"></span></p>')
        stack = ""
    else:
        text = "<h3>%s</h3><p>%s</p>" % (esc(p["title"]), esc(p["short"]))
        stack = esc(", ".join(p["tags"]))
    return (
        '  <article class="fig%s d%d" data-no="%d" data-status="%s" data-lens="%s">\n'
        '    <div class="meta"><span class="fno">%02d%s</span><span class="st %s">%s</span></div>\n'
        '    %s\n    %s\n    <div class="text">%s</div>\n'
        '    <div class="foot"><span class="stack">%s</span>'
        '<button type="button" class="fig-btn" data-no="%d" aria-label="Open project %d, %s%s">'
        '<span class="go">See details</span></button></div>\n  </article>'
        % (" featured" if p.get("featured") else "", i % 3, p["no"], p["status"], " ".join(p["lens"]),
           p["no"], pin, p["status"], STATUS[p["status"]],
           art_html(p), badge, text, stack,
           p["no"], p["no"], esc(name), ", pinned" if p.get("pinned") else ""))


def cards_html(projects):
    return "\n".join(card_html(p, i) for i, p in enumerate(projects))


def timeline_html(timeline):
    rows = []
    for e in timeline:
        redact = (' <span class="redact rw-22" tabindex="0" data-why="Withheld under government NDA.">withheld under NDA</span>'
                  if e.get("redact") else "")
        rows.append('<li data-k="%s"><time>%s</time><div><b>%s</b><span class="kind">%s</span><p>%s%s</p></div></li>'
                    % (e["k"], esc(e["d"]), esc(e["t"]), KIND[e["k"]], esc(e["p"]), redact))
    return "\n".join(rows)


def pagelinks_html(projects):
    items = "".join('<li><a href="/projects/%s/">%s</a></li>' % (p["slug"], esc(p["title"])) for p in shown(projects))
    return '<nav class="pagelinks" aria-label="Project pages"><h3>Open a project’s own page</h3><ul>%s</ul></nav>' % items


def answer_html(site):
    return ('<section class="answer" aria-labelledby="h-ans">\n  <div class="wrap">\n    <h2 id="h-ans">Who is %s?</h2>\n'
            '    <p class="lead">%s</p>\n  </div>\n</section>' % (esc(site["name"]), esc(site["bio_answer"])))


def faq_html(site):
    items = "\n".join("      <div><dt>%s</dt><dd>%s</dd></div>" % (esc(f["q"]), esc(f["a"])) for f in site["faq"])
    return ('<section id="faq" aria-labelledby="h-faq">\n  <div class="wrap">\n    <h2 id="h-faq">Questions people ask</h2>\n'
            '    <p class="sub">Short answers, in plain words.</p>\n    <dl class="faq">\n%s\n    </dl>\n  </div>\n</section>' % items)


def json_for_script(payload):
    """JSON for a script tag. '<' is escaped so the data can never close its own script tag."""
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def data_json(site, projects, timeline):
    # Hinglish: modal images me CLS rokne ke liye har shown project me w/h pass karte hain
    enriched = []
    for p in projects:
        # Hinglish: full-page wali lambi fields home page me nahi bhejte, taaki index.html halka rahe
        item = {k: v for k, v in p.items() if k not in ("points", "steps", "story", "limits", "gallery", "lineage", "facts", "measured", "coauthors")}
        if p.get("gallery"):
            item["shots"] = len(p["gallery"])
        if not item.get("full"):
            item["w"], item["h"] = image_size(item["img"])
        enriched.append(item)
    return json_for_script({"projects": enriched, "timeline": timeline, "art": site["art"], "title_messages": site["title_messages"]})


def ld_script(*nodes):
    """JSON-LD blocks. '<' and line separators are escaped so a title can never close or break the script tag."""
    out = []
    for n in nodes:
        body = (json.dumps(n, ensure_ascii=False, separators=(",", ":"))
                .replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))
        out.append('<script type="application/ld+json">%s</script>' % body)
    return "\n".join(out)


def person(site):
    return {"@type": "Person", "@id": SITE_URL + "/#person", "name": site["name"], "jobTitle": site["jobTitle"],
            "url": SITE_URL + "/", "description": site["bio_answer"], "sameAs": list(site["links"].values()),
            "knowsAbout": site["knowsAbout"],
            "alumniOf": [{"@type": "CollegeOrUniversity", "name": n} for n in site["alumniOf"]],
            "homeLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressCountry": "IN"}}}


def jsonld_home(site):
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": SITE_URL + "/#website", "name": site["name"], "url": SITE_URL + "/", "inLanguage": "en",
         "description": site["description"]},
        {"@type": "ProfilePage", "@id": SITE_URL + "/#profile", "url": SITE_URL + "/", "name": site["name"] + ": " + site["jobTitle"],
         "isPartOf": {"@id": SITE_URL + "/#website"}, "mainEntity": {"@id": SITE_URL + "/#person"}},
        person(site),
        {"@type": "FAQPage", "@id": SITE_URL + "/#faq", "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in site["faq"]]}]}


def download_meta(p):
    # Hinglish: projects.json ke get links se OS aur downloadUrl derive karte hain
    downloads = [(n, u) for n, u in p.get("get", []) if n.startswith("Download")]
    if not downloads:
        return None
    oses = [n.removeprefix("Download for ").strip() for n, _ in downloads]
    meta = {"os": ", ".join(oses), "downloadUrl": downloads[0][1]}
    if "Apache-2.0" in p.get("statusNote", ""):
        meta["license"] = "https://www.apache.org/licenses/LICENSE-2.0"
    return meta


def project_url(p):
    return "%s/projects/%s/" % (SITE_URL, p["slug"])


def jsonld_project(p, site):
    author = {"@type": "Person", "@id": SITE_URL + "/#person", "name": site["name"], "url": SITE_URL + "/"}
    base = {"@context": "https://schema.org", "name": p["title"], "description": p["short"], "url": project_url(p),
            "image": "%s/img/%s.jpg" % (SITE_URL, p["img"]), "author": author, "inLanguage": "en"}
    if p.get("coauthors"):
        base["author"] = [author] + [{"@type": "Person", "name": n} for n in p["coauthors"]]
    dl = download_meta(p)
    if dl:
        node = dict(base, **{"@type": "SoftwareApplication", "applicationCategory": "DeveloperApplication", "operatingSystem": dl["os"],
                             "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                             "downloadUrl": dl["downloadUrl"]})
        if "license" in dl:
            node["license"] = dl["license"]
        repo = [u for n, u in p["links"] if n == "Source code"]
        if repo:
            node["sameAs"] = repo
    elif p["status"] == "public" and p["links"]:
        node = dict(base, **{"@type": "SoftwareSourceCode", "codeRepository": p["links"][0][1]})
    else:
        node = dict(base, **{"@type": "CreativeWork"})
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
        {"@type": "ListItem", "position": 2, "name": "Projects", "item": SITE_URL + "/#projects"},
        {"@type": "ListItem", "position": 3, "name": p["title"], "item": project_url(p)}]}
    return [node, crumbs]


CODE_ANSWER = {"public": "Yes. ", "private": "No. The code is private. ", "dev": "Not yet. "}
STATUS_SENTENCE = {"public": "Public: you can open the code or a live link.", "private": "Private: shown here without the code.", "dev": "In development."}


def project_title(p, site):
    full = "%s | %s" % (p["title"], site["name"])
    if len(full) <= 60:
        return full
    if len(p["title"]) <= 60:
        return p["title"]
    return p["title"][:59].rstrip() + "…"


def project_description(p):
    d = "%s %s" % (p["short"], STATUS_SENTENCE[p["status"]])
    if len(d) > 155:
        d = d[:155].rsplit(" ", 1)[0].rstrip(".,;:") + "."
    return d


def link_buttons(items, primary_first=False):
    return "".join('<a class="btn%s" href="%s" target="_blank" rel="noopener">%s</a>' % (" alt" if (k or not primary_first) else "", esc(u), esc(n))
                   for k, (n, u) in enumerate(items))


SECRET = '<span class="secret%s"><span>Confidential</span></span>'


def secret_html(text):
    # Hinglish: asli value data me hai hi nahi; token ki jagah sirf "Confidential" patti banti hai
    return esc(text).replace("{secret}", SECRET % "").replace("{secret-lines}", SECRET % " lines")


def secret_text(text):
    return text.replace("{secret-lines}", "[confidential]").replace("{secret}", "[confidential]")


def shot_html(rel, cap):
    # Hinglish: gallery ki har image real file hai; link bina JavaScript ke bhi kaam karta hai
    w, h = image_size(rel)
    return ('<figure><a class="shot" href="/img/%s.jpg"><img src="/img/%s.jpg" alt="%s" width="%d" height="%d" loading="lazy"></a>'
            '<figcaption>%s</figcaption></figure>' % (rel, rel, esc(cap), w, h, esc(cap)))


def ul_html(items, cls, tag="ul"):
    return '<%s class="%s">%s</%s>' % (tag, cls, "".join("<li>%s</li>" % i for i in items), tag)


def section(title, inner, cls=""):
    return '<section class="psec %s">\n<h2>%s</h2>\n<div class="pbody">%s</div>\n</section>' % (cls, title, inner)


def lineage_html(p, projects):
    parent = next(x for x in projects if x["no"] == p["lineage"]["no"])
    rows = "".join('<tr><th scope="row">%s</th><td>%s</td><td>%s</td></tr>' % tuple(esc(c) for c in r) for r in p["lineage"]["rows"])
    return section("How is %s derived from %s?" % (esc(p["title"]), esc(parent["title"])),
                   '<p class="branch"><a href="/projects/%s/">%s</a><span aria-hidden="true"></span><b>%s</b></p>'
                   '<div class="tablewrap"><table class="lineage"><thead><tr><th></th><th scope="col">%s</th><th scope="col">%s</th></tr></thead>'
                   '<tbody>%s</tbody></table></div>' % (parent["slug"], esc(parent["title"]), esc(p["title"]),
                                                        esc(parent["title"]), esc(p["title"]), rows), "wide")


def pager_html(p, projects):
    pages = shown(projects)
    i = [x["slug"] for x in pages].index(p["slug"])
    link = lambda x, label, cls: '<a class="%s" href="/projects/%s/"><span>%s</span><b>%02d %s</b></a>' % (
        cls, x["slug"], label, x["no"], esc(x["title"]))
    return '<nav class="pager" aria-label="More projects">%s%s</nav>' % (
        link(pages[i - 1], "Previous project", "prev"), link(pages[(i + 1) % len(pages)], "Next project", "next"))


def project_body(p, projects):
    name = esc(p["title"])
    related = [r for r in projects if r["no"] in p["related"] and not r.get("full")]
    cap = '<figcaption>%s</figcaption>' % esc(p["cap"]) if p.get("cap") else ""
    parts = ['<figure class="proj-hero">%s%s</figure>' % (art_html(p, lead=True), cap)]
    if p.get("facts"):
        parts.append('<dl class="facts">%s</dl>' % "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (esc(k), secret_html(v)) for k, v in p["facts"]))
    credit = "<p><b>%s</b></p>" % esc(p["credit"]) if p.get("credit") else ""
    parts.append(section("What is %s?" % name, '<p class="big">%s</p><p>%s</p>%s' % (esc(p["short"]), secret_html(p["long"]), credit)))
    if p.get("lineage"):
        parts.append(lineage_html(p, projects))
    if p.get("story"):
        parts.append(section("Why was it built?", "<p>%s</p>" % esc(p["story"])))
    if p.get("points"):
        parts.append(section("What does it do?", ul_html(["<b>%s</b><span>%s</span>" % (esc(a), esc(b)) for a, b in p["points"]], "points"), "wide"))
    if p.get("steps"):
        parts.append(section("How does it work?", ul_html([esc(x) for x in p["steps"]], "steps", "ol")))
    if p.get("gallery"):
        parts.append(section("What does %s look like?" % name, '<div class="gallery">%s</div>' % "".join(shot_html(*g) for g in p["gallery"]), "full"))
    if p.get("measured"):
        parts.append(section("How fast is it?", "<p>%s</p>" % esc(p["measured"])))
    if p.get("limits"):
        parts.append(section("What is not done yet?", ul_html([esc(x) for x in p["limits"]], "limits")))
    if p.get("get"):
        parts.append(section("Can I use or download %s?" % name, '<p>%s</p><div class="get">%s</div>' % (esc(p["statusNote"]), link_buttons(p["get"], True))))
    answer = CODE_ANSWER[p["status"]]
    if p["status"] != "private":
        answer += esc(p["statusNote"])
    if p.get("withheld"):
        extra = p["withheld"].replace("The code is private. ", "").replace("The code is private.", "").strip()
        answer += (" " if answer else "") + esc(extra if p["status"] == "private" else p["withheld"])
    links = '<div class="links">%s</div>' % link_buttons(p["links"]) if p["links"] else "<p>Nothing public to link.</p>"
    parts.append(section("Is the code public?", "<p>%s</p>%s" % (answer.strip(), links)))
    parts.append(section("What is %s built with?" % name, '<div class="chips">%s</div>' % "".join("<span>%s</span>" % esc(t) for t in p["tags"])))
    if related:
        parts.append(section("Related projects", '<div class="links">%s</div>' % "".join(
            '<a href="/projects/%s/">%02d %s</a>' % (r["slug"], r["no"], esc(r["title"])) for r in related)))
    parts.append(pager_html(p, projects))
    return ('<div class="wrap proj">\n  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/#projects">Projects</a> / <span>%s</span></nav>\n'
            '  <span class="fno">%02d</span>\n  <h1>%s</h1>\n  <div class="stline"><span class="st %s">%s</span><p>%s</p></div>\n%s\n</div>'
            % (name, p["no"], name, p["status"], STATUS[p["status"]], esc(p["statusNote"]), "\n".join(parts)))


def render_project(p, site, projects):
    with open(path("src", "project.template.html"), encoding="utf8", newline="") as f:
        t = f.read().replace("\r\n", "\n")
    title = project_title(p, site)
    parts = {"<!--CSP-->": '<meta http-equiv="Content-Security-Policy" content="%s">' % CSP,
             "<!--TITLE-->": esc(title), "<!--DESCRIPTION-->": esc(project_description(p)),
             "<!--CANONICAL-->": project_url(p), "<!--JSONLD-->": ld_script(*jsonld_project(p, site)),
             "<!--SOCIAL-->": social_meta(title, project_description(p), project_url(p), "%s/img/%s.jpg" % (SITE_URL, p["img"]),
                                          *image_size(p["img"]), "Screenshot of " + p["title"]),
             "<!--BODY-->": project_body(p, projects),
             "<!--DATA-->": json_for_script({"title_messages": [p["title"]] + [m for m in site["title_messages"] if m != p["title"]]})}
    for marker, value in parts.items():
        if t.count(marker) != 1:
            raise ValueError(f"Expected 1 occurrence of {marker!r} in project.template.html, found {t.count(marker)}")
        t = t.replace(marker, value)
    return t


def social_meta(title, desc, url, image, width, height, alt):
    """Open Graph, Twitter, theme colour and icon links shared by every page."""
    tags = [
        ('property', 'og:type', 'website'), ('property', 'og:site_name', 'Chandransh Gupta'), ('property', 'og:locale', 'en_IN'),
        ('property', 'og:title', title), ('property', 'og:description', desc), ('property', 'og:url', url),
        ('property', 'og:image', image), ('property', 'og:image:width', str(width)), ('property', 'og:image:height', str(height)),
        ('property', 'og:image:alt', alt),
        ('name', 'twitter:card', 'summary_large_image'), ('name', 'twitter:title', title), ('name', 'twitter:description', desc),
        ('name', 'twitter:image', image), ('name', 'theme-color', '#1d44b5')]
    lines = ['<meta %s="%s" content="%s">' % (k, n, esc(v)) for k, n, v in tags]
    lines += ['<link rel="icon" href="/favicon.svg" type="image/svg+xml">', '<link rel="icon" href="/favicon.ico" sizes="48x48">',
              '<link rel="apple-touch-icon" href="/apple-touch-icon.png">', '<link rel="manifest" href="/site.webmanifest">']
    return "\n".join(lines)


HOME_TITLE = "Chandransh Gupta — AI and cybersecurity engineer"


def render_home(site, projects, timeline):
    with open(path("src", "index.template.html"), encoding="utf8", newline="") as f:
        t = f.read().replace("\r\n", "\n")
    parts = {"<!--CSP-->": '<meta http-equiv="Content-Security-Policy" content="%s">' % CSP,
             "<!--CARDS-->": cards_html(projects), "<!--TIMELINE-->": timeline_html(timeline),
             "<!--ANSWER-->": answer_html(site), "<!--PAGELINKS-->": pagelinks_html(projects), "<!--FAQ-->": faq_html(site),
             "<!--DATA-->": data_json(site, projects, timeline), "<!--JSONLD-->": ld_script(jsonld_home(site)),
             "<!--SOCIAL-->": social_meta(HOME_TITLE, site["description"], SITE_URL + "/", SITE_URL + "/og-cover.jpg", 1200, 630,
                                          "Chandransh Gupta, AI and cybersecurity engineer, beside a portrait drawn in characters")}
    for marker, value in parts.items():
        if t.count(marker) != 1:
            raise ValueError(f"Expected 1 occurrence of {marker!r} in index.template.html, found {t.count(marker)}")
        t = t.replace(marker, value)
    return t


ALLOWED_BOTS = ["OAI-SearchBot", "ChatGPT-User", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "DuckAssistBot", "Google-Extended"]
BLOCKED_BOTS = ["GPTBot", "ClaudeBot", "CCBot", "Bytespider", "Applebot-Extended", "Meta-ExternalAgent", "cohere-ai"]


def render_robots():
    allowed = "\n".join("User-agent: " + b for b in ALLOWED_BOTS)
    blocked = "\n".join("User-agent: " + b for b in BLOCKED_BOTS)
    return (
        "# robots.txt for chandranshgupta.github.io\n"
        "# Policy: search engines and answer engines ARE welcome, so the work can be found and cited.\n"
        "#         AI model-TRAINING crawlers are NOT allowed.\n\n"
        "# 1. Search, answer-engine and user-triggered AI fetchers: allowed\n"
        "# (Google-Extended stays allowed on purpose: blocking it also removes Gemini grounding and citations.)\n"
        + allowed + "\nAllow: /\n\n"
        "# 2. AI model-training crawlers: not allowed\n" + blocked + "\nDisallow: /\n\n"
        "# 3. Everyone else, including Googlebot, Bingbot and DuckDuckBot\n"
        "User-agent: *\nAllow: /\n\n"
        "Sitemap: %s/sitemap.xml\n" % SITE_URL)


def render_sitemap(urls, lastmod):
    rows = "".join("  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n  </url>\n" % (html.escape(u), lastmod) for u in urls)
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % rows


def shown(projects):
    return [p for p in projects if not p.get("full")]


def render_llms(site, projects):
    check = [p for p in shown(projects) if p["status"] == "public"]
    rest = [p for p in shown(projects) if p["status"] != "public"]
    line = lambda p: "- [%s](%s): %s" % (p["title"], project_url(p), p["short"])
    return "\n".join([
        "# " + site["name"], "", "> " + site["bio_answer"], "",
        "## Projects you can check yourself", *[line(p) for p in check], "",
        "## Projects shown without their code", *[line(p) for p in rest], "",
        "## Other pages",
        "- [Home](%s/): about, projects, timeline, toolkit, FAQ" % SITE_URL,
        "- [Questions people ask](%s/#faq)" % SITE_URL,
        "- [Full text of this site](%s/llms-full.txt)" % SITE_URL,
        "- [Markdown copy of the home page](%s/index.md)" % SITE_URL, "",
        "## Key facts",
        "- **Role:** " + site["jobTitle"] + ".",
        "- **Studies:** %s (current) and %s (Major in AI completed Feb 2026)." % (site["alumniOf"][0], site["alumniOf"][1]),
        "- **Location:** " + site["location"] + ".",
        "- **Availability:** Open to work, hybrid or remote.",
        "- **Knows about:** " + ", ".join(site["knowsAbout"]) + ".", "",
        "## Contact",
        "- LinkedIn: " + site["links"]["linkedin"],
        "- GitHub: " + site["links"]["github"], ""])


def project_block(p, heading="###"):
    lines = ["%s %s" % (heading, p["title"]), "", "Status: %s. %s" % (STATUS[p["status"]], p["statusNote"]), "", secret_text(p["long"]), ""]
    if p.get("withheld"):
        lines += ["Withheld: " + p["withheld"], ""]
    if p["tags"]:
        lines += ["Built with: " + ", ".join(p["tags"]) + ".", ""]
    for n, u in p.get("get", []) + p["links"]:
        lines.append("- %s: %s" % (n, u))
    lines.append("- Page: " + project_url(p))
    return "\n".join(lines) + "\n"


def render_llms_full(site, projects, timeline):
    out = ["# %s: full text" % site["name"], "", site["bio_answer"], "", "## Projects", ""]
    out += [project_block(p) for p in shown(projects)]
    out += ["## Timeline", ""] + ["- %s: %s. %s" % (e["d"], e["t"], e["p"] + (" Details withheld under NDA." if e.get("redact") else "")) for e in timeline]
    out += ["", "## Questions people ask", ""]
    for f in site["faq"]:
        out += ["**%s**" % f["q"], f["a"], ""]
    return "\n".join(out) + "\n"


def render_markdown(site, projects, timeline):
    out = ["# " + site["name"], "", site["tagline"], "", site["bio_answer"], "", "## Projects", ""]
    out += ["- [%s](%s) (%s): %s" % (p["title"], project_url(p), STATUS[p["status"]], p["short"]) for p in shown(projects)]
    out += ["", "## Timeline", ""] + ["- %s: %s" % (e["d"], e["t"]) for e in timeline]
    out += ["", "## Questions people ask", ""]
    for f in site["faq"]:
        out += ["### " + f["q"], f["a"], ""]
    out += ["## Contact", "", "- LinkedIn: " + site["links"]["linkedin"], "- GitHub: " + site["links"]["github"], ""]
    return "\n".join(out)


STATIC_ROUTES = [
    {"href": "/", "label": "/ (Home)", "keys": ["home", "index", "about", "portfolio"]},
    {"href": "/#projects", "label": "/#projects (All projects)", "keys": ["project", "projects", "work"]},
    {"href": "/#timeline", "label": "/#timeline (Timeline)", "keys": ["timeline", "experience", "resume", "cv"]},
    {"href": "/#toolkit", "label": "/#toolkit (Toolkit)", "keys": ["toolkit", "skills", "stack", "tools"]},
    {"href": "/#contact", "label": "/#contact (Contact)", "keys": ["contact", "email", "linkedin", "github"]},
    {"href": "/llms.txt", "label": "/llms.txt", "keys": ["llms.txt", "llm.txt", "llms", "llm"]},
    {"href": "/llms-full.txt", "label": "/llms-full.txt", "keys": ["llms-full.txt", "llms-full"]},
    {"href": "/index.md", "label": "/index.md", "keys": ["index.md", "markdown"]},
    {"href": "/sitemap.xml", "label": "/sitemap.xml", "keys": ["sitemap.xml", "sitemap"]},
    {"href": "/robots.txt", "label": "/robots.txt", "keys": ["robots.txt", "robots"]},
]


def routes_for_404(projects):
    # Hinglish: static routes + shown projects se live 404 routes list banate hain taaki drift na ho
    proj_routes = [
        {
            "href": "/projects/%s/" % p["slug"],
            "label": "/projects/%s/" % p["slug"],
            "keys": [p["slug"], p["title"].lower(), *[t.lower() for t in p.get("tags", [])]],
        }
        for p in shown(projects)
    ]
    return STATIC_ROUTES + proj_routes


def render_404(projects):
    # Hinglish: blueprint-themed 404 page; strict CSP ke liye inline script/style bilkul nahi
    routes_json = json_for_script(routes_for_404(projects))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | Chandransh Gupta</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/newsreader-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css">
<script src="/assets/js/theme.js" defer></script>
<script src="/assets/js/404.js" defer></script>
<script src="/assets/js/favicon-animate.js" defer></script>
</head>
<body>
<header class="bar"><div class="wrap"><nav aria-label="Primary">
  <a href="/"><svg class="ico ico-s" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M2 7.4 8 2.4l6 5V14H2z"/></svg><span class="lbl">Home</span></a>
  <a href="/#projects"><svg class="ico ico-s" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M1.8 4.2h4.1l1.4 1.5h6.9v7.6H1.8z"/></svg><span class="lbl">Projects</span></a>
  <a href="/#timeline"><svg class="ico ico-s" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><circle cx="8" cy="8" r="6.2"/><path d="M8 4.6V8l2.4 1.6"/></svg><span class="lbl">Timeline</span></a>
  <a href="/#contact"><svg class="ico ico-s" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><rect x="1.8" y="3.4" width="12.4" height="9.2" rx="1"/><path d="M2.2 4.2 8 8.6l5.8-4.4"/></svg><span class="lbl">Contact</span></a>
  <button id="theme" class="navbtn" type="button" aria-pressed="false"><svg class="ico ico-s" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M13.5 10.2A6 6 0 0 1 5.8 2.5a6 6 0 1 0 7.7 7.7z"/></svg><span class="lbl">Night</span></button>
</nav></div></header>

<main>
<div class="hero err-hero" id="err-hero">
  <div class="wrap">
    <div class="err-head">
      <h1>404</h1>
      <canvas id="err-radar" class="err-radar" width="320" height="320" aria-hidden="true"></canvas>
    </div>
    <div class="ruler" aria-hidden="true">
      <span class="scale">0x194 · sector unmapped</span>
      <span class="mark"><span id="err-coord">X 000 · Y 000</span></span>
    </div>
    <div class="hero-grid">
      <div>
        <p class="lede"><span class="lift">Not on the</span> <span class="lift">blueprint.</span></p>
        <p class="intro">That route does not exist or was moved. Pick the suggested coordinate or head back to the index.</p>
        <div class="cta">
          <a class="btn" href="/">Back to home</a>
          <a class="btn alt" href="/#projects">Browse projects</a>
        </div>
      </div>
      <aside class="titleblock" aria-label="Route trace">
        <div class="head">Route trace</div>
        <dl>
          <div class="row"><dt>Status</dt><dd><span class="err-status"><i></i>404 · NOT_FOUND</span></dd></div>
          <div class="row"><dt>Request</dt><dd><code id="err-path" class="err-code">/</code></dd></div>
          <div class="row"><dt>Closest</dt><dd><a id="err-suggest" href="/">/ (Home)</a></dd></div>
          <div class="row"><dt>Scanner</dt><dd id="err-xy">Move cursor to scan grid</dd></div>
        </dl>
      </aside>
    </div>
  </div>
</div>
</main>
<script type="application/json" id="routes">{routes_json}</script>
</body>
</html>
"""


def precache_entries(projects):
    # Hinglish: site ke real served files se deterministic precache list banate hain (sw.js ko chhodkar)
    entries = {
        "/": "index.html",
        "/404.html": "404.html",
        asset_url("/assets/css/site.css"): "assets/css/site.css",
    }
    for p in shown(projects):
        entries["/projects/%s/" % p["slug"]] = "projects/%s/index.html" % p["slug"]
        img_rel = "img/%s.jpg" % p["img"]
        if os.path.isfile(path(*img_rel.split("/"))):
            entries["/" + img_rel] = img_rel
    for js_file in sorted(glob.glob(path("assets", "js", "*.js"))):
        name = os.path.basename(js_file)
        if name != "sw.js":
            entries[asset_url("/assets/js/" + name)] = "assets/js/" + name
    for font_file in sorted(glob.glob(path("fonts", "*.woff2"))):
        name = os.path.basename(font_file)
        entries["/fonts/" + name] = "fonts/" + name
    for root_asset in ("og-cover.jpg", "favicon.ico", "favicon.svg", "apple-touch-icon.png",
                       "icon-192.png", "icon-512.png", "favicon-32.png", "site.webmanifest"):
        if os.path.isfile(path(root_asset)):
            entries["/" + root_asset] = root_asset
    return sorted(entries.items())


def render_sw(projects):
    # Hinglish: deterministic CACHE_NAME ke saath offline-capable service worker generate karte hain
    entries = precache_entries(projects)
    h = hashlib.sha256()
    for url, rel in entries:
        h.update(url.encode("utf8"))
        h.update(b"\0")
        with open(path(*rel.split("/")), "rb") as f:
            h.update(f.read())
        h.update(b"\0")
    cache_name = "portfolio-" + h.hexdigest()[:12]
    precache_json = json.dumps([url for url, _ in entries], indent=2)
    return (
        '/* Hinglish: build.py se generated deterministic service worker; sw.js khud precache me nahi hai */\n'
        f'const CACHE_NAME = "{cache_name}";\n'
        f'const PRECACHE = {precache_json};\n\n'
        'self.addEventListener("install", (event) => {\n'
        '  event.waitUntil(\n'
        '    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE.map((u) => new Request(u, { cache: "reload" }))))\n'
        '  );\n'
        '});\n\n'
        'self.addEventListener("activate", (event) => {\n'
        '  // Hinglish: clients.claim() se pehli visit par bhi page worker ke control me aa jaata hai (offline ke liye zaroori)\n'
        '  event.waitUntil(\n'
        '    caches.keys().then((keys) =>\n'
        '      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))\n'
        '    ).then(() => self.clients.claim())\n'
        '  );\n'
        '});\n\n'
        'self.addEventListener("fetch", (event) => {\n'
        '  const req = event.request;\n'
        '  if (req.method !== "GET") return;\n'
        '  const url = new URL(req.url);\n'
        '  if (url.origin !== self.location.origin) return;\n\n'
        '  // Hinglish: HTML navigation requests network-first aur cache fallback; sirf res.ok cache karein\n'
        '  if (req.mode === "navigate") {\n'
        '    event.respondWith(\n'
        '      fetch(req)\n'
        '        .then((res) => {\n'
        '          if (res.ok) {\n'
        '            const copy = res.clone();\n'
        '            caches.open(CACHE_NAME).then((c) => c.put(req, copy));\n'
        '          }\n'
        '          return res;\n'
        '        })\n'
        '        .catch(() => caches.match(req).then((hit) => hit || caches.match("/")))\n'
        '    );\n'
        '    return;\n'
        '  }\n\n'
        '  // Hinglish: fonts, CSS, JS, images aur icons ke liye cache-first strategy\n'
        '  event.respondWith(\n'
        '    caches.match(req).then((hit) => {\n'
        '      if (hit) return hit;\n'
        '      return fetch(req).then((res) => {\n'
        '        if (res.ok) {\n'
        '          const copy = res.clone();\n'
        '          caches.open(CACHE_NAME).then((c) => c.put(req, copy));\n'
        '        }\n'
        '        return res;\n'
        '      });\n'
        '    })\n'
        '  );\n'
        '});\n'
    )


def render_manifest(site):
    m = {"name": site["name"], "short_name": "C. Gupta", "description": site["description"], "start_url": "/", "display": "browser",
         "background_color": "#fbfcfe", "theme_color": "#1d44b5",
         "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]}
    return json.dumps(m, indent=2) + "\n"


def main():
    site, projects, timeline = load("site.json"), visible(load("projects.json")), load("timeline.json")
    count = len(shown(projects))
    words = "Zero One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen Fifteen".split()
    home = render_home(site, projects, timeline)
    write("index.html", home.replace("__COUNT_WORD__", words[count]).replace("__COUNT__", str(count)))
    shutil.rmtree(path("projects"), ignore_errors=True)          # no stale pages for removed projects
    for p in projects:
        if not p.get("full"):
            write("projects/%s/index.html" % p["slug"], render_project(p, site, projects))
    urls = [SITE_URL + "/"] + [project_url(p) for p in shown(projects)]
    write("sitemap.xml", render_sitemap(urls, site["updated"]))
    write("robots.txt", render_robots())
    write("llms.txt", render_llms(site, projects))
    write("llms-full.txt", render_llms_full(site, projects, timeline))
    write("index.md", render_markdown(site, projects, timeline))
    write("404.html", render_404(projects))
    write("site.webmanifest", render_manifest(site))
    write("sw.js", render_sw(projects))


if __name__ == "__main__":
    main()
