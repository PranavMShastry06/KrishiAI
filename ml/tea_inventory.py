"""Publish aggregate counts only. Keep every individual flag and path private."""
from collections import Counter, defaultdict
import json
from ml.tea_audit import OUT, rows
from ml.tea_fetch import files, check

def inventory():
    results = {}
    all_sources = defaultdict(set)
    for source in "ABC":
        archives = []
        for path,item in files(source):
            check(path,item)
            archives.append(dict(bytes=item["size"],sha256=item["lfs"]["sha256"]))
        data = rows(source)
        valid = [r for r in data if "error" not in r]
        labels = defaultdict(set)
        for r in valid:
            labels[r["pixels"]].add(r["label"])
            all_sources[r["pixels"]].add(source)
        results[source] = dict(archives=archives,files=len(data),unreadable=len(data)-len(valid),
                               counts=Counter(r["label"] for r in valid),
                               repeated_files=len(valid)-len({r["sha256"] for r in valid}),
                               repeated_pixels=len(valid)-len(labels),
                               conflicting_groups=sum(len(v)>1 for v in labels.values()))
    results["shared_pixels_across_sources"] = sum(len(v)>1 for v in all_sources.values())
    counts = Counter()
    with (OUT/"ABC-pairs.jsonl").open("rb") as stream:
        # The audit writer emits ["source-id", "source-id", dHash, pHash].
        for line in stream:
            b,a = line[2:3],line.split(b'"',4)[3][:1]
            counts[(a+b).decode()] += 1
    results["screening_pairs"] = counts
    return results


if __name__=="__main__":
    result = inventory()
    (OUT/"inventory.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result["screening_pairs"],result["shared_pixels_across_sources"])
