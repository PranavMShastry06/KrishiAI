"""Summarize device decisions. The credited gallery overlaps the panel, so report it separately."""
import json
from pathlib import Path
from statistics import median


def summarize(root):
    references = json.loads((root / "references.json").read_text())
    rows = [json.loads(line) for line in (root / "rows.jsonl").read_text().splitlines()]
    groups = {}
    controls = {"healthy", "non_insect"}
    for ref, row in zip(references, rows, strict=True):
        if any(ref[k] != row[k] for k in ("crop", "model")):
            raise ValueError("Crop or export mismatch")
        prediction = row.get("damage_type", "uncertain")
        if row["status"] != ("uncertain" if prediction == "uncertain" else "completed"):
            raise ValueError("Invalid decision")
        groups.setdefault((ref["source"], ref["crop"]), []).append((ref, row, prediction))
    for key, cases in groups.items():
        labels = [(ref["label"], p) for ref, _, p in cases]
        errors = [abs(r["confidence"] - ref["score"]) for ref, r, _ in cases if "confidence" in r]
        print(*key, dict(n=len(cases), completed=sum(p != "uncertain" for _, p in labels),
                         correct=sum(y == p for y, p in labels),
                         hits=sum(y == p and y not in controls for y, p in labels),
                         damage=sum(y not in controls for y, _ in labels),
                         alerts=sum(y in controls and p not in controls | {"uncertain"} for y, p in labels),
                         changed=sum(ref["decision"] != p for ref, _, p in cases),
                         max_delta=round(max(errors), 6), first_ms=cases[0][1]["ms"],
                         median_rest_ms=median(row["ms"] for _, row, _ in cases[1:]),
                         max_pss_kib=max(row["pss_kib"] for _, row, _ in cases)))


if __name__ == "__main__":
    summarize(Path("artifacts/hardware"))
