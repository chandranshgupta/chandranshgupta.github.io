"""Task 2: the home page is real HTML that a crawler without JavaScript can read."""
import json, os, re, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf8") as f:
        return f.read()

def text_without_code(html):
    html = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))

class HomePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import build                     # RED reason: build.py does not exist yet
        build.main()
        cls.html = read("index.html")
        cls.text = text_without_code(cls.html)
        cls.projects = json.loads(read("data/projects.json"))
        cls.timeline = json.loads(read("data/timeline.json"))
        cls.site = json.loads(read("data/site.json"))

    def test_every_shown_project_title_is_in_the_readable_text(self):
        for p in self.projects:
            if not (p.get("full") or p.get("hidden")):
                self.assertIn(p["title"], self.text.replace("&amp;", "&"), p["title"])

    def test_every_timeline_title_is_in_the_readable_text(self):
        t = self.text.replace("&amp;", "&")
        for e in self.timeline:
            self.assertIn(e["t"], t)

    def test_the_visible_answer_and_all_faq_questions_are_present(self):
        t = self.text.replace("&amp;", "&").replace("&#x27;", "’")
        self.assertIn(self.site["bio_answer"], t)
        for item in self.site["faq"]:
            self.assertIn(item["q"], t)

    def test_exactly_one_h1(self):
        self.assertEqual(len(re.findall(r"<h1[\s>]", self.html)), 1)

    def test_page_is_light(self):
        self.assertLess(len(self.html.encode("utf8")), 80 * 1024)
        self.assertNotIn("data:font", self.html)

    def test_every_image_has_width_and_height(self):
        for tag in re.findall(r"<img\b[^>]*>", self.html):
            self.assertRegex(tag, r'width="\d+"'); self.assertRegex(tag, r'height="\d+"')

    def test_canonical_link_points_at_the_home_page(self):
        self.assertIn('<link rel="canonical" href="https://chandranshgupta.github.io/">', self.html)

    def test_fonts_and_assets_are_real_files(self):
        for rel in ("fonts/archivo-latin.woff2", "fonts/newsreader-latin.woff2", "assets/css/site.css", "assets/js/app.js"):
            self.assertTrue(os.path.exists(os.path.join(ROOT, rel)), rel)
        self.assertIn('<link rel="preload" href="/fonts/archivo-latin.woff2"', self.html)

    def test_project_data_travels_with_the_page_for_the_script(self):
        m = re.search(r'<script type="application/json" id="data">(.*?)</script>', self.html, re.S)
        data = json.loads(m.group(1))
        self.assertEqual(len(data["projects"]), 11)
        self.assertEqual(len(data["timeline"]), len(self.timeline))
        self.assertNotIn("</", m.group(1))

if __name__ == "__main__":
    unittest.main()
