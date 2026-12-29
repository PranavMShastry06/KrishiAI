# Gallery for a private demonstration

Keep the sample directory together with its credits. Try tea-tea_mosquito_bug-1.jpg and tea-healthy_leaves-1.jpg with Tea. The blank control should be uncertain with maize and tea.

## How the files were selected

From the repository root with the reviewed source files and installed local deployments, use the existing Python environment.

```powershell
.\.venv\Scripts\python.exe -m ml.demo_samples
```

The command creates artifacts/demo7-samples. Existing output is preserved. To repeat the run, append `--folder demo-samples-replay` with a new name. No downloads or model fitting are involved.

The selection rule was fixed before inference. Within each crop and source folder, sort test rows by ascending original SHA-256 and take the first two. Thirteen earlier folders provide 26 photos. Six Assam source labels add 12 more. Rice covers dead heart, white head, both healthy sources, bacterial blight and brown spot. Maize covers chewing, healthy, gray spot and leaf blight. Soybean covers chewing, healthy and rust. The gray control is generated separately.

Manifest hashes bind the selection to the reviewed panels. The script checks every original digest and group partition in each panel. It excludes all training and validation hashes, including the earlier soybean pilot, and checks the exported hashes against that exclusion set. The model code selects similarity cutoffs on validation and uses 0.70 for the earlier crops and 0.923087 for tea. Soybean temperature was fitted on validation. Test photos were evaluated previously, including to review deployment readiness. These samples are held out from fitting and threshold calibration. File and index separation cannot prove independence of fields, plants or sessions. Do not present the gallery as a fresh field trial.

## Attribution and use

All 38 photos are derivatives under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The script applies EXIF orientation and exports JPEGs capped at 1600 pixels on the longer side with quality 92. Each record in index.csv includes the source path, title or author credit, source URL, licence, original and exported SHA-256, group, expected label, model version and observed output. Keep the CSV and the generated README.md with copies of the images.

- [Faruk Ahmed, MLD v1](https://data.mendeley.com/datasets/3myfctrgk3/1) for maize.
- [Chonchal Khan and Md Assaduzzaman v1](https://data.mendeley.com/datasets/hnfjs42d5g/1) for rice symptoms and one healthy source.
- [Sadia Afrin Rimi and Md Jalal Uddin Chowdhury, RiceLeafBD v1](https://data.mendeley.com/datasets/kx9rx8p2mz/1) for rice disease and additional healthy controls.
- [Shinde and Attar, MH-SoyaHealthVision v1](https://data.mendeley.com/datasets/hkbgh5s3b7/1) via the [AgML leaf mirror](https://huggingface.co/datasets/Project-AgML/MH_SoyaHealthVision_disease_classification_leaf) for soybean.

## Replay

Each output file goes through a real multipart scan on an isolated loopback FastAPI server with temporary history. The generated table shows every outcome, including abstentions and mismatches. Report model scores as experimental scores. Phone recompression may change borderline results. For the full 202-photo evaluation see [HTTP metrics](metrics/http.json).
Tea images are JPEG derivatives of [Megha Gupta, CS-D Assam](https://data.mendeley.com/datasets/94fzcdz8gz/1), CC BY 4.0, via Project-AgML. Keep the index with every copy.

### Local result, December 30

| Crop | Test photos | Correct accepted | Uncertain | Correct damage alerts |
|---|---:|---:|---:|---:|
| Maize | 8 | 5 | 3 | 2/2 |
| Rice | 12 | 10 | 2 | 4/4 |
| Soybean | 6 | 4 | 2 | 1/2 |
| Tea | 12 | 6 | 5 | 2/2 |

Of 38 photos, 25 were accepted correctly and 12 were deferred. Tea had one additional accepted mistake, tea-healthy_leaves-2.jpg was labeled non-insect. The two gray tests are separate.

For a short rehearsal, use maize-fall_armyworm-1, rice-dead_heart-1, rice-white_head-1 and soybean-chewing-1 for positive examples. Compare soybean-chewing-2 to show an abstention on the same expected symptom. Try rice-healthy_control-1 and rice-blight-1 for controls.
