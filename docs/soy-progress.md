# Soybean pilot, December 15

Recovered the completed eight-epoch EfficientNet-B0 run in `artifacts/soybean-eb38ffc51483`. Validation selected epoch 2 (14/14). No retraining. Source, rights and review limitations are documented in [secondary.md](secondary.md). For the second panel, additional MH-SoyaHealthVision leaf samples were reviewed separately. The same 46 training and 14 validation examples remain. The original 16 test records were excluded. New index windows are disjoint from those records and exclude near-duplicates against the original review panel. They are interleaved with the first collection, so field and acquisition independence remain unknown.

Restore the exact pinned subset with `python -m ml.restore_soy` in .venv. Only for reproducing the wider review, run `python -m ml.soy_fresh`, `python -m ml.review_panel fresh` and `python -m ml.pin_fresh` with the original soybean panel on disk. For a clean training environment use `python -m ml.secondary soybean --fresh`.

The unscaled checkpoint matched 41/43 labels including 17/19 reviewed damage cases. Only one damage case and 13 controls passed both confidence and similarity filters. The candidate failed the deployment coverage gate. See [test report](metrics/soy_fresh_test.json). Next evaluate bounded validation temperature scaling without changing either threshold.

## Validation calibration after bab3c4e

Use `python -m ml.secondary soybean --fresh --calibrate` to load the original local checkpoint and select a scalar temperature by minimum validation negative log likelihood. The seven candidate temperatures span 0.5 through 2 to limit sharpening on a small, perfectly classified validation panel. Scaling the final linear layer preserves the top label and requires no inference API change. The confidence threshold stays at 0.70 and minimum cosine similarity at 0.64421 (rounded).

Validation selected the lower bound 0.5, reducing validation loss from 0.498 to 0.276. On the same 43 examples used to diagnose low coverage, test loss fell from 0.454 to 0.223. The [offline result](metrics/soy_calibrated_test.json) includes 33 correct accepted cases and 10 abstentions. Of 19 reviewed chewing cases, 13 were accepted correctly. No accepted pest alerts on the 24 controls. The non-insect test controls cover rust only. This retrospective test is exploratory. It does not establish calibrated field probabilities, robustness to other diseases, or species identification.

Install once with `python -m ml.secondary soybean --fresh --calibrate --deploy`. This checks deployment gates, validates the checkpoint hash and refuses to overwrite an existing deployment. Restart FastAPI to refresh models. Next obtain an independent field-separated panel with chewing, healthy and diverse non-insect injury examples, recording insect visibility and provenance.

Verified all 19 test chewing photos at 224 by 224. They show leaf tissue loss with no obvious insect subject at model resolution. Tiny organisms cannot be ruled out. The model may also respond to yellowing, framing and background. Nine Python tests passed including the approved-manifest and scaling regression checks. Local deployment SHA-256 matched the calibrated report.

## December 27 lighting and orientation sensitivity

Run python -m ml.soy_robustness in the existing virtual environment. The [validation results](metrics/soy-robustness.json) use 14 reviewed originals, including five chewing, five healthy and four non-insect examples. Ten originals were accepted correctly. Brightness multiplied by 1.25 reduced that to eight with two changed decisions. Multiplying brightness or contrast by 0.75 separately and horizontal mirroring each left decisions unchanged. Every variant produced three chewing alerts and no false pest alert. The photographs are repeated observations. Independent camera and background tests remain necessary. No test-set tuning or replacement.

## December 30 | Prospective external check before scoring

Preserve the deployed EfficientNet-B0 and all its decision cutoffs. Try
one fresh linear head on the same 46 approved MH training rows, with
balanced cross-entropy and deterministic extra training views. Keep the
original frozen encoder, original training centroids, similarity floor,
temperature 0.5 and 0.70 confidence requirement. Stop and select only by
loss on the same 14 validation rows. Use the existing 43 test cases for
regression only. Keep external photographs completely outside fitting,
calibration and candidate selection.

Audit the independent [Brazil collection](https://data.mendeley.com/datasets/bycbh73438/1)
and [India disease controls](https://data.mendeley.com/datasets/bshkvgbzpt/1).
Use a single representative per inferred rotation family, remove ambiguous
or indistinct damage and obvious insect subjects before inference. Treat
beetle damage separately as a competing insect challenge. The pooled test
confounds disease with source. Require improvement beyond 13/19 on MH
and better accepted damage recall than baseline externally, with both
panels passing the existing F1, accepted accuracy, coverage and zero
control alert gates. No reduction in correct accepted controls. Do not
replace a working checkpoint based only on the familiar panel.
