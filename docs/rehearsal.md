# Krishi AI · Demonstration and viva

[Demo.10 submission guide and current verification limits](FINAL_ACCEPTANCE.md). The final candidate requires crop confirmation. See [Demo.10 Galaxy A55 results](A55_DEMO10.md) for the tested Field build.

## Demo.9 opening and additional viva questions

Show the language selector and use guest mode for shared examples. Take a photograph before choosing the crop. Show the optional score and explain why it cannot measure severity. Use the server section below only for a separate, explicit guest demonstration.

**Why exclude automatic routing?** Only 21 of 94 new supported photos routed correctly. Just 45 of 176 unsupported photos were rejected. Familiar images masked the failure.

**What happens after logout?** SQLite invalidates the token digest. The secure token is removed. Member files remain in their separate folder. Guest scans stay shared.

**Did you collect the evaluation photographs?** No. These are credited downloaded datasets and observations. See [routing methods](CROP_ROUTING.md).

## Ten-minute presentation with live demonstration

**0:00–1:00 | Open with a leaf.** Show a credited maize example. “Imagine finding this leaf after the feeding insect has left. Where would you look next? Our starting point is the damage that remains. We use a photograph to suggest a cause worth investigating. Several insects can produce similar symptoms, so we keep the recommendation provisional.” Ask the audience to identify the visible symptom before revealing the label.

**1:00–2:00 | Show the workflow.** Choose a language and open the crop list. Select tea. Explain why the screen requests one leaf on white paper. Return to maize.

**2:00–3:00 | Explain the evidence.** Show the gallery index. Trace one image to its source, licence and group. “We check for duplicates and separate related examples before evaluating. Index ranges help when session information is missing. They cannot establish that the farms are independent.” Point to a healthy control and a non-insect example.

**3:00–4:00 | Walk through the architecture.** Show the sequence diagram. “The Android app sends an image to a private FastAPI server. The server decodes it, corrects orientation and limits its dimensions. A CPU model produces a score for each label. The database stores a scan record so that we can revisit the result.” Identify where the photograph resides and why a working connection matters.

**4:00–5:00 | Run the scan.** Open a credited maize photo. Pause at the preview and inspect focus and framing. Submit it and read the actual response aloud. “A chewing pattern may suggest fall armyworm. When the evidence is weak, the app can request a better photograph.” If the result differs from the replay, show both results and keep the discrepancy visible.

**5:00–6:00 | Explain uncertainty.** Show a completed example with an overlay. “The brighter regions indicate areas that influenced this class score. They do not outline a confirmed insect. We also compare the image representation with reviewed examples. A clear-looking score alone may still fail that check.” Try a blank image and read the response.

**6:00–7:00 | Read the evaluation table.** “The API accepted 162 of 202 images. One healthy tea leaf was mistaken for non-insect damage. Of 69 injury examples, 53 received correct alerts.” Discuss the nine missed tea cases.

**7:00–8:00 | Show accessibility.** Change language and reopen a saved result. Demonstrate spoken output if the device has the required voice. “The same stored scan can be explained in another language. The user decides whether to save or share a report.” Use a demonstration record and cancel the share sheet.

**8:00–9:00 | Demonstrate service limits.** Show weather and the timestamp. Explain the location permission. Open nearby shops and show the external search option if the provider fails. “A map listing does not verify stock or a dealer licence.” If location is denied, demonstrate the error and return to history.

**9:00–10:00 | Close with evidence gaps.** “We need independent farms and capture sessions, stronger soybean coverage and field evidence for tea. Tomato has duplicate photographs with different labels. Wheat collections include photographs of visible insects and unrelated plants.” Return to the opening leaf. “Our contribution is to turn a visible symptom into a cautious inspection suggestion, with a way to decline uncertain cases.” Invite questions.

Open [the slides](presentation.html) in a browser. Use the arrow keys to move, Home or End to jump, and Print for a landscape PDF. Use [the diagrams](diagrams.md) for questions about the system. The slide viewer works offline. The walkthrough uses optional server mode for Grad-CAM. See [device mode](offline.md) for the separate local workflow.

## Before the timer starts

- Start the optional server with ./start_mac.sh or start.bat. Confirm that /health shows maize, rice, soybean and tea. Check versions at /models.
- Follow the [USB guide](demo.md) and open `http://127.0.0.1:8000/health` in the phone browser. Give the app permissions only as needed.
- Prepare the [attributed sample gallery](demo-samples.md). Have its `index.csv` available. Keep the same viewing order even if the app differs from the saved results.
- Keep the API and database private. Avoid showing personal photos or sharing reports with other people during the demonstration.
- If a phone is unavailable, use the deck, diagrams and recorded replay table. Say explicitly that the audience is seeing a recorded evaluation. Do not describe this as a live Android scan.

## Five-minute script

### 0:00–0:30 · A farmer's question

*Show the cover and problem slide.*

“A farmer may notice missing leaf tissue long after an insect has left. A camera cannot locate an insect that is absent. Could we still help the farmer decide what to inspect next? Krishi AI uses a picture of plant damage and the crop selected by the user to suggest one possible cause. It can also decline to make a suggestion.”

### 0:30–1:00 · Trace the request

*Show the architecture slide, then open the dashboard.*

“The phone normally runs the model locally. For this server demonstration, I switched to FastAPI on the laptop so that we can inspect a Grad-CAM overlay. The app renders the result in one of six languages. I will use our reviewed gallery so we can compare the live response with the saved test record. The samples were excluded from fitting and threshold calibration, but we have evaluated them before.”

### 1:00–1:45 · Scan a maize leaf

*Choose maize and open `maize-fall_armyworm-1.jpg`. Read the actual result. Open Grad-CAM only if offered.*

“Look at the missing leaf tissue. The reference label is chewing damage. On the saved replay the model accepted that pattern. The app maps chewing in this crop to possible fall armyworm because of the training source. Other insects can make similar holes. The displayed score measures the model's preference among its labels. The colored overlay indicates regions that contributed to the model response. It cannot measure infestation or establish the cause.”

### 1:45–2:30 · Compare a rice symptom and a control

*Scan `rice-dead_heart-1.jpg`, then `rice-blight-1.jpg`, both under rice. If pressed for time, show the second result in the sample index.*

“A withered central shoot is one of our rice symptom categories. It may warrant inspection for a stem borer. A diseased leaf can also look damaged. The second reference image is a blight control. The intended output is a broad non-insect category, without an insect alert. The farmer should inspect nearby plants and seek local expert advice before choosing a treatment.”

### 2:30–3:20 · Show why a result can be uncertain

*Scan `soybean-chewing-1.jpg` and `soybean-chewing-2.jpg` under soybean. Show both outcomes.*

“Both reference labels describe chewing. In our recorded replay, the first photo received a possible caterpillar or semilooper suggestion and the second was uncertain. A scan has to resemble the training examples and clear a score threshold. A rejected image may still contain damage. Retake it in daylight or ask an expert. If the phone produces a different outcome today, we will record that difference. Recompression can change borderline scores.”

### 3:20–4:00 · Follow the scan ID

*Reopen a completed scan from history. Demonstrate one of read-aloud, saving or the share sheet. Cancel sharing before sending. Point out the language selector.*

“SQLite keeps the scan ID and metadata, so we can revisit the same result. The phone can read a localized report aloud or save a text copy. These actions depend on Android services. Weather and nearby supplier search also depend on connectivity and location permission. Map results do not verify stock or licensing.”

### 4:00–4:30 · Show tea and a refusal to guess

*Choose tea and show tea-tea_mosquito_bug-1.jpg. Repeat with blank.jpg.*

“The leaf shows puncture-like injury. A possible cause is tea mosquito bug. Green mirid injury can resemble it. On a blank image the app asks us to retake the photo.”

### 4:30–5:00 · Close with evidence

*Show the damage evaluation and conclusion.*

“On the 202-image replay we saw 161 correct accepted labels, one accepted mistake and 40 deferrals. On the independent natural-background tea panel every photo was deferred. We need separate garden testing before field use.”

## Technical viva

### Problem and data

1. **What distinguishes this project from an insect detector?** It predicts visible plant symptoms even when no insect is an obvious subject. A crop-specific mapping then suggests a plausible pest group.
2. **Who determines the crop?** The user selects it. Choosing the wrong crop can invalidate the result because the system does not independently verify crop identity.
3. **Why avoid a species diagnosis?** Different insects and physical injuries can produce similar symptoms. The classifier learns source labels and may also rely on background cues.
4. **Which models are available?** Rice and tea use MobileNetV3 Small. Maize and soybean use EfficientNet-B0. Wheat remains unsupported.
5. **What are the positive classes?** Rice has dead heart and white head. Tea has puncture-like injury. Maize and soybean each have chewing. The same shape can map to a different possible cause for each crop.
6. **What are the controls?** Each deployed panel includes healthy examples and non-insect injury or disease examples. They let the evaluation count pest alerts on negatives.
7. **Where did the photographs come from?** They are published research data. See dataset_sources.md and TEA.md for the credits, studies, licences and mirrors.
8. **Why verify hashes?** SHA-256 detects changed or repeated files. Identical decoded pixels can still occur in different files, so pixel comparisons and perceptual review also matter.
9. **How were splits created?** The pilots use grouped ranges of filenames or source indices with separation gaps. The manifests record the split and group for each retained photo.
10. **Can these splits prove field independence?** No. Without reliable farm, plant and capture-session IDs, related photos may span different index ranges.
11. **Why is wheat missing?** Candidate records included mixed hosts and direct insect subjects. Other sources lacked verified damage causes, image reuse rights or adequate grouping. See [wheat review](wheat-review.md).
12. **Why keep tomato separate?** The reviewed archives showed cross-label pixel matches and incomplete capture-group information. Tomato has no approved substitution or deployment.

### Model design

13. **What is transfer learning here?** ImageNet-pretrained feature layers remain frozen while a classifier learns the crop-specific labels from cached embeddings.
14. **How is an image prepared?** The server corrects orientation, converts to RGB and stores a JPEG bounded by 1600 pixels. The model input is resized to 224 × 224 and normalized with ImageNet channel statistics.
15. **Why use augmentation?** A flipped or color-jittered training view adds variation. It does not create another independent plant. Validation and test examples stay outside augmentation for training.
16. **Which optimizer and loss are used?** AdamW fits the classifier with class-weighted cross-entropy. Inverse training counts give rarer classes greater relative weight.
17. **Why EfficientNet-B0 on maize?** It matched 29/30 validation labels with macro F1 0.9645. MobileNetV3 Small matched 28/30 with macro F1 0.9312. The gap exceeded the 0.02 selection tolerance.
18. **Which model was faster?** MobileNetV3 Small measured 42.44 ms median versus 104.91 ms for EfficientNet-B0 on the warm maize forward benchmark. These measurements exclude network, preprocessing and Grad-CAM.
19. **Did the two architectures compete on every crop?** No. The direct comparison applies to maize and tea validation panels. Different soybean test panels make a direct comparison there misleading.
20. **What is an embedding?** The model pools feature maps into a vector describing the image. The classifier uses that vector, and the rejection check compares it to learned class centers.
21. **How does similarity rejection work?** The server computes the maximum cosine similarity between the normalized embedding and training centroids. The maximum must meet a crop-specific validation cutoff.
22. **Is passing similarity enough?** No. The highest softmax score must reach the crop threshold, 0.923087 for tea or 0.70 for other crops. Even a high score cannot guarantee correct identification.
23. **How are poor photographs handled?** With an installed model, a side shorter than 64 pixels or grayscale standard deviation below 4 causes early abstention. Those heuristics cannot detect every unusable photograph.
24. **Why calibrate soybean?** The original EfficientNet scores accepted only one of 19 damage examples. Validation selected a temperature of 0.5, after which 13 of those 19 passed correctly.
25. **What changes under temperature scaling?** Dividing all logits by a positive temperature preserves their order. A temperature below one sharpens softmax probabilities. The saved head incorporates this scaling.
26. **Is the soybean gain independently verified?** No. The original 13/19 result used a previously examined panel. None of 22 independent Brazilian chewing examples produced a correct accepted alert.
27. **How does Grad-CAM work here?** The gradient of the selected logit with respect to final feature maps gives channel weights after spatial averaging. The weighted maps are summed, rectified, normalized and blended onto the photo.
28. **What can Grad-CAM establish?** It helps a reviewer inspect regions influencing the decision. It cannot localize an absent insect, measure the affected area or establish causation.

### Evaluation

29. **How is raw accuracy defined?** It is the number of matching top labels divided by the total before rejection. Rice matched 33/34, maize 40/40, soybean 41/43 and tea 84/85.
30. **What is macro F1?** Compute each class's harmonic mean of precision and recall, then average across classes with equal weight. This makes small classes visible in the aggregate.
31. **What is coverage?** The fraction receiving an accepted decision. Across the HTTP replay it was 162/202, approximately 80.2%. Forty cases were deferred.
32. **Why avoid claiming 100% field accuracy?** The accepted subset excluded uncertain cases and came from small screened collections. 161 of 162 accepted labels matched these records, but the performance of new field photographs is unknown.
33. **What was damage-only performance?** Correct accepted alerts were 13/14 rice, 14/14 maize, 13/19 soybean and 13/22 tea, totaling 53/69. The denominator includes abstentions.
34. **How was insect absence reviewed?** Maize used full images, rice and tea used thumbnails and soybean used 224 × 224 model views. No obvious insect subject was seen at those resolutions. Tiny organisms cannot be excluded.
35. **Why report negative controls separately?** The positive-only subset cannot measure false alarms. The 133 healthy and disease controls generated zero accepted pest alerts in the replay. The sample is too small to establish a zero field error rate.
36. **How were demonstration photos chosen?** The exporter orders eligible test rows by original digest within each source folder and selects the first two. It checks training and validation exclusions and preserves all outcomes, including abstentions.
37. **Does the gallery add 38 independent test images?** No. Its photographs are derived from existing test rows. The two flat-gray technical checks are separate from crop evaluation.

### Application and deployment

38. **What does the scan endpoint receive?** A multipart POST to `/scan/` with the photo, crop and language. The response includes a scan ID, status and applicable inference fields.
39. **What happens to invalid uploads?** The server checks supported crop and language, upload size and decoded image. It accepts JPEG, PNG and WebP within 10 MiB and 20 million pixels. Invalid requests do not create a successful report.
40. **What distinguishes uncertain from unsupported?** Uncertain means the installed model or photo checks did not support a decision. Unsupported means there is no loaded model for that known crop. An unknown crop string yields an input error.
41. **How does the app retrieve the overlay?** It uses `GET /history/{id}/explanation`. The server returns the saved file if available or an HTTP 404 if absent.
42. **Can it run without internet?** The private APK includes four ONNX graphs. Local scans run through the Android field channel. Field recorded zero app traffic during a connected 242-case native replay. Fully disconnected operation remains to be tested. Weather and maps need network access. Android speech availability depends on installed services.
43. **Why use USB reverse forwarding?** It forwards the phone's local port 8000 to the laptop's local port 8000 while keeping the demonstration API bound to loopback.
44. **Is the API safe for public hosting?** It lacks user authentication and history isolation. Keep it private. A public design needs access controls, resource limits, transport security and a retention policy.
45. **What is stored after a scan?** SQLite holds metadata and a path to the photo. Images and overlays live separately on disk. After deletion the API attempts to remove unshared managed files.
46. **How does localization work?** Generated Flutter resources map backend symptoms and possible pest names into English, Kannada, Hindi, Telugu, Tamil and Malayalam. Speech commands match localized menu labels.
47. **How is supplier search handled?** Overpass queries mapped farm suppliers within the selected 5, 15 or 30 km radius. Google Maps can open directions or a separate search. Users must independently check licensing and stock.
48. **What did the automated mobile tests verify?** Real HTTP scans exercised localized reports and history. Injected image selection and simulated platform calls checked speech, saving, sharing and map requests. Separately, a Galaxy A55 reproduced 202 panel and 40 overlapping gallery decisions from the desktop ONNX reference.
49. **What should change before a wider field trial?** Collect new field-separated images, verify competing causes and ambiguous cases, assess calibration and coverage per crop, and test multiple phones under unreliable connectivity.
50. **What is the most defensible conclusion?** The prototype can suggest a possible insect group from selected damage patterns and defer uncertain examples. It supports further field evaluation and expert review.

### Deployment, evidence and responsible use

51. **How would you demonstrate indirect inference without a phone?** Show the credited damage photo and its review label, run the isolated HTTP replay, then point to the matching symptom row and uncertain column in evaluation.html.
52. **Why can’t tea punctures confirm a species?** Green mirid injury can look similar. Ten of 29 such examples triggered tea mosquito bug suggestions offline. Blister blight also caused false alerts during the first trial.
53. **What is selective coverage?** The fraction of inputs receiving a completed decision. Here it is 162 divided by 202, or 80.2%.
54. **Why report recall alongside coverage?** A model can answer on easy healthy images and reject most injury cases. We separately count correct damage alerts among all reviewed damage examples.
55. **How many injury examples did the deployed system miss?** Sixteen of 69, comprising one rice, six soybean and nine tea abstentions.
56. **Can we promise zero false alarms?** No. Zero observed alerts on 133 controls still leaves sampling uncertainty and untested competing causes.
57. **What does an off-diagonal matrix entry mean?** A photo bearing the row label received a different column label. The extra uncertain column records deferred decisions separately.
58. **Why might macro F1 differ from accuracy?** Macro F1 averages per-class harmonic means equally. Accuracy gives every sample equal weight, favoring larger classes.
59. **How did you prevent augmentation leakage?** We used one upright image per inferred Assam family and verified the family by aligning rotations and a vertical flip. We separated index ranges and screened all split pairs.
60. **Why group images before augmentation?** An original and its transformations share scene details. Putting relatives into evaluation can reward memorisation.
61. **Can a hash establish field independence?** No. A file hash detects identical bytes and a perceptual hash suggests visual similarity. Neither names the field or plant.
62. **What is the difference between validation and test data?** Validation guides choices such as temperature. A final test should remain untouched until those choices are frozen.
63. **Why reject the soybean candidate?** It reached 16/19 correct damage alerts on the earlier panel and 2/22 externally. Each panel also showed one false alert on a control. Both models failed external transfer.
64. **How does temperature scaling preserve the top class?** Dividing every logit by the same positive number preserves ordering while changing the softmax spread.
65. **Why retain the similarity gate?** A classifier can give an unfamiliar input a large score. The embedding comparison offers another reason to decline it.
66. **How is an image converted to a tensor?** Resize RGB to 224 by 224, scale each channel by 255, subtract its training mean and divide by the channel standard deviation.
67. **Why does the order of resizing matter?** Integer rounding between filter passes can change the final pixel. The Java harness compares the normalized tensors exactly.
68. **Which tests run actual Android code on the Mac?** A host JVM runs the same Java pixel and decision classes. Android bitmap decoding, Kotlin integration and native phone inference require hardware checks.
69. **What did the rejection replay find?** Twelve images failed similarity and 28 more failed the score threshold. No pest name should be shown for either group.
70. **Why keep just one ONNX session?** Each session holds native memory. Closing the previous crop bounds that cost, at the expense of a reload when switching.
71. **What protects a half-written scan?** The worker writes a hidden directory first and renames it after both files succeed. History ignores unpublished folders.
72. **Why keep a Field APK?** Earlier Windows debug builds have a different certificate. A second application ID permits a separate installation and independent history without uninstalling the earlier app.
73. **Is a SHA-256 manifest proof of authorship?** It detects changes against a trusted reference. An attacker who can replace both files and manifest can create matching values. Check the signer independently.
74. **What happens to weather on an outage?** A prior response for the same rounded location and day can appear with a warning for under two hours. Otherwise the app reports failure.
75. **Does a government office map tag establish dealer approval?** No. Licence and stock require direct independent checks. The app offers directions only.
76. **Why avoid an always-on microphone?** It adds privacy, power and false-trigger concerns. Users choose when to begin a command and can cancel.
77. **What happens when a local user switches to server mode?** Subsequent server scans use the configured endpoint. Existing local records stay separate and no background upload starts.
78. **Why keep overlays out of HTTP caches?** Shared caches could retain sensitive images after a user removes the underlying scan. Private no-store headers reduce this risk.
79. **What limits the rural deployment claim?** The core model is packaged offline, but field usability, phone performance, local terminology and generalization still need observation.
80. **Which experiment would you fund first?** Collect expert-reviewed chewing, disease and healthy controls across unseen farms and phones. Freeze the system first, then stratify coverage and false alerts by farm.
