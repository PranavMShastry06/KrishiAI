"""Render private, offline-readable diagrams and print the slide deck using local Chrome."""
import html
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"artifacts"
CHROME = Path(os.getenv("CHROME_PATH") or ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
              if os.name != "nt" else r"C:\Program Files\Google\Chrome\Application\chrome.exe"))


def render():
    source = (ROOT/"docs/diagrams.md").read_text(encoding="utf-8-sig")
    parts = re.findall(r"^## (.*?)\n(?:(?!^## ).)*?^```mermaid\n(.*?)^```", source, re.S | re.M)
    if len(parts) != 7 or not (OUT/"mermaid.min.js").exists():
        raise ValueError("Need seven source diagrams and the cached Mermaid library")
    body = "".join(f'<section><h2>{html.escape(title)}</h2>'
                   f'<pre class="mermaid">{html.escape(code)}</pre></section>' for title,code in parts)
    page = OUT/"demo10-render.html"
    page.write_text("""<!doctype html><html><head><meta charset="utf-8"><title>Krishi AI</title>
<style>body{font:16px system-ui;color:#163d30;background:#edf3ea}
section{margin:2rem auto;background:white;max-width:1350px;padding:2rem;break-after:page}
h2{border-bottom:2px solid #86c772;padding-bottom:.6em}svg{display:block;margin:auto}</style>
</head><body>""" + body + """<script src="mermaid.min.js"></script>
<script>mermaid.initialize({startOnLoad:false,theme:'forest',flowchart:{htmlLabels:false}});
mermaid.run().then(()=>document.body.dataset.ready='yes')</script></body></html>""",encoding="utf8")
    with TemporaryDirectory(dir=OUT,ignore_cleanup_errors=True) as profile:
        command = [CHROME,"--headless","--disable-gpu","--disable-background-networking",
                   "--no-first-run","--user-data-dir="+profile,"--virtual-time-budget=15000"]
        rendered = subprocess.check_output(command+["--dump-dom",page.as_uri()],timeout=180).decode()
        rendered = re.sub("<script.*?</script>", "", rendered, flags=re.S)
        if ('data-ready="yes"' not in rendered or rendered.count("<svg")!=7 or
                "Syntax error in text" in rendered or "<script" in rendered):
            raise ValueError("Diagram rendering incomplete")
        (OUT/"demo10-diagrams.html").write_text(rendered,encoding="utf8")
        pdf = OUT/"demo10-slides.pdf"
        subprocess.run(command+["--no-pdf-header-footer","--print-to-pdf="+str(pdf),
                                (ROOT/"docs/presentation.html").as_uri()],check=True,timeout=180)
        if not pdf.read_bytes().startswith(b"%PDF-"):
            raise ValueError("Slide export failed")
        print("Seven diagrams and slide PDF rendered",pdf.stat().st_size)


if __name__ == "__main__":
    render()
