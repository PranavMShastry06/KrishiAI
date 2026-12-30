# Krishi AI field guide and implementation notes

[Demo.10 submission guide and current verification limits](FINAL_ACCEPTANCE.md). The final candidate requires crop confirmation. See [Demo.10 Galaxy A55 results](A55_DEMO10.md) for the tested Field build.

See [Demo.9](DEMO9.md) for account setup and the current installation path.

## Android installation and user manual

Both APKs are private, debug signed and target Android API 24 or newer.
During an explicitly authorized phone session, verify SHA256SUMS.txt with
the bundled verify script first. Use exactly one of these paths.

| Existing installation | Mac command in the verified folder | Windows equivalent |
|---|---|---|
| Fresh phone or matching Mac debug signer | `./deploy_mac.sh` | `deploy.bat` |
| Windows demo.2 to .4, unknown signer or signing conflict | `./deploy_mac.sh --field` | `deploy.bat --field` |

Field uses in.krishi.krishi_ai.field with its own preferences and history.
It does not import old records. Do not uninstall, clear storage or bypass
a signature refusal. Connect a single trusted, unlocked device with USB
debugging authorized only during that phase. The scripts check the manifest
before querying devices, install with -r, attempt USB forwarding and verify launch.
Afterward revoke debugging access if no longer needed.

## Running the private build

1. Run ./verify_mac.sh on Mac or verify.bat on Windows. The copy in the private release checks the bundle only. Keep the APK, graphs, photos and local history private.
2. During the later authorized phone phase, connect exactly one trusted Android phone and run the applicable command above. The script validates the selected bundle against its manifest, uses an update install and reports the activity launch. A checksum detects corruption only when the manifest is trusted. If a signing conflict appears, preserve the existing application and its data.
3. Choose a language. In Settings inspect **On this phone**. It defaults on for a fresh installation. Previously configured servers retain server mode. Switching modes changes the history being displayed. No automatic upload or synchronization occurs.
4. Choose a crop and a daylight image. For tea, place one leaf on plain white paper, leaving a visible margin around it. Check focus at preview before analysis. If uncertain, retake or consult a specialist.
5. Open history to filter by crop or search by localized name, date or ID. Compare shows the preceding record for the same crop. Differences may reflect lighting or framing. The app does not measure progression or damaged area.
6. Open PDF to inspect each page and pinch to zoom. Save opens Android's document picker. Share opens the platform share workflow. Both use the bytes that were previewed. The original text actions remain available. A local report includes a re-encoded photo. Immediately after a server scan, the report can also show the picked photo. Reopened server history has no original-photo endpoint. Server reports can include the available focus overlay. Local deletion requires confirmation and removes the stored scan folder. Copies already exported or shared remain outside the app.

7. Settings offers dark mode and larger type. The larger setting preserves
higher system text scaling. Use the microphone only after reading the notice.
Tap stop to cancel. All commands have touch alternatives. If a speech pack
is missing, use the buttons and read the localized summary.
8. Use Weather or Nearby farm shops with GPS permission or disable GPS in Settings
and enter a town or village. Confirm the returned place before relying on it. A warning means the weather update failed and an older response
is displayed. Check the time before use. Map positions are approximate.
No listed shop has verified government approval.

## Optional connections

For Grad-CAM use server mode, start.bat and a reachable FastAPI host. The server saves its own scans and has a separate SQLite history. Use only a trusted private connection. Check /health and /models if a scan fails. There is no background upload queue. In the local mode, a missing runtime or graph requires restoring the verified private APK or deliberately choosing a configured server.

Weather and shops require a connection on cache misses. Switch GPS off in app settings to enter latitude then longitude in decimal degrees. Select 5, 15 or 30 km for supplier search. Coordinates rounded to three decimals may reach Open-Meteo, Overpass and external Maps. The in-memory caches expire after 15 minutes. Supplier names, phone numbers and tags are community data. Confirm details independently.

Choose **Area map** when there are results. The central target represents the search origin. North points up. Marker angle follows the initial bearing and radial position follows the distance. The outside ring represents the selected radius. Pinch or pan to explore. Tap a marker, use the arrows for overlapping results, then tap the selected listing to launch street directions. The plot uses no third-party tile downloads. The shop list and external search remain available separately.

Tap the microphone and speak a displayed menu label or a localized command. In English, try “Scan my crop”, then “Rice”, then “Open camera”. The system camera controls the shutter. On the local preview say “Identify the insect”. On the result page try “Explain the result” or “Read recommendations”. The commands “Show weather”, “Find nearby agricultural shops”, “Open history”, “Change language” and “Go back” also work through the same recognizer. Language names switch the active locale. The parser accepts an optional “Hey Krishi” prefix during an active session. It never starts recording in response to that phrase. Use the stop control to cancel recognition. Availability depends on installed speech services and can require connectivity. Have fluent agricultural reviewers check regional terminology before field use.

## Code walkthrough

* **Flutter** stores preferences and routes actions through a busy state. The field channel accepts a crop, local path and timestamp. The server branch sends multipart form data to FastAPI. A rejected photograph never triggers an automatic retry against the other mode.
* **MainActivity.kt** queues native calls on a single executor so image decoding, model switching and PDF construction avoid the UI thread. The executor closes the cached session on activity destruction.
* **FieldEngine.kt** checks file bounds before decoding. EXIF rotation and reflection precede RGB conversion. A minimum side below 64 pixels or grayscale standard deviation below four causes abstention. Only one crop session stays loaded. Each scan is written into a temporary private directory and published by renaming it after both files exist.
* **Pixels.java** applies an antialiased separable filter, rounds the intermediate pass and normalizes each channel. Layout is batch, channel, height, width. Model inputs are 1 by 3 by 224 by 224. The Java test passes identical decoded RGB to both implementations. Differences from Android JPEG decoding and camera recompression remain possible.
* **ml/export_mobile.py** exports the calibrated classifier and maximum cosine similarity to reviewed feature centroids. The crop metadata gives the ordered labels, pest mapping and score and similarity thresholds. Applying soybean or tea temperature again would double calibrate it. The application suppresses pest attribution unless both gates pass. No post-training quantization was applied.
* **ReportPdf.kt** shapes Unicode text with Android's system fonts and paginates at text lines. PdfRenderer renders the document to page images through an app-private scratch file. The worker closes pages and descriptors and removes the scratch file in a finally block. Verify exact font coverage and print layout using the device checklist below.
* **Server** checks uploads in image_service.py, loads validated weights in registry.py, and runs prediction.py. Grad-CAM uses gradients of a class score with respect to the final convolutional features. The overlay indicates focus and cannot estimate tissue loss.

## Reproduce the laptop evaluation

Use Python 3.11 in .venv, the original reviewed source photos, exported graphs, private checkpoints and Android Studio JBR. Install the optional ONNX packages listed in README. Run the following from the repository root.

```powershell
.\.venv\Scripts\python -m ml.verify_pixels
.\.venv\Scripts\python -m ml.offline_panel
.\.venv\Scripts\python -m unittest discover -s tests
.\.venv\Scripts\python -m ml.flutter_check
```

The [panel results](metrics/offline-panel.json) include confusion matrices with an uncertainty column. Per-class recall counts rejected samples in the denominator. Precision uses accepted predictions. The same reviewed panels were used for previous work. This is implementation verification and retrospective evaluation on a limited sample.

| Crop | Accepted and correct | Damage hits | False alerts on controls | Macro F1 | Median graph ms |
|---|---:|---:|---:|---:|---:|
| Rice | 31/34 | 13/14 | 0/20 | 0.956 | 1.80 |
| Maize | 35/40 | 14/14 | 0/26 | 0.924 | 7.00 |
| Soybean | 33/43 | 13/19 | 0/24 | 0.871 | 6.97 |
| Tea, paper | 62/85 | 13/22 | 0/63 | 0.825 | 1.87 |

The CPU replay accepted 162 of 202 images (80.2% coverage). 161 accepted labels matched. One healthy tea image was called non-insect damage. Correct accepted damage recall was 53/69. Tea abstained on 81/81 external field images. Green mirid injury and blister blight can resemble punctures. See [tea study](TEA.md).

## Repeatable physical acceptance checklist

- Verify update installation preserves language and server preferences. Check permission denials and small screens.
- Disable network connectivity and disconnect USB. Scan credited photos for each supported crop. Confirm tea rejection on natural backgrounds, blank-photo abstention, EXIF orientation and recovery after invalid files. Compare decisions against laptop evidence.
- Restart and open local history. Compare two records of one crop. Confirm deletion removes only the selected local copy.
- Export and reopen a PDF in each language. Inspect characters, page breaks, photograph and score. Test cancellation and authorized sharing.
- Check camera shutter, microphone, stop, spoken output, location consent and external Maps. Verify server mode and Grad-CAM separately.
- Measure first and repeated scan latency and memory while changing crops. Confirm network loss never redirects a local photograph.

### December 30 acceptance record

See [Galaxy A55 results and limitations](HARDWARE_VERIFICATION.md) for
measured times, hashes, sample counts and outstanding checks. Demo.7
failed before inference on this device. Use the corrected Demo.8 Field build.

| Step | Observed on one Android 17 phone |
|---|---|
| Signing and launch | Different primary signer preserved. Field updated in place. |
| Network isolation | Zero app traffic on 242 native cases. Full disconnection remains open. |
| Quality and rejection | Blank, dark, invalid input and EXIF checked. Field validity remains open. |
| History | Restart, compare, filter, partial ID, cancel and delete checked. |
| Locale and display | Six menus and TTS playback events checked. Screen reader remains open. |
| Voice | Microphone and Stop exercised. One spoken result reported by owner. |
| PDF | Reopened saved tea report. Six-script renderer test. Cancelled sharing. |
| Services | Denial, GPS, manual coordinates, weather, supplier fallback and Maps checked. |
| Resource use | First and later scan times and post-scan PSS measured in instrumentation. |

Before advising anyone, compare field symptoms with [FAO maize scouting guidance](https://www.fao.org/fileadmin/templates/fcc/Fall_Armyworm/web_guidance-note-2.pdf),
[TNAU rice stem borer symptoms](https://agritech.tnau.ac.in/expert_system/paddy/cppests_SB.html)
and [University of Minnesota soybean injury examples](https://extension.umn.edu/agriculture/crop-production/soybean/bean-leaf-beetles).
Multiple feeders can damage soybean leaves. Use local expert advice for
regional interpretation. No product, dose or spray decision follows from a scan.

## Soybean caution

The independent check missed all 22 caterpillar cases after rejection.
Even a healthy label may be wrong. Inspect leaves and ask a crop expert
before acting. See [soybean evidence](soy-progress.md). The APK retains
the prior model because the candidate raised false pest alerts.
