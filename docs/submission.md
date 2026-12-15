# Krishi AI demonstration report

## Abstract and problem

A farmer may find damaged leaves or shoots after the insect has gone. Krishi AI explores whether a phone photo of the symptom can suggest a plausible insect group and identify situations where a specialist should inspect the plant. The Android app connects to a private CPU server. It supports English, Kannada, Hindi, Telugu, Tamil and Malayalam. The prototype covers selected damage patterns in three crops. Wheat remains selectable with an explicit unavailable result.

## Objectives and implementation

The distinguishing objective is to work without requiring a visible insect. Classify the symptom first, include healthy and non-insect examples, abstain on weak evidence, and make the result understandable through localized text, audio and a visual overlay. The system offers inspection guidance and monitoring, with no chemical prescription or confirmed species diagnosis.

Flutter and Dart handle camera and gallery input, history, voice commands, speech output and sharing. Kotlin handles the Android document picker. FastAPI validates multipart input, Pillow normalizes the image and PyTorch with torchvision computes scores and Grad-CAM. SQLAlchemy stores metadata in SQLite. See the [architecture](architecture.md) for data flows, third-party services and retention.

## Evidence and methodology

The [maize review](review.md), [rice review](rice-progress.md) and [soybean review](secondary.md) link source attributions and CC BY 4.0 terms. Only pinned originals with reviewed labels, disease and healthy controls, and disjoint group assignments were used. Hash checks, filename or index blocks and visual inspection reduce duplication. They cannot establish independent plants, collection sessions or farms.

Frozen ImageNet features feed a trained classifier. Training uses augmented views of training rows. Validation determines checkpoint selection. Minimum confidence and cosine similarity to training centroids govern acceptance. Low contrast and undersized images can also be rejected. [Maize](maize.md) and rice scores are uncalibrated. [Soybean](soy-progress.md) uses a validation-selected temperature of 0.5 and was reassessed on the previously examined second panel. None of these scores estimates field risk.

| Crop and possible cause | Raw label matches | Raw macro F1 | Correct accepted | Deferred | Accepted correct damage alerts |
|---|---:|---:|---:|---:|---:|
| Rice, stem borer | 33/34 | 0.9721 | 31 | 3 | 13/14 |
| Maize, fall armyworm | 40/40 | 1.0000 | 35 | 5 | 14/14 |
| Soybean, caterpillar or semilooper | 41/43 | 0.9558 | 33 | 10 | 13/19 |

Raw results use the classifier before rejection. [HTTP replay](metrics/http.json) exercised all 117 reviewed test rows through the deployed server. The test harness resized 47 large originals to approximate mobile uploads. All 99 accepted labels matched the screened labels and all 99 overlays decoded. The 40 damage alerts among 47 screened damage examples measure coverage on this selected subset. There were no accepted pest alerts on the 70 controls. These small, source-specific tests cannot establish independent field accuracy. Scores can reflect background, framing or collection differences. Grad-CAM shows model focus and cannot establish cause or affected area.

[Wheat investigation](wheat-review.md) found unresolved provenance, insect visibility or missing causal labels. Separate tomato review found conflicting pixel-identical labels and insufficient grouping. Neither crop has a deployment. Future work needs verified sites, branch or plant identities, hard negatives, diverse disease controls and new unseen field images with insect visibility recorded.

## Reproduction and demonstration

Follow [setup and training](demo.md) from the repository root. The development APK needs the server and local weights. Use the existing installed artifacts when present. Keep the API on loopback with one worker. It has no authentication, shares history between users and retains photos after row deletion. Use only non-sensitive images. Keep the debug APK private. Public deployment would require authentication, upload limits before multipart buffering, retention controls, separate users and release signing.

1. Show /health and /models and identify the missing wheat checkpoint.
2. Choose a language and scan a reviewed maize example from the gallery. The local example used in the test is datasets/raw/maize/3myfctrgk3/Maize dataset/Fall_Armyworm/Fall_Armyworm_433.JPG. The tester must have permission to copy it to a device.
3. Read the symptom, possible cause, score and inspection advice. Open Grad-CAM. Explain why a highlighted area does not prove pest identity.
4. Read aloud, save to Downloads, share and reopen the same ID in history. Show an uncertain result with a blank photo and unavailability with wheat.
5. With permission and connectivity, request weather and shop lookup. Verify a supplier independently. If the provider fails, demonstrate the external Maps action and explain that search results do not establish licence status.

See [the verification log](progress.md) for tested paths and unresolved hardware checks. No field visit or independent agronomic trial is claimed.

## Verification boundaries

| Check | Result |
|---|---|
| Backend | 11 tests passed. Coverage includes malformed or oversized input, unsupported crop, failure cleanup, SQLite reopen, registry isolation and calibration logic. |
| Flutter navigation | Six language flows passed. |
| Failure paths | Five tests passed. Compact screens with denied location or voice permission, stalled HTTP and HTTP 503. |
| Platform integration | Three simulated tests passed for voice command routing, supplier directions and map search during an outage. |
| Live Flutter and FastAPI | Eleven tests passed. Maize in six languages, rice, soybean, wheat, blank image, invalid upload. Positive cases verify advice, score, history and payloads for speech output, saving and sharing. Camera or gallery selection and platform delivery are mocked. |
| Providers | Open-Meteo returned a three-day response for a sample coordinate. Overpass timed out. No real shop or licence was verified. |
| Hardware | ADB returned no connected Android device. Camera, gallery, GPS, permissions, installed voices, document picker, external apps and phone network routing remain unverified on hardware. |

The ordinary Flutter suite skips live cases when no private server or fixtures are supplied. Run python -m ml.flutter_check separately as described in the [demo](demo.md). It selects successful rice and soybean fixtures for interface checks. Use the complete HTTP replay for model evidence. The APK uses the debug signing identity. Do not distribute it as a store build.
