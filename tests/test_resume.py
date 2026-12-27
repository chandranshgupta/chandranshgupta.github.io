"""Resume section: har role ka PDF maujood ho aur public PDF me phone/NDA detail na ho."""
import os
import re
import shutil
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Resume(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import build
        build.main()
        with open(os.path.join(ROOT, "index.html"), encoding="utf8") as f:
            cls.html = f.read()
        cls.links = re.findall(r'href="/(assets/resume/[^"]+\.pdf)"', cls.html)

    def test_four_role_pdfs_are_linked_and_real(self):
        self.assertEqual(len(set(self.links)), 4)
        for rel in self.links:
            with open(os.path.join(ROOT, rel), "rb") as f:
                self.assertEqual(f.read(5), b"%PDF-", rel)

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext nahi mila")
    def test_public_pdfs_hide_phone_and_nda_detail(self):
        for rel in self.links:
            text = subprocess.run(["pdftotext", os.path.join(ROOT, rel), "-"], capture_output=True, check=True).stdout.decode("utf8", "replace")
            for bad in ("930 002", "Ghidra", "OSINT and telecom", "Anveshak", "50+ applications"):
                self.assertNotIn(bad, text, rel)
            self.assertIn("under NDA", text, rel)


if __name__ == "__main__":
    unittest.main()
