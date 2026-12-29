"""Recheck panel disjointness and validation before authorizing a local copy."""
import argparse
from pathlib import Path

from ml.tea_eval import SMALL, score
from ml.tea_mixed import DEV, TEST, PANEL, OUT
from ml.tea_train import digest, panel, passes

ROOT = OUT/(DEV[:12]+"-mixed")
WEIGHT = ROOT/(SMALL+".pt")


def verify():
    dev = panel(OUT/"mixed.csv",DEV)
    test = panel(OUT/"test.csv",TEST)
    if sorted(dev+test,key=lambda r:r["id"]) != sorted(panel(OUT/"panel.csv",PANEL),key=lambda r:r["id"]):
        raise ValueError("Panel mismatch")
    val = score(WEIGHT,[r for r in dev if r["split"]=="val"],SMALL+"-cpu",True)
    if not passes(val):
        raise ValueError("Failed validation")
    return score(WEIGHT,test,"grouped",True)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--deploy",action="store_true")
    args = parser.parse_args()
    report = verify()
    if not passes(report):
        raise SystemExit("Failed grouped test")
    if args.deploy:
        destination = Path("artifacts/tea.pt")
        if digest(WEIGHT)!=report["checkpoint"]:
            raise ValueError("Changed candidate")
        with destination.open("xb") as output:
            output.write(WEIGHT.read_bytes())
