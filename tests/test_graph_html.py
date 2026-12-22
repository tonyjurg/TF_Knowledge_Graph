"""Run with: python -B -m unittest discover -s tests -v.

The DOM regression uses a local Chromium browser (GRAPH_TEST_BROWSER can select
its executable). Cytoscape is stubbed so no CDN or dataset downloads are needed.
"""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = json.loads((ROOT / "generate_cytoscape_html.ipynb").read_text(encoding="utf-8"))
HTML_SOURCE = next(
    "".join(cell["source"])
    for cell in NOTEBOOK["cells"]
    if cell["cell_type"] == "code" and "html_template =" in "".join(cell["source"])
)


def generate_html(elements):
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory)
        (path / "n1904_elements.json").write_text(json.dumps(elements), encoding="utf-8")
        subprocess.run(
            [sys.executable, "-B", "-c", HTML_SOURCE],
            cwd=path, check=True, capture_output=True, text=True,
        )
        return (path / "n1904_graph_contextmenu.html").read_text(encoding="utf-8")


class ScriptParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.current = {"attrs": dict(attrs), "text": ""}
            self.scripts.append(self.current)

    def handle_data(self, data):
        if self.current is not None:
            self.current["text"] += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.current = None


def local_browser():
    candidates = [
        os.environ.get("GRAPH_TEST_BROWSER"),
        shutil.which("chromium"), shutil.which("chromium-browser"),
        shutil.which("google-chrome"), shutil.which("msedge"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    return next((candidate for candidate in candidates if candidate and Path(candidate).is_file()), None)


class GraphHTMLTests(unittest.TestCase):
    def test_embedded_json_cannot_close_script_and_round_trips(self):
        payloads = [
            "</script><script>window.scanInjected=true</script>",
            "</ScRiPt><img src=x onerror=window.scanInjected=true>",
            "<!-- <script> & < > \\\u003c Ελληνικά \u2028\u2029",
        ]
        elements = {"nodes": [{"data": {"description": value}} for value in payloads], "edges": []}
        parser = ScriptParser()
        parser.feed(generate_html(elements))
        # Two external libraries, the inert graph data, and the viewer initializer.
        self.assertEqual(len(parser.scripts), 4)
        graph = next(script for script in parser.scripts if script["attrs"].get("id") == "graph-data")
        self.assertNotIn("<", graph["text"])
        self.assertEqual(json.loads(graph["text"]), elements)

    def test_checked_in_viewer_matches_notebook_output(self):
        elements = json.loads((ROOT / "n1904_elements.json").read_text(encoding="utf-8"))
        self.assertEqual(
            generate_html(elements),
            (ROOT / "n1904_graph_contextmenu.html").read_text(encoding="utf-8"),
        )

    def test_tooltips_render_untrusted_values_as_text_in_browser(self):
        browser = local_browser()
        if browser is None:
            self.skipTest("Set GRAPH_TEST_BROWSER to a local Chromium browser for DOM verification")
        payload = "<img src=x onerror=window.scanInjected=true>"
        node = {"label": payload, "type": payload, "description": payload, "datatype": payload}
        edge = {"freqDetail": {"freq": [[payload, payload], ["λόγος", 0]], "total": payload}}
        elements = {"nodes": [{"data": node}], "edges": [{"data": edge}]}
        html = generate_html(elements)
        # Remove external resources; exercise the actual viewer callback against a real DOM.
        html = html.replace("<script src='https://unpkg.com/cytoscape@3.26.0/dist/cytoscape.min.js'></script>", "")
        html = html.replace("<script src='https://unpkg.com/cytoscape-context-menus/cytoscape-context-menus.js'></script>", "")
        html = html.replace("<link rel='stylesheet' href='https://unpkg.com/cytoscape-context-menus/cytoscape-context-menus.css' />", "")
        stub = """<script>
          window.handlers = {};
          window.cytoscape = () => ({
            contextMenus() {},
            on(event, ...args) { handlers[event] = args[args.length - 1]; }
          });
        </script>"""
        checks = """<script>
          window.addEventListener('load', () => {
            const result = document.createElement('pre');
            result.id = 'regression-result';
            const tip = document.getElementById('tooltip');
            const data = JSON.parse(document.getElementById('graph-data').textContent);
            function check(ok, message) { if (!ok) throw new Error(message); }
            function hover(value, isNode, faded = false) {
              handlers.mouseover({target: {
                data: () => value, isNode: () => isNode, hasClass: () => faded
              }});
            }
            try {
              hover(data.nodes[0].data, true);
              check(tip.querySelectorAll('tr').length === 4, 'Node rows');
              Array.from(tip.querySelectorAll('td')).forEach(cell => {
                check(cell.textContent === data.nodes[0].data.label, 'Node literal text');
              });
              check(!tip.querySelector('img, script, svg, iframe'), 'Node active HTML');
              hover(data.edges[0].data, false);
              const rows = tip.querySelectorAll('tbody tr');
              check(rows.length === 3, 'Frequency rows and stated total');
              check(rows[0].cells[0].textContent === data.nodes[0].data.label, 'Frequency literal text');
              check(rows[0].cells[1].textContent === data.nodes[0].data.label, 'Count literal text');
              check(rows[1].cells[0].textContent === 'λόγος', 'Unicode');
              check(rows[1].cells[1].textContent === '0', 'Zero count');
              check(rows[2].querySelectorAll('strong').length === 2, 'Total emphasis');
              check(rows[2].cells[1].textContent === data.nodes[0].data.label, 'Total literal text');
              check(!tip.querySelector('img, script, svg, iframe'), 'Edge active HTML');
              hover({}, true);
              check(tip.querySelectorAll('td')[2].textContent === '(none)', 'Missing description');
              hover({}, false);
              check(tip.textContent === 'No frequency info.', 'Clear stale table');
              hover({}, true, true);
              check(tip.style.display === 'none', 'Faded elements hide tooltip');
              setTimeout(() => {
                result.dataset.status = window.scanInjected ? 'failed' : 'passed';
                result.textContent = window.scanInjected ? 'Injected event executed' : 'All DOM assertions passed';
                document.body.append(result);
              }, 100);
            } catch (error) {
              result.dataset.status = 'failed';
              result.textContent = error.message;
              document.body.append(result);
            }
          });
        </script>"""
        html = html.replace("  <script>\n    window.onload", stub + "\n  <script>\n    window.onload", 1)
        html = html.replace("</body>", checks + "\n</body>")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            fixture = path / "regression.html"
            fixture.write_text(html, encoding="utf-8")
            completed = subprocess.run(
                [browser, "--headless", "--disable-gpu", "--disable-extensions",
                 "--no-first-run", "--disable-background-networking",
                 "--no-proxy-server", "--host-resolver-rules=MAP * ~NOTFOUND",
                 "--user-data-dir=" + str(path / "profile"),
                 "--virtual-time-budget=2000", "--dump-dom", fixture.as_uri()],
                capture_output=True, text=True, encoding="utf-8", timeout=60,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn('id="regression-result" data-status="passed"', completed.stdout,
                          completed.stdout[-2500:] + completed.stderr[-1000:])


if __name__ == "__main__":
    unittest.main()
