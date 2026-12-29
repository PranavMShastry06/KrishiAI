"""Replay actual ONNX outputs through Android's Java gate on the host JDK."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import onnxruntime as ort
from ml.export_mobile import decision
from ml.model import image_tensor
from ml.offline_panel import picker
from ml.pilot import reviewed

HARNESS = """
import in.krishi.krishi_ai.Decision;
import java.util.Scanner;
class Verify {
    public static void main(String[] args) {
        Scanner input = new Scanner(System.in).useLocale(java.util.Locale.ROOT);
        while(input.hasNextInt()) {
            float[] scores = new float[input.nextInt()];
            for (int i=0; i<scores.length; i++) scores[i]=input.nextFloat();
            System.out.println(Decision.select(scores, input.nextFloat(),
                input.nextDouble(), input.nextDouble()));
        }
    }
}
"""


def verify():
    root = Path("artifacts/mobile")
    inputs, expected = [], []
    for crop in ("maize", "rice", "soybean"):
        name = "soybean_fresh" if crop == "soybean" else crop
        meta = json.loads((root / f"{crop}.json").read_text())
        session = ort.InferenceSession(str(root / f"{crop}.onnx"), providers=["CPUExecutionProvider"])
        for row in reviewed(Path(f"ml/{name}.csv")):
            if row["split"] != "test":
                continue
            image = image_tensor(picker(row["path"]))[None].numpy()
            output = session.run(None, {"image": image})
            best, similar, confident = decision(output, meta)
            expected.append(-1 if not similar else best if confident else -2)
            scores = output[0][0].tolist()
            fields = [len(scores), *scores, output[1].item(), meta["min_similarity"], meta["threshold"]]
            inputs.append(" ".join(map(str, fields)))

    with TemporaryDirectory() as folder:
        harness = Path(folder) / "Verify.java"
        harness.write_text(HARNESS)
        source = Path("mobile/android/app/src/main/java/in/krishi/krishi_ai/Decision.java")
        subprocess.run(["javac", "-d", folder, source, harness], check=True)
        output = subprocess.check_output(["java", "-cp", folder, "Verify"],
                                         text=True, input="\n".join(inputs))
    if list(map(int, output.split())) != expected or len(expected) != 117:
        raise ValueError("Android postprocessing disagreement or incomplete replay")
    print("Android Java decisions matched:", len(expected),
          "unfamiliar:", expected.count(-1), "low score:", expected.count(-2))


if __name__ == "__main__":
    verify()
