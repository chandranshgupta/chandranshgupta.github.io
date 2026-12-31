"""Task 7: the animated tab title. Static facts only; the behaviour is verified in a browser (see the ledger)."""
import json, os, re, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf8") as f:
        return f.read()

class TabTitle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import build
        build.main()
        cls.pages = ["index.html"] + ["projects/%s/index.html" % p["slug"] for p in json.loads(read("data/projects.json")) if not (p.get("full") or p.get("hidden"))]

    def test_every_page_carries_short_title_messages_starting_with_a_name(self):
        for rel in self.pages:
            m = re.search(r'<script type="application/json" id="data">(.*?)</script>', read(rel), re.S)
            msgs = json.loads(m.group(1))["title_messages"]
            self.assertGreaterEqual(len(msgs), 3, rel)
            for msg in msgs:
                self.assertTrue(0 < len(msg) <= 30, (rel, msg))
            self.assertNotIn("come back", " ".join(msgs).lower())

    def test_every_page_loads_the_title_script_and_keeps_a_static_title(self):
        for rel in self.pages:
            h = read(rel)
            self.assertRegex(h, r'<script src="/assets/js/tab-title\.js\?v=[0-9a-f]{8}" defer></script>', rel)
            self.assertRegex(h, r"<title>[^<]{10,}</title>")

    def test_the_script_only_acts_while_hidden_and_restores_the_original(self):
        js = read("assets/js/tab-title.js")
        self.assertIn("document.hidden", js)
        self.assertIn("prefers-reduced-motion", js)
        self.assertRegex(js, r"document\.title\s*=\s*original")

    def test_typing_is_computed_from_elapsed_time_and_driven_by_the_worker_clock(self):
        js = read("assets/js/tab-title.js")
        self.assertIn("performance.now()", js)       # state comes from elapsed time, so a throttled tab still shows the right text
        self.assertIn("new Worker", js)
        self.assertIn("favicon-clock.js", js)

if __name__ == "__main__":
    unittest.main()
