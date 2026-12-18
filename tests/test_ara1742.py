
import json, re, sys, threading, unittest, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from climbing_route_log.core import DEMO, analyze, grafico_svg
from climbing_route_log.web import DICIONARIOS, pagina_html
from climbing_route_log.server import make_server

class CoreTest(unittest.TestCase):

    def test_demo_values(self):
        r = analyze(DEMO)
        self.assertEqual([m["v"] for m in r["metrics"]], [7, 71.43, 6.8, 151, 5.0, 84])
        self.assertEqual(r["verdict"], "project")
        self.assertEqual(r["details"][0]["v"], "5")
    def test_pyramid_verdict_when_projects_close(self):
        data = {"routes": [dict(r, sent=True) for r in DEMO["routes"]]}
        self.assertEqual(analyze(data)["verdict"], "pyramid")
    def test_invalid(self):
        with self.assertRaises(ValueError): analyze({"routes": []})
        with self.assertRaises(ValueError): analyze({"routes": [{"grade": 0, "attempts": 1, "heightM": 10}]})

    def test_grafico_deterministic(self):
        svg = grafico_svg(analyze(DEMO))
        self.assertEqual(svg, grafico_svg(analyze(DEMO)))
        self.assertIn("#fbbf24", svg)

class I18nTest(unittest.TestCase):
    def test_same_keys_non_empty(self):
        en = sorted(DICIONARIOS["en"])
        self.assertEqual(sorted(DICIONARIOS["pt"]), en)
        self.assertEqual(sorted(DICIONARIOS["es"]), en)
        for lang in DICIONARIOS.values():
            for v in lang.values(): self.assertTrue(str(v).strip())
    def test_page_embeds_dicts_selector_localstorage(self):
        html = pagina_html()
        m = re.search(r'<script id="i18n-data" type="application/json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(m); data = json.loads(m.group(1))
        self.assertEqual(sorted(data), ["en", "es", "pt"])
        self.assertEqual(sorted(data["pt"]), sorted(data["en"]))
        for l in ("en", "pt", "es"): self.assertIn(f'data-lang="{l}"', html)
        self.assertIn('localStorage.getItem("ara1742-lang") || "en"', html)
        self.assertIn('localStorage.setItem("ara1742-lang"', html)
        self.assertIn('<html lang="en">', html)
        self.assertIsNone(re.search(r"https?://(?!127\.0\.0\.1)", html))
    def test_readmes_link_each_other(self):
        files = ["README.md", "README.pt-BR.md", "README.es.md"]
        for f in files:
            text = (ROOT / f).read_text(encoding="utf-8")
            for other in files:
                if other != f: self.assertIn(other, text[:1200])
            self.assertIn("assets/demo.gif", text)
            self.assertIn("127.0.0.1:17420", text)

class ServerTest(unittest.TestCase):
    def test_health_demo_post_page(self):
        server = make_server(0)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True); t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health") as r:
                self.assertEqual(json.load(r), {"ok": True, "agente": "ara1742", "porta": 17420})
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/demo") as r:
                self.assertTrue(json.load(r)["verdict"])
            req = urllib.request.Request(f"http://127.0.0.1:{port}/api/log",
                data=json.dumps(DEMO).encode(), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as r:
                self.assertEqual(r.status, 200)
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as r:
                self.assertIn("#fbbf24", r.read().decode())
        finally:
            server.shutdown(); server.server_close()

if __name__ == "__main__":
    unittest.main()
