"""Task 4: robots, sitemap, llms.txt, markdown copy, 404 and manifest."""
import glob, hashlib, json, os, re, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "https://chandranshgupta.github.io"
ALLOWED = ["OAI-SearchBot", "ChatGPT-User", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "DuckAssistBot", "Google-Extended"]
BLOCKED = ["GPTBot", "ClaudeBot", "CCBot", "Bytespider", "Applebot-Extended", "Meta-ExternalAgent", "cohere-ai"]

def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf8") as f:
        return f.read()

def generated_files():
    files = ["index.html", "sitemap.xml", "robots.txt", "llms.txt", "llms-full.txt", "index.md", "404.html", "site.webmanifest"]
    files += sorted(os.path.relpath(p, ROOT).replace("\\", "/") for p in glob.glob(os.path.join(ROOT, "projects", "*", "index.html")))
    return files

def group_for(robots, bot):
    """The rule lines of the robots.txt group that names this bot."""
    for block in re.split(r"\n\s*\n", robots):
        agents = re.findall(r"(?im)^user-agent:\s*(\S+)", block)
        if bot in agents:
            return block
    return ""

class Discovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import build
        build.main()
        cls.projects = json.loads(read("data/projects.json"))
        cls.shown = [p for p in cls.projects if not (p.get("full") or p.get("hidden"))]

    def test_sitemap_lists_home_and_nine_projects_and_each_url_has_a_file(self):
        locs = re.findall(r"<loc>(.*?)</loc>", read("sitemap.xml"))
        self.assertEqual(len(locs), 10)
        for loc in locs:
            rel = loc[len(URL):]
            target = "index.html" if rel == "/" else rel.strip("/") + "/index.html"
            self.assertTrue(os.path.exists(os.path.join(ROOT, target)), loc)

    def test_robots_allows_search_bots_and_blocks_training_bots(self):
        r = read("robots.txt")
        for bot in ALLOWED:
            self.assertRegex(group_for(r, bot), r"(?im)^allow:\s*/\s*$", bot)
        for bot in BLOCKED:
            self.assertRegex(group_for(r, bot), r"(?im)^disallow:\s*/\s*$", bot)
        self.assertIn("Sitemap: %s/sitemap.xml" % URL, r)

    def test_llms_txt_lists_every_shown_project_and_only_public_github_urls(self):
        t = read("llms.txt")
        for p in self.shown:
            self.assertIn("%s/projects/%s/" % (URL, p["slug"]), t)
        public_urls = set()
        for p in self.projects:
            if p["status"] == "public":
                public_urls.update(u for _, u in p["links"]); public_urls.update(u for _, u in p.get("get", []))
        for u in re.findall(r"https://github\.com/\S+", t):
            u = u.rstrip(").,")
            self.assertTrue(u == "https://github.com/chandranshgupta" or u in public_urls, u)

    def test_the_markdown_copy_and_llms_full_carry_the_projects(self):
        for f in ("index.md", "llms-full.txt"):
            t = read(f)
            for p in self.shown:
                self.assertIn(p["title"], t, f)

    def test_no_generated_file_contains_an_email_or_a_private_word(self):
        # The private words live in tests/private_words.txt, which git ignores, so the list itself is never published.
        words = []
        local = os.path.join(ROOT, "tests", "private_words.txt")
        if os.path.exists(local):
            words = [w.strip() for w in read("tests/private_words.txt").splitlines() if w.strip()]
        for f in generated_files():
            t = read(f)
            self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", t), f)
            for bad in words:
                self.assertNotIn(bad.lower(), t.lower(), f)

    def test_404_page_is_noindex_and_links_home(self):
        h = read("404.html")
        self.assertIn('<meta name="robots" content="noindex">', h)
        self.assertIn('href="/"', h)

    def test_404_routes_match_shown_project_slugs(self):
        # Hinglish: 404.html ke generated #routes JSON me har /projects/<slug>/ data/projects.json ke shown projects se match hona chahiye
        m = re.search(r'<script type="application/json" id="routes">(.*?)</script>', read("404.html"), re.S)
        self.assertIsNotNone(m, "404.html me #routes JSON block nahi mila")
        routes = json.loads(m.group(1))
        route_slugs = [
            r["href"].strip("/").split("/")[1]
            for r in routes
            if r["href"].startswith("/projects/")
        ]
        shown_slugs = {p["slug"] for p in self.shown}
        self.assertTrue(route_slugs, "404.html #routes me koi project route nahi mila")
        self.assertEqual(len(route_slugs), len(set(route_slugs)), "404.html #routes me duplicate project slug hai")
        for slug in route_slugs:
            self.assertIn(slug, shown_slugs, slug)
        self.assertEqual(set(route_slugs), shown_slugs)
        self.assertNotIn("/projects/", read("assets/js/404.js"))

    def test_manifest_is_valid_and_names_the_icons(self):
        m = json.loads(read("site.webmanifest"))
        self.assertEqual(m["start_url"], "/")
        self.assertEqual(sorted(i["sizes"] for i in m["icons"]), ["192x192", "512x512"])
        self.assertTrue(m["theme_color"].startswith("#"))

    def test_hidden_projects_appear_in_no_generated_file(self):
        for p in self.projects:
            if p.get("hidden"):
                for f in generated_files() + ["sw.js"]:
                    t = read(f)
                    self.assertNotIn(p["title"], t, f)
                    self.assertNotIn("/projects/%s/" % p["slug"], t, f)

    def test_building_twice_gives_byte_identical_files(self):
        import build
        before = {f: hashlib.sha256(read(f).encode("utf8")).hexdigest() for f in generated_files()}
        build.main()
        after = {f: hashlib.sha256(read(f).encode("utf8")).hexdigest() for f in generated_files()}
        self.assertEqual(before, after)

if __name__ == "__main__":
    unittest.main()
