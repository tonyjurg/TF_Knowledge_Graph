import contextlib
import io
import json
import os
from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class GraphHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = []
        self.graph_data = []
        self.in_graph_data = False

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.scripts.append(dict(attrs))
            self.in_graph_data = dict(attrs).get("id") == "graph-data"

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_graph_data = False

    def handle_data(self, data):
        if self.in_graph_data:
            self.graph_data.append(data)


class GraphHTMLTests(unittest.TestCase):
    def test_embedded_json_preserves_data_and_script_boundaries(self):
        notebook = json.loads((ROOT / "generate_cytoscape_html.ipynb").read_text())
        generator = next(
            "".join(cell["source"])
            for cell in notebook["cells"]
            if cell["cell_type"] == "code"
            and 'html_template = """' in "".join(cell["source"])
        )
        values = [
            "Ordinary description",
            '</script><script id="injected">window.marker = true</script>',
            '</ScRiPt ><script id="injected">window.marker = true</script>',
            '<!--<script> & <tag> "quotes" \\ backslash \u03b1\u2028\u2029',
        ]
        for value in values:
            with self.subTest(value=value), tempfile.TemporaryDirectory() as directory:
                elements = {
                    "nodes": [{"data": {"id": "example", "description": value}}],
                    "edges": [{"data": {"source": "example", "target": value}}],
                    value: {"metadata": value},
                }
                Path(directory, "n1904_elements.json").write_text(json.dumps(elements))
                previous = Path.cwd()
                try:
                    os.chdir(directory)
                    with contextlib.redirect_stdout(io.StringIO()):
                        exec(compile(generator, "generate_cytoscape_html.ipynb", "exec"), {})
                finally:
                    os.chdir(previous)
                html = Path(directory, "n1904_graph_contextmenu.html").read_text()
                parser = GraphHTMLParser()
                parser.feed(html)
                self.assertEqual(len(parser.scripts), 4)
                raw_json = "".join(parser.graph_data)
                self.assertNotIn("<", raw_json)
                self.assertEqual(json.loads(raw_json), elements)


if __name__ == "__main__":
    unittest.main()
