"""Task 8: baseline security properties of the built site. Each confirmed audit finding adds a test here."""
import glob, json, os, re, subprocess, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; "
       "object-src 'none'; base-uri 'none'; form-action 'none'")
ALLOWED_HOSTS = ("github.com", "www.linkedin.com", "chandranshgupta.github.io", "linkedin.com")

def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf8") as f:
        return f.read()

def pages():
    return ["index.html", "404.html"] + sorted(os.path.relpath(p, ROOT).replace("\\", "/") for p in glob.glob(os.path.join(ROOT, "projects", "*", "index.html")))

def js_files():
    # Hinglish: assets/js ke saare JS files scan karne ke liye helper (404.js, favicon-clock.js, theme.js samet)
    return sorted(os.path.relpath(p, ROOT).replace("\\", "/") for p in glob.glob(os.path.join(ROOT, "assets", "js", "*.js")))

def strip_json_blocks(h):
    return re.sub(r'<script type="application/(?:ld\+)?json"[^>]*>.*?</script>', "", h, flags=re.S)

class BuiltSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import build
        build.main()

    def test_every_page_carries_the_exact_content_security_policy(self):
        for rel in pages():
            self.assertIn('<meta http-equiv="Content-Security-Policy" content="%s">' % CSP, read(rel), rel)

    def test_no_inline_script_or_style_blocks_other_than_json_data(self):
        for rel in pages():
            h = strip_json_blocks(read(rel))
            self.assertNotRegex(h, r"<script(?![^>]*\bsrc=)[^>]*>", rel)
            self.assertNotIn("<style", h, rel)

    def test_no_inline_style_or_event_handler_attributes_in_pages_or_script_templates(self):
        for rel in pages() + js_files():
            h = read(rel)
            self.assertIsNone(re.search(r'\sstyle=["\']', h), rel + " has an inline style attribute")
            self.assertIsNone(re.search(r"\son[a-z]+=[\"']", h), rel + " has an inline event handler")

    def test_script_has_no_code_evaluation_or_document_write(self):
        # Hinglish: saare assets/js/*.js files me eval/document.write/insertAdjacentHTML check karo
        for p in js_files():
            js = read(p)
            for bad in ("eval(", "new Function", "document.write", "insertAdjacentHTML", "setTimeout(\"", "setInterval(\""):
                self.assertNotIn(bad, js, f"{p}: {bad}")

    def test_new_tab_links_always_carry_noopener(self):
        sources = [strip_json_blocks(read(r)) for r in pages()] + [read(p) for p in js_files()]
        for src in sources:
            for tag in re.findall(r"<a\b[^>]*target=\"_blank\"[^>]*>", src):
                self.assertRegex(tag, r'rel="[^"]*noopener')

    def test_window_open_calls_use_noopener(self):
        for p in js_files():
            for call in re.findall(r"window\.open\([^)]*\)", read(p)):
                self.assertIn("noopener", call, p)

    def test_every_page_link_and_asset_stays_on_the_site_or_the_allowlist(self):
        for rel in pages():
            for val in re.findall(r'(?:src|href)="(https?://[^"]+)"', strip_json_blocks(read(rel))):
                host = re.match(r"https?://([^/]+)", val).group(1)
                self.assertIn(host, ALLOWED_HOSTS, "%s: %s" % (rel, val))

    def test_json_data_blocks_cannot_close_their_own_script_tag(self):
        for rel in pages():
            for body in re.findall(r'<script type="application/(?:ld\+)?json"[^>]*>(.*?)</script>', read(rel), re.S):
                self.assertNotIn("</", body, rel)
                json.loads(body)

    def test_nothing_private_is_tracked_by_git(self):
        files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
        for f in files:
            self.assertFalse(re.search(r"(^|/)\.env|\.key$|\.pem$|^docs/|\.local\.|\.superpowers/", f), f)

if __name__ == "__main__":
    unittest.main()
