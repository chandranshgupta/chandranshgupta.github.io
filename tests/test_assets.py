"""Task 5: share image, icon set and the social tags that point at them."""
import json, os, re, unittest
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "https://chandranshgupta.github.io"

def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf8") as f:
        return f.read()

def meta(html, key):
    m = re.search(r'<meta (?:property|name)="%s" content="(.*?)">' % re.escape(key), html)
    return m.group(1) if m else None

class Assets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import build
        build.main()
        cls.projects = [p for p in json.loads(read("data/projects.json")) if not (p.get("full") or p.get("hidden"))]

    def test_share_image_is_1200_by_630_and_under_300_kb(self):
        path = os.path.join(ROOT, "og-cover.jpg")
        self.assertTrue(os.path.exists(path))
        with Image.open(path) as im:
            self.assertEqual(im.size, (1200, 630))
        self.assertLess(os.path.getsize(path), 300 * 1024)

    def test_png_icons_have_their_sizes(self):
        for name, size in (("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)):
            with Image.open(os.path.join(ROOT, name)) as im:
                self.assertEqual(im.size, (size, size), name)

    def test_favicon_ico_holds_16_32_and_48_pixel_images(self):
        with Image.open(os.path.join(ROOT, "favicon.ico")) as im:
            sizes = im.info["sizes"]
        for s in ((16, 16), (32, 32), (48, 48)):
            self.assertIn(s, sizes)

    def test_svg_favicon_exists(self):
        self.assertIn("CG", read("favicon.svg"))

    def test_home_page_social_tags_point_at_the_share_image(self):
        h = read("index.html")
        self.assertEqual(meta(h, "og:image"), URL + "/og-cover.jpg")
        self.assertEqual(meta(h, "og:image:width"), "1200"); self.assertEqual(meta(h, "og:image:height"), "630")
        self.assertTrue(meta(h, "og:image:alt"))
        self.assertEqual(meta(h, "twitter:card"), "summary_large_image")
        self.assertEqual(meta(h, "og:url"), URL + "/")
        self.assertEqual(meta(h, "theme-color"), "#1d44b5")
        self.assertEqual(h.count('property="og:title"'), 1)

    def test_every_project_page_shares_its_own_screenshot(self):
        for p in self.projects:
            h = read("projects/%s/index.html" % p["slug"])
            self.assertEqual(meta(h, "og:image"), "%s/img/%s.jpg" % (URL, p["img"]), p["slug"])
            with Image.open(os.path.join(ROOT, "img", p["img"] + ".jpg")) as im:
                w, hgt = im.size
            self.assertEqual(meta(h, "og:image:width"), str(w)); self.assertEqual(meta(h, "og:image:height"), str(hgt))
            self.assertEqual(meta(h, "og:url"), "%s/projects/%s/" % (URL, p["slug"]))
            self.assertEqual(meta(h, "twitter:card"), "summary_large_image")
            self.assertEqual(h.count('property="og:title"'), 1)
            self.assertIn('<link rel="apple-touch-icon" href="/apple-touch-icon.png">', h)

    def test_every_page_loads_the_favicon_animation_and_its_worker_exists(self):
        pages = ["index.html"] + ["projects/%s/index.html" % p["slug"] for p in self.projects]
        for rel in pages:
            self.assertRegex(read(rel), r'<script src="/assets/js/favicon-animate\.js\?v=[0-9a-f]{8}" defer></script>', rel)
        self.assertTrue(os.path.exists(os.path.join(ROOT, "assets/js/favicon-clock.js")))

if __name__ == "__main__":
    unittest.main()
