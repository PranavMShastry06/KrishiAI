# Gallery for a private demonstration

Keep the sample folder together with its attribution files. Copy its images directory to an authorized Android phone for gallery selection. Each filename starts with the intended crop except blank.jpg, a technical control to try with both maize and wheat. A plain gray input cannot establish a wheat diagnosis.

## How the files were selected

From the repository root with the reviewed source files and installed local deployments, use the existing Python environment.

```powershell
.\.venv\Scripts\python.exe -m ml.demo_samples
```

The command creates artifacts/demo-samples. Existing output is preserved. To repeat the run, append `--folder demo-samples-replay` with a new name. No downloads or model fitting are involved.

The selection rule was fixed before inference. Within each crop and source folder, sort test rows by ascending original SHA-256 and take the first two. Thirteen source folders provide 26 photos. Rice covers dead heart, white head, both healthy sources, bacterial blight and brown spot. Maize covers chewing, healthy, gray spot and leaf blight. Soybean covers chewing, healthy and rust. The gray control is generated separately.

Manifest hashes bind the selection to the reviewed panels. The script checks every original digest and group partition in each panel. It excludes all training and validation hashes, including the earlier soybean pilot, and checks the exported hashes against that exclusion set. The model code selects similarity cutoffs on validation and uses a fixed 0.70 score threshold. Soybean temperature was fitted on validation. Test photos were evaluated previously, including to review deployment readiness. These samples are held out from fitting and threshold calibration. File and index separation cannot prove independence of fields, plants or sessions. Do not present the gallery as a fresh field trial.

## Attribution and use

All 26 photos are derivatives under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The script applies EXIF orientation and exports JPEGs capped at 1600 pixels on the longer side with quality 92. Each record in index.csv includes the source path, title or author credit, source URL, licence, original and exported SHA-256, group, expected label, model version and observed output. Keep the CSV and the generated README.md with copies of the images.

- [Faruk Ahmed, MLD v1](https://data.mendeley.com/datasets/3myfctrgk3/1) for maize.
- [Chonchal Khan and Md Assaduzzaman v1](https://data.mendeley.com/datasets/hnfjs42d5g/1) for rice symptoms and one healthy source.
- [Sadia Afrin Rimi and Md Jalal Uddin Chowdhury, RiceLeafBD v1](https://data.mendeley.com/datasets/kx9rx8p2mz/1) for rice disease and additional healthy controls.
- [Shinde and Attar, MH-SoyaHealthVision v1](https://data.mendeley.com/datasets/hkbgh5s3b7/1) via the [AgML leaf mirror](https://huggingface.co/datasets/Project-AgML/MH_SoyaHealthVision_disease_classification_leaf) for soybean.

## Replay

Each output file goes through a real multipart scan on an isolated loopback FastAPI server with temporary history. The generated table shows every outcome, including abstentions and mismatches. Report model scores as experimental scores. Phone recompression may change borderline results. For the full 117-photo evaluation see [HTTP metrics](metrics/http.json).
### Local result, December 15

| Crop | Test photos | Correct accepted | Uncertain | Correct damage alerts |
|---|---:|---:|---:|---:|
| Maize | 8 | 5 | 3 | 2/2 |
| Rice | 12 | 10 | 2 | 4/4 |
| Soybean | 6 | 4 | 2 | 1/2 |

All 19 accepted overlays decoded. Seven photos were uncertain. They were maize-gray_spot-2, maize-healthy-1, maize-leaf_blight-2, rice-healthy-1, rice-healthy-2, soybean-chewing-2 and soybean-rust-1. The two additional gray control checks returned uncertain for maize and unsupported for wheat. Neither is included in the 26-photo table.

For a short rehearsal, use maize-fall_armyworm-1, rice-dead_heart-1, rice-white_head-1 and soybean-chewing-1 for positive examples. Compare soybean-chewing-2 to show an abstention on the same expected symptom. Try rice-healthy_control-1 and rice-blight-1 for controls.
