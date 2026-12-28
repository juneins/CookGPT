import json, re, sys, tempfile
from pathlib import Path
sys.path[:0] = ["skill/scripts", "tests"]
import make_handbook as m
from test_scripts import jpeg_size
b = m.find_browser()
plan = json.loads(Path("examples/bak-kut-teh.json").read_text(encoding="utf-8"))
probe = """<script>
const px = e => Math.round(e.getBoundingClientRect().height);
document.documentElement.dataset.probe = JSON.stringify({
 inner: innerWidth, body: document.body.getBoundingClientRect().width,
 cards: [...document.querySelectorAll('.step')].map(px),
 titles: [...document.querySelectorAll('.step h4')].map(px),
 pages: [...document.querySelectorAll('.page')].map(p => p.children.length)}).replace(/"/g, "'");
</script></body>"""
for paged in (False, True):
    w = Path(tempfile.mkdtemp())
    f = w / "a.html"
    f.write_text(m.build_html(plan, paged).replace("</body>", probe), encoding="utf-8")
    dom, _ = m.run_browser(b, w, f, "--window-size=400,800", "--dump-dom")
    print("REPORT", re.search(r'<html[^>]*>', dom)[0])
print("REPORT jpg", jpeg_size(next(Path("out").glob("*.jpg")).read_bytes()))
pdf = next(Path("out").glob("*.pdf")).read_bytes()
print("REPORT pdf pages", len(re.findall(rb"/Type ?/Page\b", pdf)), sorted({x.decode() for x in re.findall(rb"/BaseFont ?/([\w+-]+)", pdf)}))
