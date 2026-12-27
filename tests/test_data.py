"""Task 1: the data files that every generated page is built from."""
import json, os, re, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf8") as f:
        return json.load(f)

class DataFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projects = load("projects.json")
        cls.timeline = load("timeline.json")
        cls.site = load("site.json")

    def test_there_are_thirteen_projects_numbered_one_to_thirteen(self):
        self.assertEqual([p["no"] for p in self.projects], list(range(1, 14)))

    def test_slugs_are_unique_and_url_safe(self):
        slugs = [p["slug"] for p in self.projects]
        self.assertEqual(len(slugs), len(set(slugs)))
        for s in slugs:
            self.assertRegex(s, r"^[a-z0-9]+(-[a-z0-9]+)*$")

    def test_shown_projects_have_an_existing_screenshot_and_withheld_have_no_title(self):
        for p in self.projects:
            if p.get("full"):
                self.assertEqual(p["title"], "")
            else:
                self.assertTrue(p["title"])
                self.assertTrue(os.path.exists(os.path.join(ROOT, "img", p["img"] + ".jpg")), p["title"])

    def test_every_status_is_public_private_or_dev(self):
        for p in self.projects:
            self.assertIn(p["status"], {"public", "private", "dev"}, p["no"])

    def test_related_numbers_point_at_real_projects(self):
        nos = {p["no"] for p in self.projects}
        for p in self.projects:
            for r in p["related"]:
                self.assertIn(r, nos)

    def test_bio_answer_is_between_40_and_60_words(self):
        n = len(self.site["bio_answer"].split())
        self.assertTrue(40 <= n <= 60, n)

    def test_faq_has_eight_complete_questions(self):
        faq = self.site["faq"]
        self.assertEqual(len(faq), 8)
        for item in faq:
            self.assertTrue(item["q"].endswith("?"))
            self.assertTrue(len(item["a"].split()) >= 8)

    def test_site_facts_follow_the_approved_defaults(self):
        s = self.site
        self.assertEqual(s["url"], "https://chandranshgupta.github.io")
        self.assertEqual(s["location"], "India")
        self.assertNotIn("email", s["links"])
        self.assertIn("linkedin", s["links"]); self.assertIn("github", s["links"])
        self.assertGreaterEqual(len(s["title_messages"]), 3)
        for m in s["title_messages"]:
            self.assertLessEqual(len(m), 30)

    def test_portrait_rows_are_kept_for_the_share_image(self):
        a = self.site["art"]
        self.assertEqual(len(a["rows"][0]), a["cols"])

    def test_timeline_entries_have_a_known_kind(self):
        self.assertGreaterEqual(len(self.timeline), 18)
        for t in self.timeline:
            self.assertIn(t["k"], {"work", "award", "build", "learn", "community"})

if __name__ == "__main__":
    unittest.main()
