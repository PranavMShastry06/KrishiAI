# Rice pilot, December 15, 2026

## Sources and screening

Both Mendeley Data sources list [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The publishers report expert verification. This project selected a subset, grouped symptoms, resized images and augmented training views only.

- [Chonchal Khan and Md Assaduzzaman, v1 (2025)](https://data.mendeley.com/datasets/hnfjs42d5g/1) supplied Bangladeshi field photos labeled healthy, dead heart and white head. Only the 2,096 originals were eligible. Both symptoms suggest a possible stem borer. Neither identifies a species.
- [Sadia Afrin Rimi and Md Jalal Uddin Chowdhury, RiceLeafBD v1 (2025)](https://data.mendeley.com/datasets/kx9rx8p2mz/1) supplied additional healthy controls and non-insect controls from bacterial leaf blight and brown spot. See also [Rimi et al. (2025)](https://arxiv.org/abs/2501.08912). The archive contained 422 blight files versus 417 in the description. Only 356 blight images had distinct decoded pixels.

Three thousand one hundred twenty-six files decoded without errors. After exact pixel deduplication, natural filename ordering, sampling, near-duplicate filtering and thumbnail screening, 167 reviewed originals remained. Each source folder contributes contiguous index blocks to train, validation and test with gaps between blocks. These 18 groups cannot establish independent fields or plants. Camera, growth stage, framing or collection source may correlate with the label. Additional same-field controls and independent Indian field tests remain necessary.

## Reproduction

From the repository root using the activated .venv, run the following for a fresh setup. Existing archives are checksum-verified and reused. The panel digest protects the recorded exclusions. Stop and review if the panel changes.

```powershell
python -m ml.rice_extract
python -m ml.review_panel rice
python -m ml.pin_rice
python -m ml.verify_rice
```

On recovery from 8916a3d, the offline verification command checked both archive hashes and byte-matched all 167 selected files to original ZIP members. Minimum pairwise difference hash distance was 12 bits. Group isolation passed. All 14 test symptom thumbnails were rechecked without obvious insect subjects. Thumbnail review cannot rule out tiny insects.

## Recovered model and direct CPU replay

Panel commit 56a6f9c. The completed MobileNetV3 Small run lives in ignored `artifacts/rice-9b2bb3273ed9`. For a new installation only, run `python -m ml.secondary rice` after verification to train or resume. Inspect the validation and test reports before `python -m ml.secondary rice --deploy`. Restart the API to load the local deployment. The recovered `artifacts/rice.pt` matched the [test report](metrics/rice_mobile_test.json) SHA-256. No retraining was needed.

The frozen backbone used 95 training images plus one augmented view each. Best epoch 5 of 11 reached [validation](metrics/rice_mobile_validation.json) macro F1 0.9303 on 38 photos. Recomputing from all 34 held-out originals without cached features reproduced the matrix and 33 correct labels before rejection, macro F1 0.9721. One healthy photo scored highest for white head but was rejected.

With minimum softmax 0.70 and minimum similarity 0.6902245, 31 of 34 were accepted, all correct. Accepted counts were 6/6 dead heart, 7/8 white head, 8/10 healthy and 10/10 disease controls. Thus 13/14 screened damage photos yielded correct alerts, with no accepted false alerts on these 20 controls. Softmax is uncalibrated. Next evaluate independent photos with verified field identities and hard negatives, particularly naturally pale panicles.
