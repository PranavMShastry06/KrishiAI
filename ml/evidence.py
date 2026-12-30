"""Generate a portable evaluation sheet directly from verified CPU decisions."""
from pathlib import Path
import json
from ml.offline_panel import evaluate

HEADER = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>Krishi AI | Reviewed panels</title>
<style>
body{font:16px/1.5 system-ui;color:#123e36;background:#f3f5eb;margin:auto;padding:4vw;max-width:980px}
h1{font-size:clamp(32px,5vw,56px);letter-spacing:-.04em;line-height:1.1}
section{break-inside:avoid;background:white;margin:2em 0;padding:3%;border-radius:20px}
h2{margin:0}b{letter-spacing:.12em;font-size:13px}div{overflow:auto}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
th,td{text-align:center;padding:.5em;border:2px solid white;background:#f2f5f4}
th:first-child{text-align:left}meter{display:block;width:100%;height:22px}
small{display:block;color:#4b645d}caption{text-align:left;margin:1em 0}
@media print{body{font-size:12px}*{print-color-adjust:exact}}
</style><body><b>KRISHI AI &nbsp; / &nbsp; CPU EVALUATION</b>
<h1>When does the model answer?</h1>
<p>Coverage counts all decisions. Damage recall counts correct pest-related labels among reviewed
damage cases. An uncertain result counts as a miss for recall. Each row is a true label.
Darker cells represent larger shares of that row. Amber marks abstentions.</p>
<p>Downloaded images, small screened panels, no verified farm separation.
Soybean calibration was assessed on a previously examined panel.
Tea was tested on separate Assam families with plain backgrounds. These figures cannot establish field accuracy.</p>"""


def sheet(crop, data):
    body = f"<section><h2>{crop.title()}</h2><small>{data['version']}</small>"
    for title, num, den in (("Coverage", "completed", "tested"),
                            ("Damage recall", "damage_hits", "damage_total")):
        a, b = data[num], data[den]
        body += f"<p>{title} · {a}/{b} ({a/b:.1%})<meter value='{a}' max='{b}'>{a}/{b}</meter></p>"
    body += (f"<p>Macro F1 {data['macro_f1']:.3f} · {data['false_alerts']} false pest alerts "
             f"among {data['controls']} controls</p><div><table><caption>Predictions and class metrics"
             "</caption><tr><th>Actual</th>")
    body += "".join(f"<th>{c.replace('_',' ')}</th>" for c in data["columns"])
    body += "<th>Precision</th><th>Recall</th><th>F1</th></tr>"
    for i, row in enumerate(data["matrix"]):
        body += f"<tr><th>{data['labels'][i].replace('_',' ')}</th>"
        for j, count in enumerate(row):
            color = "241,162,42" if j == len(row)-1 else "42,171,135"
            body += f'<td style="background:rgba({color},{.05+.65*count/sum(row):.3f})">{count}</td>'
        p, r = data["precision"][i], data["recall"][i]
        f1 = 2*p*r/(p+r) if p+r else 0
        body += f"<td>{p:.3f}</td><td>{r:.3f}</td><td>{f1:.3f}</td></tr>"
    return body + "</table></div></section>"


def external():
    """Keep independent, original-pixel transfers distinct from gallery replays."""
    root = Path("docs/metrics")
    field = json.loads((root/"tea/mixed/field.json").read_text())
    soy = json.loads((root/"soy-external/external.json").read_text())
    body = ("<section><h2>Independent source checks</h2>"
            "<p>Both crops failed on new backgrounds. These are original-pixel tests. "
            "Do not combine them with the screened gallery panels above.</p>"
            "<div><table><tr><th>Panel</th><th>Raw F1</th><th>Correct / accepted</th>"
            "<th>Damage hits</th><th>False alerts</th></tr>")
    for name,r in [("Tea · field",field),("Soybean · deployed",soy["baseline"]),
                   ("Soybean · rejected trial",soy["candidate"])]:
        accepted = f"{r['correct_accepted']}/{r['accepted']}" if r["accepted"] else "None accepted"
        body += (f"<tr><th>{name}</th><td>{r['macro avg']['f1-score']:.3f}</td>"
                 f"<td>{accepted}</td><td>{r['accepted_damage_correct']}/{r['damage_only']}</td>"
                 f"<td>{r['false_alerts']}</td></tr>")
    return (body + "</table></div><p>Tea requires a light paper backing. Soybean can "
            "miss injury even on a healthy-looking result. Inspect the plant directly. "
            "See TEA.md and soy-progress.md for the review protocols.</p></section>")


if __name__ == "__main__":
    html = HEADER
    for crop, pinned in json.loads(Path("docs/metrics/offline-panel.json").read_text()).items():
        replay = evaluate(crop)
        for key in pinned.keys() - {"median_ort_ms", "max_abs_error"}:
            if replay[key] != pinned[key]:
                raise ValueError(f"Review changed {crop} {key} before publishing")
        html += sheet(crop, replay)
    Path("docs/evaluation.html").write_text(html + external() + "</body></html>\n", encoding="utf8")
