# Soybean pilot, December 15

Recovered the completed eight-epoch EfficientNet-B0 run in `artifacts/soybean-eb38ffc51483`. Validation selected epoch 2 (14/14). No retraining. Source, rights and review limitations are documented in [secondary.md](secondary.md). For the second panel, additional MH-SoyaHealthVision leaf samples were reviewed separately. The same 46 training and 14 validation examples remain. The original 16 test records were excluded. New index windows are disjoint from those records and exclude near-duplicates against the original review panel. They are interleaved with the first collection, so field and acquisition independence remain unknown.

Restore the exact pinned subset with `python -m ml.restore_soy` in .venv. Only for reproducing the wider review, run `python -m ml.soy_fresh`, `python -m ml.review_panel fresh` and `python -m ml.pin_fresh` with the original soybean panel on disk. For a clean training environment use `python -m ml.secondary soybean --fresh`.

The unscaled checkpoint matched 41/43 labels including 17/19 reviewed damage cases. Only one damage case and 13 controls passed both confidence and similarity filters. The candidate failed the deployment coverage gate. See [test report](metrics/soy_fresh_test.json). Next evaluate bounded validation temperature scaling without changing either threshold.
