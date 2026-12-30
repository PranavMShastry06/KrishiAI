# Krishi AI demonstration report

[Demo.10 submission guide and current verification limits](FINAL_ACCEPTANCE.md). The final candidate requires crop confirmation. See [Demo.10 Galaxy A55 results](A55_DEMO10.md) for the tested Field build.

**December 30 follow-up.** [Demo.9](DEMO9.md) adds local accounts and photo-first capture. A [four-way classifier](CROP_ROUTING.md) scored 202/202 on familiar images but 21/94 on separately sourced community observations. It was excluded. See localized test results and user instructions in the follow-up.

## Abstract and problem

A farmer may find damaged leaves or shoots after the insect has gone. Krishi AI explores whether a phone photo of the symptom can suggest a plausible insect group and identify situations where a specialist should inspect the plant. The Android app uses local ONNX models or an optional private CPU server. It supports English, Kannada, Hindi, Telugu, Tamil and Malayalam. The prototype covers selected damage patterns in four crops. Tea requires a single leaf photographed on white paper.

## Objectives and implementation

The distinguishing objective is to work without requiring a visible insect. Classify the symptom first, include healthy and non-insect examples, abstain on weak evidence, and make the result understandable through localized text, audio and a visual overlay. The system offers inspection guidance and monitoring, with no chemical prescription or confirmed species diagnosis.

Flutter and Dart handle camera and gallery input, history, voice commands, speech output and sharing. Kotlin handles the Android document picker. FastAPI validates multipart input, Pillow normalizes the image and PyTorch with torchvision computes scores and Grad-CAM. SQLAlchemy stores metadata in SQLite. See the [architecture](architecture.md) for data flows, third-party services and retention.

## Literature and system comparison

The original laptop workflow supplied overlays and shared history but required a reachable host. The proposed dual-mode application keeps local reports in private folders and offers a separate server workflow when gradient explanations are needed. This separation lets users decide whether to transmit an image.

[Tan and Le](https://arxiv.org/abs/1905.11946) studied joint scaling of network width, depth and resolution. EfficientNet-B0 supplies the maize and soybean feature extractors. [Howard and colleagues](https://arxiv.org/abs/1905.02244) investigated designs for mobile processors. MobileNetV3 Small is the rice backbone. Neither publication supplies evidence of field performance on these crops.

[Guo and colleagues](https://arxiv.org/abs/1706.04599) evaluated temperature scaling. Here the soybean temperature was selected using validation loss. [Selvaraju and colleagues](https://arxiv.org/abs/1610.02391) introduced Grad-CAM. The server uses class gradients for visual explanation. A bright region does not establish insect presence.

## Hardware and software

Initial training used Windows. Final verification used a MacBook Air M5 with 16 GB unified memory, Python 3.11 and CPU inference. The Android build uses Flutter, Kotlin, Java, Android SDK tools and ONNX Runtime 1.32.0. API 24 is the minimum target. Device memory and latency must still be measured. The [implementation guide](offline.md) details preprocessing, persistence and the acceptance protocol.

## Evidence and methodology

The [maize review](review.md), [rice review](rice-progress.md) and [soybean review](secondary.md) link source attributions and CC BY 4.0 terms. Only pinned originals with reviewed labels, disease and healthy controls, and disjoint group assignments were used. Hash checks, filename or index blocks and visual inspection reduce duplication. They cannot establish independent plants, collection sessions or farms.

Frozen ImageNet features feed a trained classifier. Training uses augmented views of training rows. Validation determines checkpoint selection. Minimum confidence and cosine similarity to training centroids govern acceptance. Low contrast and undersized images can also be rejected. [Maize](maize.md) and rice scores are uncalibrated. [Soybean](soy-progress.md) uses a validation-selected temperature of 0.5 and was reassessed on the previously examined second panel. None of these scores estimates field risk.

| Crop and possible cause | Raw label matches | Raw macro F1 | Correct accepted | Deferred | Accepted correct damage alerts |
|---|---:|---:|---:|---:|---:|
| Rice, stem borer | 33/34 | 0.9721 | 31 | 3 | 13/14 |
| Maize, fall armyworm | 40/40 | 1.0000 | 35 | 5 | 14/14 |
| Soybean, caterpillar or semilooper | 41/43 | 0.9558 | 33 | 10 | 13/19 |
| Tea, possible tea mosquito bug | 84/85 | 0.9894 | 62 | 22 | 13/22 |

Raw results use the classifier before rejection. [HTTP replay](metrics/http.json) exercised all 202 reviewed test rows through the deployed server. The test harness resized 47 large originals to approximate mobile uploads. Of 162 accepted labels, 161 matched and all 162 overlays decoded. The 53 damage alerts among 69 screened damage examples measure coverage on this selected subset. There were no accepted pest alerts on the 133 controls. These small, source-specific tests cannot establish independent field accuracy. Scores can reflect background, framing or collection differences. Grad-CAM shows model focus and cannot establish cause or affected area.

[Wheat investigation](wheat-review.md) found unresolved provenance, insect visibility or missing causal labels. Separate tomato review found conflicting pixel-identical labels and insufficient grouping. Neither crop has a deployment. Future work needs verified sites, branch or plant identities, hard negatives, diverse disease controls and new unseen field images with insect visibility recorded.

### Tea transfer and limits

The [tea study](TEA.md) uses a screened paper protocol. Training on teaLeafBD alone produced two false pest alerts on an Assam panel. After adding separate Assam families including blister blight, validation favored MobileNetV3 Small. The new grouped test had one accepted healthy leaf mislabeled as non-insect damage. The independent field test failed with zero coverage on 81 cases. A green mirid challenge confirmed that the symptom cannot identify a species.

### Independent soybean comparison

On an additional [65-image challenge](soy-progress.md) from Brazil and India,
the deployed checkpoint produced no correct accepted alert on 22 caterpillar
images. Eight of ten accepted labels were wrong. A trial trained with more
views improved the familiar 13/19 to 16/19, but its control errors disqualified
it. Both failed independent testing. Soybean remains a classroom demonstration.
Inspect plants directly even when a scan appears healthy.

## Architecture comparison and rejection

On the same maize validation set MobileNetV3 Small matched 28/30 and
EfficientNet-B0 matched 29/30. The [maize comparison](maize.md) records
the size and latency cost. Rice uses the smaller MobileNet.
Soybean MobileNet accepted two of six damage cases on the early panel.
On the larger panel EfficientNet accepted one of 19 before temperature
scaling and 13 of 19 afterward. Those different panels do not support a
direct architecture ranking. Validation NLL dropped from 0.498 to 0.276 at
temperature 0.5. The test had already been examined. Prospective
calibration remains unverified.

In [evaluation charts](evaluation.html), F1 includes rejected cases as
missed positives in the true class. The score threshold is 0.70 for the original crops and 0.923087 for tea.
The Java replay found 12 failures at the similarity gate and 28
at the score gate. All samples are from downloaded sources or documented
technical controls. The team makes no personal field collection claim.

## Reproduction and demonstration

Follow [setup and training](demo.md) from the repository root. The private APK embeds four graphs. Server mode needs a separate set of checkpoints. Use the existing installed artifacts when present. Keep the API on loopback with one worker. It has no authentication, shares history between users and attempts managed file cleanup after row deletion. Use only non-sensitive images. Keep the debug APK private. Public deployment would require authentication, upload limits before multipart buffering, retention controls, separate users and release signing.

1. Show /health and /models and verify four loaded crops.
2. Choose a language and scan a reviewed maize example from the gallery. The local example used in the test is datasets/raw/maize/3myfctrgk3/Maize dataset/Fall_Armyworm/Fall_Armyworm_433.JPG. The tester must have permission to copy it to a device.
3. Read the symptom, possible cause, score and inspection advice. Open Grad-CAM. Explain why a highlighted area does not prove pest identity.
4. Read aloud, save and reopen the same ID in history. Use blank.jpg for an uncertain result. Compare a credited tea case with the independent field results.
5. With permission and connectivity, request weather and shop lookup. Verify a supplier independently. If the provider fails, demonstrate the external Maps action and explain that search results do not establish licence status.

See [the verification log](progress.md) for tested paths and unresolved hardware checks. No field visit or independent agronomic trial is claimed.

## Verification boundaries

| Check | Result |
|---|---|
| Backend | 36 Python tests passed including deployment simulations. Coverage includes malformed or oversized input, unsupported crop, failure cleanup, SQLite reopen, registry isolation and calibration logic. |
| Flutter navigation | Six language flows passed. |
| Failure paths | Five tests passed. Compact screens with denied location or voice permission, stalled HTTP and HTTP 503. |
| Platform integration | Three simulated tests passed for voice command routing, supplier directions and map search during an outage. |
| Live Flutter and FastAPI | Twenty-one tests passed. Maize, tea and soybean in six languages, rice, blank image, invalid upload. Positive cases verify advice, score, history and payloads for speech output, saving and sharing. Camera or gallery selection and platform delivery are mocked. |
| Providers | Open-Meteo returned seven days for the sample coordinate. Overpass returned eight entries. No real shop or licence was verified. |
| Hardware | [Demo.8 on a Galaxy A55](HARDWARE_VERIFICATION.md) matched the 202 desktop decisions. One device cannot establish field accuracy or universal compatibility. |

The ordinary Flutter suite skips live cases when no private server or fixtures are supplied. Run python -m ml.flutter_check separately as described in the [demo](demo.md). It selects successful rice, tea and soybean fixtures for interface checks. Use the complete HTTP replay for model evidence. The APK uses the debug signing identity. Do not distribute it as a store build.
