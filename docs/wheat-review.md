# Wheat follow-up and separate tomato feasibility review

15 December 2026. Keep wheat as one of the four targets. Its API must continue to report unavailability until a model qualifies. The [earlier mixed-host review](secondary.md) still applies.

## New wheat leads

* [GranoScan, Table 1 and data availability](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2024.1298791/full) reports 910 original wheat leaf images across healthy and cereal leaf beetle damage, with bounding boxes. The expanded set of 11,027 includes augmented variants. The [linked release](https://doi.org/10.5281/zenodo.7598372) covers weeds. I could not verify an open release of the beetle images or rights to their multiple underlying sources. This is the most useful lead if authors can supply originals with reuse terms, disease controls and field/session identifiers.
* [Zenkl et al., annotation protocol and data availability](https://www.research-collection.ethz.ch/server/api/core/bitstreams/adfd0f5d-78eb-4ac3-9c2a-7e1c923a59e3/content) includes wheat leaf polygons for generic insect damage, necrosis and disease signs. Those masks alone cannot identify the probable insect. The [software repository](https://github.com/RadekZenkl/leaf-toolkit) gives a software licence. I could not establish separate image permissions or causal insect labels. Reconsider for a localization benchmark if rights and grouping are verified.
* [Winter wheat aphid study](https://www.mdpi.com/2072-4292/17/5/929) uses hyperspectral canopy reflectance. Those inputs cannot establish damage-only performance from phone RGB photographs.

No wheat training or inference claim follows from these publications.

## Separate tomato investigation

[Pellenz, Zimmermann, Britto Jr. and Costa, TLID/PTLID v2](https://data.mendeley.com/datasets/kt64b2kh89/2), CC BY 4.0, describes 15,260 greenhouse tomato images. The [authors' study](https://www.din.uem.br/yandre/SMC_2024.pdf) describes agronomic review. Use only the full TLID leaf images for initial screening. PTLID tiles derive from the same photos. Exclude both mixed disease/miner categories and whitefly from this first comparison. The proposed positive label is suspected leaf-miner damage, without species attribution.

### Local checks

The 2024 study reports 15,256 images cut from branch photos across three properties. The 2025 v2 catalogue reports four more images. Use version-specific counts and keep all leaves cut from one branch photo together. Request the source photo, property and collection visit for each image ID. Hold out entire properties if each class has enough coverage.

The [v2 folder index](https://data.mendeley.com/public-api/datasets/kt64b2kh89/folders/2) lists TLID separately. Under that folder, 1-Miner.zip matched published SHA-256 b5912ac65e4851f7c566ad6086b730e959ad8abf60aeccb774441b960fdc5a34. All 2,255 JPEGs decoded with ZIP CRC verification. One repeated RGB pixel digest appeared under distinct filenames. Two images had widths of 239 and 190 pixels. The rest were 256 by 256.

Sample rule for each archive: sort JPEG paths and inspect zero-based positions floor(j × count / 24) for j from 0 to 23. Several miner thumbnails showed clear winding trails without an obvious insect. Other positives were ambiguous at thumbnail size. The photos show isolated leaves on plain grey backgrounds, which differ from in-field phone images.

Keep local review material under ignored datasets/tlid-review. Before any training, review originals for visible insects and confounders, remove duplicates across categories, and recover independent capture groups. Numeric image IDs alone do not establish different plants or sessions. Reserve field phone photographs from independent plants for testing. No model was trained or added for tomato.

### Controls and grouping audit

All four archives matched the publisher's SHA-256 values. The 96 sampled thumbnails show generally similar backgrounds, but some disease photos have different backgrounds or unclear symptoms. Screening must include disease controls without visible mining and avoid learning background differences.

| TLID archive | CRC-checked and decoded | Prior identical RGB digest | Outside 256 × 256 |
| --- | ---: | ---: | ---: |
| 0-Healthy.zip | 2,688 | 2 | 1 |
| 1-Miner.zip | 2,255 | 1 | 2 |
| 2-BacterialSpot.zip | 2,395 | 10 | 4 |
| 3-PowderyMildew.zip | 2,181 | 54 | 5 |

In archive order above, hash the decoded RGB bytes with SHA-256 and count every occurrence after the first. Of 9,519 records, 9,452 pixel digests were distinct. Four mildew records matched digests already seen under bacterial spot. Quarantine both sides of any label conflict before selecting controls. This check does not detect near duplicates.

Sampling every 25th sorted path from index zero, only 77 of 383 images had a nonempty EXIF DateTimeOriginal field. This included 40/108 healthy, 16/91 miner, 1/96 bacterial spot and 20/88 mildew. Timestamps alone cannot establish branch identity or site. These files cannot support a verified field split yet.

## Deployment follow-up

A targeted search for cereal leaf beetle feeding injury again found [GranoScan](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2024.1298791/full). The image examples in the paper do not resolve the missing original damage collection and reuse rights. Two additional resources address different labels. [Wheat Fungi Diseases](https://wfd.sysbio.ru/) describes healthy and fungal classes, potentially useful as controls after licence and grouping review. [Wheat Coccinellid](https://huggingface.co/datasets/Project-AgML/Wheat_Coccinellid_detection) labels visible ladybugs. Neither establishes insect feeding damage with verified cause. No new training or crop change. The next useful evidence would be permissioned original injury photos with plant or session IDs and matched controls.

## December 16 delivery review

### December 26 follow-up

The public [GranoScan paper](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2024.1298791/full) still does not establish a usable grouped damage-only collection for this project. [TLID v2](https://data.mendeley.com/datasets/kt64b2kh89/2) was audited again using python -m ml.tomato_manifest. All four original archive digests matched. Of 9,519 images, 8 belonged to cross-label pixel clusters, 126 to other exact duplicate groups, and 4,367 additional images triggered a 64-bit difference hash review at distance four or less. A flag is a candidate for inspection. Image similarity alone cannot establish that photos are duplicates. The other 5,018 still require verified labels and capture groups. The local CSV preserves membership and marks every row ineligible. No training or threshold changes.

An alternative [BRACOL coffee collection](https://data.mendeley.com/datasets/yy2k5y8mxg/1) lists expert-assisted labels, healthy and disease controls and leaf miner injury under CC BY 4.0. Whole leaves may have multiple stresses. Symptom crops must remain grouped with the original leaf. Both public archive endpoints returned HTTP 403 in this session, so no coffee image or split was approved.

The final search found no downloadable GranoScan beetle injury panel with verified reuse rights. [EasyAphid](https://www.sciencedirect.com/science/article/abs/pii/S0168169926003613) concerns visible aphid counts. Neither established reusable pest-absent wheat injury originals with verified causal labels, controls and group provenance. Keep wheat unavailable. Tomato leaf miner remains a proposal pending approval and the quality checks above.

## December 30 | Eligibility review

The [GranoScan article](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2024.1298791/full)
describes beetle damage, but this review could not verify a reusable release
of the original injury images with source and session groups. Keep wheat unavailable.
The strongest alternative is still [TLID v2](https://data.mendeley.com/datasets/kt64b2kh89/2)
because it includes leaf miner, healthy and disease classes. Its cross-label
conflicts and missing capture groups remain unresolved. [Tomato Leaf Damage
Progression](https://data.mendeley.com/datasets/s96sc8sh6y/1) mixes real,
cropped and synthetic samples and lists no healthy class. Treat descendants
as one group with their originals. No verified lineage split was established.
[BRACOL](https://data.mendeley.com/datasets/yy2k5y8mxg/1) also needs a
review of multiple stresses per leaf and separation by source.

For soybean, [INSECT12C](https://github.com/EvertonTetila/INSECT12C-Dataset)
annotates insects, while [Mignoni](https://data.mendeley.com/datasets/bycbh73438/1)
still lacks matched disease controls. Neither comparison justifies retuning
the deployed checkpoint. Obtain consented site, plant and session identifiers,
injury confirmation by a reviewer and insect visibility flags before splitting.
Keep newly acquired sites entirely outside calibration and training.

Run python -m ml.panel_audit from the activated environment. The [aggregate
audit](metrics/panel-audit.json) covers loose images, excluding archives.
There were 137 repeat pixel occurrences in the inventory. Among the three
deployed panels, no within-panel pairs matched exactly or fell within four
bits of the 64-bit horizontal difference hash. All reviewed file hashes and
group assignments passed. Index-derived groups cannot establish farm independence.
The audit detects neither every crop/rotation nor biological label errors.
Use only the reviewed CSVs. Do not train from folder names.
