# Additional crop review, December 15

## Wheat remains a target with no supported label

The [ISI2A2 catalog](https://khaos.uma.es/isidros-opendata/en_GB/dataset/wheat-disease) reports CC BY. The archive index contained 9,334 file records including metadata. Among these were 770 aphid, 95 stem fly, 669 mite, 886 healthy and 534 leaf blight entries in the main categories. Run python -m ml.wheat_review to inspect the ZIP index and twenty CRC-checked samples in ignored storage.

Five sampled aphid entries included a slide identifying oleander aphids on Mandevilla and multiple direct insect subjects. Three of five stem fly examples show insects or larvae prominently. Watermarked or mixed-host material needs individual provenance review. Mites are outside the target insect groups. Exclude these folders from training.

The initial search for wheat yellowing, fly dead hearts and armyworm feeding ended within 20 minutes. [CerealPestAID](https://huggingface.co/datasets/sheneman/CerealPestAID-dataset) has pest taxon labels including Russian wheat aphid and wheathead armyworm without the needed verified wheat symptom and insect-absence labels. [AgriDrone](https://huggingface.co/datasets/ashu010/agridrone-data) lists 300 wheat aphid files but its curation licence leaves upstream rights unresolved and damage-only coverage is unverified. [Oklahoma State Extension](https://extension.okstate.edu/e-pest-alerts/2025/armyworms-in-wheat) is a useful reference, not a verified reusable training collection. No credible independently grouped wheat damage/control corpus was established in this search. Keep the wheat selector and return unsupported.

## Soybean

[Maria Eloisa Mignoni, 2021, v1](https://data.mendeley.com/datasets/bycbh73438/1) CC BY 4.0. python -m ml.soy_review enumerated 3309 caterpillar, 2205 Diabrotica speciosa and 896 healthy metadata records, with 3308, 2205 and 831 distinct source hashes within classes. Six samples per folder downloaded and verified against publisher checksums. The full collection was not decoded. Canopy scale, rotations, cross-frame dependence and indistinct feeding damage preclude species-level use. No same-source disease control.

The [Shinde and Attar MH-SoyaHealthVision source](https://data.mendeley.com/datasets/hkbgh5s3b7/1) is CC BY 4.0. Use the [AgML leaf mirror](https://huggingface.co/datasets/Project-AgML/MH_SoyaHealthVision_disease_classification_leaf), separate from aerial data, to assess combined caterpillar/semilooper damage against healthy and leaf disease controls from Maharashtra. Never split this pest group into individual species based on feeding shape.
