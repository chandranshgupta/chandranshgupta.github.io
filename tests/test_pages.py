"""Task 3: one crawlable page per project, with structured data that only says true things."""
import json, os, re, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "https://chandranshgupta.github.io"

def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf8") as f:
        return f.read()

def jsonld_blocks(html):
    return [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]

def walk(node):
    if isinstance(node, dict):
        yield node
        for v in node.values():
            yield from walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk(v)

class ProjectPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import build
        build.main()
        cls.projects = json.loads(read("data/projects.json"))
        cls.site = json.loads(read("data/site.json"))
        cls.shown = [p for p in cls.projects if not (p.get("full") or p.get("hidden"))]
        cls.pages = {p["slug"]: read("projects/%s/index.html" % p["slug"]) for p in cls.shown}

    def test_a_page_exists_for_each_shown_project_and_none_for_withheld(self):
        self.assertEqual(len(self.pages), 9)
        for p in self.projects:
            if p.get("full") or p.get("hidden"):
                self.assertFalse(os.path.exists(os.path.join(ROOT, "projects", p["slug"])), p["slug"])

    def test_titles_and_descriptions_are_unique_and_within_limits(self):
        titles, descs = set(), set()
        for slug, h in self.pages.items():
            t = re.search(r"<title>(.*?)</title>", h).group(1)
            d = re.search(r'<meta name="description" content="(.*?)">', h).group(1)
            self.assertLessEqual(len(t.replace("&amp;", "&")), 60, slug)
            self.assertLessEqual(len(d.replace("&amp;", "&")), 155, slug)
            titles.add(t); descs.add(d)
        self.assertEqual(len(titles), 9); self.assertEqual(len(descs), 9)

    def test_one_canonical_and_one_h1_per_page(self):
        for slug, h in self.pages.items():
            self.assertEqual(h.count('<link rel="canonical" href="%s/projects/%s/">' % (URL, slug)), 1, slug)
            self.assertEqual(len(re.findall(r"<h1[\s>]", h)), 1, slug)

    def test_every_json_ld_block_parses_and_ampersands_survive(self):
        for slug, h in self.pages.items():
            self.assertGreaterEqual(len(jsonld_blocks(h)), 1, slug)
        bulk = jsonld_blocks(self.pages["bulk-website-ip-checker"])
        self.assertIn("Bulk Website & IP Checker", [n.get("name") for b in bulk for n in walk(b)])

    def test_only_the_two_downloadable_projects_carry_a_download_url(self):
        for p in self.shown:
            ld = json.dumps(jsonld_blocks(self.pages[p["slug"]]))
            if p["slug"] in ("sarvadrishti-emu", "sensorlab"):
                self.assertIn('"downloadUrl"', ld, p["slug"])
                self.assertIn('"SoftwareApplication"', ld)
            else:
                self.assertNotIn("downloadUrl", ld, p["slug"])

    def test_non_public_projects_make_no_code_or_open_source_claims(self):
        for p in self.shown:
            if p["status"] == "public":
                continue
            h = self.pages[p["slug"]]
            ld = json.dumps(jsonld_blocks(h))
            self.assertNotIn("codeRepository", ld, p["slug"])
            self.assertNotIn("SoftwareSourceCode", ld, p["slug"])
            visible = re.sub(r"<script.*?</script>", "", h, flags=re.S)
            self.assertIsNone(re.search(r"(?<!not )open[- ]source", visible, re.I), p["slug"])
            self.assertNotIn("github.com/chandranshgupta/" + p["slug"], visible)

    def test_every_src_and_href_is_absolute_or_root_relative(self):
        for slug, h in self.pages.items():
            for val in re.findall(r'(?:src|href)="([^"]*)"', h):
                self.assertRegex(val, r"^(https?://|/|#|mailto:)", "%s: %s" % (slug, val))

    def test_each_page_has_a_breadcrumb_and_an_image_with_dimensions(self):
        for slug, h in self.pages.items():
            kinds = [n.get("@type") for b in jsonld_blocks(h) for n in walk(b)]
            self.assertIn("BreadcrumbList", kinds, slug)
            for tag in re.findall(r"<img\b[^>]*>", h):
                self.assertRegex(tag, r'width="\d+"'); self.assertRegex(tag, r'height="\d+"')

    def test_home_page_declares_the_person_the_site_and_the_visible_faq(self):
        blocks = jsonld_blocks(read("index.html"))
        nodes = [n for b in blocks for n in walk(b)]
        kinds = {n.get("@type") for n in nodes}
        for k in ("Person", "WebSite", "ProfilePage", "FAQPage"):
            self.assertIn(k, kinds)
        person = next(n for n in nodes if n.get("@type") == "Person")
        self.assertEqual(sorted(person["sameAs"]), sorted(self.site["links"].values()))
        self.assertEqual(person["name"], "Chandransh Gupta")
        self.assertNotIn("email", person)
        faq = next(n for n in nodes if n.get("@type") == "FAQPage")
        self.assertEqual([q["name"] for q in faq["mainEntity"]], [f["q"] for f in self.site["faq"]])

    def test_home_page_links_to_every_project_page_so_none_is_an_orphan(self):
        home = read("index.html")
        for p in self.shown:
            self.assertIn('href="/projects/%s/"' % p["slug"], home, p["slug"])
        # Hinglish: app.js me e.slug ko esc(e.slug) se wrap kiya gaya hai, isliye dono accept karte hain
        self.assertRegex(read("assets/js/app.js"), r"/projects/\$\{(?:esc\()?e\.slug(?:\))?\}/")

    def test_sensorlab_download_url_is_a_real_download_not_the_website(self):
        ld = json.dumps(jsonld_blocks(self.pages["sensorlab"]))
        self.assertRegex(ld, r'"downloadUrl": "https://github\.com/[^"]+/releases/download/[^"]+"')

    def test_the_main_screenshot_on_a_project_page_is_not_lazy_loaded(self):
        for slug, h in self.pages.items():
            first = re.search(r"<img\b[^>]*>", h).group(0)
            self.assertNotIn('loading="lazy"', first, slug)
            self.assertIn('fetchpriority="high"', first, slug)

if __name__ == "__main__":
    unittest.main()
