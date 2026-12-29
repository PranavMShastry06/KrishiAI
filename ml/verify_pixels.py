"""Run Android's Java resizer against the source preprocessing on identical decoded RGB."""
import csv
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
from ml.model import tensor

HARNESS = """
import in.krishi.krishi_ai.Pixels;
import java.io.*;
class Check {
    public static void main(String[] args) throws IOException {
        DataInputStream in = new DataInputStream(new BufferedInputStream(System.in));
        DataOutputStream out = new DataOutputStream(new BufferedOutputStream(System.out));
        if (Pixels.usable(new int[4096],64,64)) throw new AssertionError("blank");
        while(true) {
            int w=in.readInt();
            if(w==0) break;
            int h=in.readInt();
            int[] rgb=new int[w*h];
            for(int i=0;i<rgb.length;i++) rgb[i]=in.readInt();
            if (Pixels.plainBacking(rgb,w,h)!=in.readBoolean()) throw new AssertionError("paper");
            for(float value:Pixels.tensor(rgb,w,h)) out.writeFloat(value);
        }
        out.flush();
    }
}
"""


def verify():
    gallery = Path("artifacts/demo7-samples")
    with (gallery/"index.csv").open(encoding="utf-8-sig") as stream:
        photos = sorted({gallery/"images"/row["file"] for row in csv.DictReader(stream)})
    assert len(photos) == 39
    from ml.pilot import crop_panel
    from ml.tea_photo import plain_backing
    photos.extend(Path(r["path"]) for r in crop_panel("tea") if r["split"]=="test")
    jdk = Path(os.getenv("JDK_HOME") or os.getenv("JAVA_HOME") or r"C:\Program Files\Android\Android Studio\jbr")/"bin"
    source = Path("mobile/android/app/src/main/java/in/krishi/krishi_ai/Pixels.java")
    with TemporaryDirectory() as folder:
        check = Path(folder)/"Check.java"
        check.write_text(HARNESS)
        subprocess.run([str(jdk/"javac") if jdk.exists() else "javac",
                        "-d",folder,source,check],check=True)
        with (Path(folder)/"inputs").open("w+b") as inputs:
            for path in photos:
                with Image.open(path) as photo:
                    rgb = np.asarray(photo.convert("RGB"),dtype=np.uint32)
                    inputs.write(np.array(photo.size,dtype=">i4").tobytes())
                    inputs.write(((rgb[:,:,0]<<16)|(rgb[:,:,1]<<8)|rgb[:,:,2]).astype(">u4").tobytes())
                    inputs.write(bytes([plain_backing(photo.convert("RGB"))]))
            inputs.write(bytes(4))
            inputs.seek(0)
            result = subprocess.check_output([str(jdk/"java") if jdk.exists() else "java",
                                              "-cp",folder,"Check"],stdin=inputs)
        outputs = np.frombuffer(result,dtype=">f4").reshape(len(photos),3,224,224)
        for path,actual in zip(photos,outputs):
            np.testing.assert_array_equal(actual,tensor(path).numpy(),err_msg=str(path))
        print("Exact normalized tensor matches:",len(photos))


if __name__ == "__main__":
    verify()
