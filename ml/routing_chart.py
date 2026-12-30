"""Render aggregate evaluation rows without private photo links."""
import json
from pathlib import Path
from html import escape

docs = Path('docs')
rows = json.loads((docs/'metrics/crop-external.json').read_text())
order = ['Zea mays','Oryza sativa','Glycine max','Camellia sinensis']
html = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Krishi AI · Crop routing</title>
<style>body{max-width:960px;margin:auto;padding:4vw;color:#10251e;background:#f5f2e7;font:17px/1.5 system-ui}
table{width:100%;background:white;border-collapse:collapse}td,th{padding:.6rem;border-bottom:1px solid #ddd;text-align:right}
th:first-child{text-align:left}b{color:#286344}progress{accent-color:#286344;width:110px}div{overflow:auto}</style>
<h1>Crop routing remains experimental</h1>
<p>21 of 94 supported observations matched. Only 45 of 176 unsupported observations were rejected.
Read each row across to see which crop the classifier proposed. The bar shows correct recognition
for the first four species and correct rejection for all other species.</p>
<div><table><thead><tr><th>Reference species</th><th>Maize</th><th>Rice</th><th>Soybean</th>
<th>Tea</th><th>Reject</th><th>Correct</th></tr></thead><tbody>"""
for name, counts in rows.items():
    n = sum(counts)
    hit = counts[order.index(name) if name in order else 4]
    html += f'<tr><th scope="row">{escape(name)}</th>'
    html += ''.join(f'<td>{x}</td>' for x in counts)
    html += f'<td><progress max="{n}" value="{hit}"></progress> {hit}/{n}</td></tr>'
html += """</tbody></table></div><p>Source: CC BY iNaturalist observations. See
<a href="CROP_ROUTING.md">trial methods</a> and <a href="evaluation.html">damage metrics</a>.</p></html>"""
(docs/'routing.html').write_text(html,encoding='utf8')
