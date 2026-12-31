"""Task 1.5: generated sw.js offline service worker aur precache verification."""
import glob
import hashlib
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf8") as f:
        return f.read()


def parse_precache(sw_src):
    # Hinglish: sw.js se PRECACHE JSON array extract karo
    m = re.search(r"const\s+PRECACHE\s*=\s*(\[.*?\]);", sw_src, re.S)
    if not m:
        raise AssertionError("sw.js me PRECACHE array nahi mila")
    return json.loads(m.group(1))


def url_to_disk_rel(url_path):
    # Hinglish: served URL path ko disk ke relative path me badlo
    url_path = url_path.split("?")[0]
    if url_path == "/":
        return "index.html"
    if url_path.endswith("/"):
        return url_path.strip("/") + "/index.html"
    return url_path.lstrip("/")


class OfflineServiceWorker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import build
        build.main()

    def test_sw_exists_and_precache_paths_exist_on_disk(self):
        sw_path = os.path.join(ROOT, "sw.js")
        self.assertTrue(os.path.isfile(sw_path), "build.py ke baad sw.js missing hai")
        entries = parse_precache(read("sw.js"))
        self.assertTrue(entries, "PRECACHE list khali nahi honi chahiye")
        self.assertEqual(len(entries), len(set(entries)), "PRECACHE me duplicate entries hain")
        for entry in entries:
            rel = url_to_disk_rel(entry)
            self.assertTrue(os.path.isfile(os.path.join(ROOT, rel)), f"Missing precache target: {entry} -> {rel}")

    def test_every_style_and_script_link_carries_the_file_version(self):
        # Hinglish: purana cached CSS naye HTML ke saath na lage, isliye URL file ke content se badalta hai
        entries = set(parse_precache(read("sw.js")))
        pages = ["index.html", "404.html"] + [os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, "projects", "*", "index.html"))]
        for page in pages:
            refs = re.findall(r'(?:href|src)="(/assets/(?:css|js)/[^"]+)"', read(page))
            self.assertTrue(refs, page)
            for ref in refs:
                rel, _, version = ref.lstrip("/").partition("?v=")
                with open(os.path.join(ROOT, rel), "rb") as f:
                    expected = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()[:8]
                self.assertEqual(version, expected, "%s: %s" % (page, ref))
                self.assertIn(ref, entries, "%s: %s" % (page, ref))

    def test_install_bypasses_the_browser_http_cache(self):
        self.assertIn('cache: "reload"', read("sw.js"))

    def test_sw_is_not_in_its_own_precache_list(self):
        entries = parse_precache(read("sw.js"))
        self.assertNotIn("/sw.js", entries)
        self.assertNotIn("sw.js", entries)

    def test_sw_is_byte_identical_across_two_builds(self):
        import build
        before = hashlib.sha256(read("sw.js").encode("utf8")).hexdigest()
        build.main()
        after = hashlib.sha256(read("sw.js").encode("utf8")).hexdigest()
        self.assertEqual(before, after)

    def test_all_served_project_and_root_files_are_in_precache(self):
        entries = set(parse_precache(read("sw.js")))
        required_root = ["/", "/404.html", "/og-cover.jpg", "/favicon.ico", "/site.webmanifest"]
        for name in ("apple-touch-icon.png", "icon-192.png", "icon-512.png", "favicon-32.png"):
            if os.path.isfile(os.path.join(ROOT, name)):
                required_root.append("/" + name)
        for req in required_root:
            self.assertIn(req, entries, f"Root asset precache se missing: {req}")

        for p in glob.glob(os.path.join(ROOT, "projects", "*", "index.html")):
            slug = os.path.basename(os.path.dirname(p))
            route = f"/projects/{slug}/"
            self.assertIn(route, entries, f"Project route precache se missing: {route}")

    def test_sw_is_plain_same_origin_and_csp_safe(self):
        sw = read("sw.js")
        for bad in ("eval(", "new Function", "document.write", "insertAdjacentHTML", 'setTimeout("', 'setInterval("', "<script", "http://", "https://"):
            self.assertNotIn(bad, sw, f"Forbidden construct in sw.js: {bad}")
        self.assertIn('req.method !== "GET"', sw)
        self.assertIn("url.origin !== self.location.origin", sw)

    def test_discovery_files_valid_and_unaffected_by_sw(self):
        sm = read("sitemap.xml")
        self.assertIn("<urlset", sm)
        self.assertIn("<loc>", sm)
        self.assertNotIn("sw.js", sm)
        for fname in ("llms.txt", "llms-full.txt"):
            txt = read(fname)
            self.assertTrue(txt.strip(), fname)
            self.assertNotIn("sw.js", txt, fname)


if __name__ == "__main__":
    unittest.main()
