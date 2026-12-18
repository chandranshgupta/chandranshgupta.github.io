"""404 route matcher ka test: asli generated #routes JSON aur asli 404.js use karta hai.

Hinglish: matcher browser ka code hai, isliye Node me stub DOM ke saath
assets/js/404.js chalaate hain aur suggestion ka href padhte hain.
"""
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

HARNESS = r"""
const fs = require('fs');
const vm = require('vm');
const [, , jsPath, routesPath, pathname] = process.argv;
const routesJson = fs.readFileSync(routesPath, 'utf8');
const code = fs.readFileSync(jsPath, 'utf8');
const store = {};
// Hinglish: har element ke liye no-op proxy, sirf suggestion element ka href record hota hai
function fake(id) {
  const o = { attrs: {}, textContent: '' };
  return new Proxy(o, {
    get(t, k) {
      if (k in t) return t[k];
      if (k === 'setAttribute') return (n, v) => { t.attrs[n] = v; };
      if (k === 'getAttribute') return (n) => t.attrs[n] ?? null;
      if (k === 'getContext') return () => fake('ctx');
      return () => {};
    },
    set(t, k, v) { t[k] = v; return true; },
  });
}
const els = {};
const document = {
  getElementById(id) {
    if (id === 'routes') return { textContent: routesJson };
    if (!els[id]) els[id] = fake(id);
    return els[id];
  },
  addEventListener() {},
};
const sandbox = {
  document,
  window: { location: { pathname }, matchMedia: () => ({ matches: true }), addEventListener() {} },
  console,
  setTimeout: () => 0,
  requestAnimationFrame: () => 0,
  getComputedStyle: () => ({ getPropertyValue: () => '' }),
  navigator: {},
};
sandbox.window.matchMedia = () => ({ matches: true });
document.documentElement = fake('html');
vm.createContext(sandbox);
vm.runInContext(code, sandbox);
const sug = els['err-suggest'];
process.stdout.write(JSON.stringify({ href: sug ? sug.attrs['href'] : null }));
"""


def generated_routes_json() -> str:
    html = (ROOT / "404.html").read_text(encoding="utf8")
    m = re.search(r'<script type="application/json" id="routes">(.*?)</script>', html, re.S)
    if not m:
        raise AssertionError("404.html me #routes JSON block nahi mila")
    return m.group(1)


@unittest.skipUnless(shutil.which("node"), "node nahi mila; matcher test skip")
class RouteMatcher(unittest.TestCase):
    def suggest(self, pathname: str) -> str:
        with tempfile.TemporaryDirectory() as d:
            harness = Path(d) / "harness.js"
            routes = Path(d) / "routes.json"
            harness.write_text(HARNESS, encoding="utf8")
            routes.write_text(generated_routes_json(), encoding="utf8")
            out = subprocess.run(
                ["node", str(harness), str(ROOT / "assets/js/404.js"), str(routes), pathname],
                capture_output=True, text=True, check=True,
            )
        return json.loads(out.stdout)["href"]

    def test_misspelled_project_suggests_its_page(self):
        # Hinglish: "sarvdrishti" (typo) ko Sarvadrishti ka page suggest karna chahiye, /#projects nahi
        self.assertEqual(self.suggest("/projects/sarvdrishti/"), "/projects/sarvadrishti/")

    def test_misspelled_llms_file_still_matches(self):
        self.assertEqual(self.suggest("/llm.txt"), "/llms.txt")

    def test_exact_project_path_matches_itself(self):
        self.assertEqual(self.suggest("/projects/sensorlab/"), "/projects/sensorlab/")


if __name__ == "__main__":
    unittest.main()
