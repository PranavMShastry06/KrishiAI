# Krishi AI field guide and implementation notes

## Running the private build

1. On the prepared Windows machine run verify.bat from the repository. The copy in the private release checks the bundle only. Keep the APK, graphs, photos and local history private.
2. During the later authorized phone phase, connect exactly one trusted Android phone and run deploy.bat. The script validates the selected bundle against its manifest, uses an update install and reports the activity launch. A checksum detects corruption only when the manifest is trusted. If a signing conflict appears, preserve the existing application and its data.
3. Choose a language. In Settings inspect **On this phone**. It defaults on for a fresh installation. Previously configured servers retain server mode. Switching modes changes the history being displayed. No automatic upload or synchronization occurs.
4. Choose a crop, open the camera or gallery, check the local preview and tap the analysis button. Include the whole affected part in daylight. If uncertain, try another angle. If wheat is selected, expect an unsupported result. Neither result identifies an insect.
5. Open history to filter by crop or search by localized name, date or ID. Compare shows the preceding record for the same crop. Differences may reflect lighting or framing. The app does not measure progression or damaged area.
6. Open PDF to inspect each page and pinch to zoom. Save opens Android's document picker. Share opens the platform share workflow. Both use the bytes that were previewed. The original text actions remain available. A local report includes a re-encoded photo. Immediately after a server scan, the report can also show the picked photo. Reopened server history has no original-photo endpoint. Server reports can include the available focus overlay. Local deletion requires confirmation and removes the stored scan folder. Copies already exported or shared remain outside the app.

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
* **ml/export_mobile.py** exports the calibrated classifier and maximum cosine similarity to reviewed feature centroids. The crop metadata gives the ordered labels, pest mapping and score and similarity thresholds. Applying soybean temperature again would double calibrate it. The application suppresses pest attribution unless both gates pass. No post-training quantization was applied.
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
| Rice | 31/34 | 13/14 | 0/20 | 0.956 | 2.33 |
| Maize | 35/40 | 14/14 | 0/26 | 0.924 | 13.18 |
| Soybean | 33/43 | 13/19 | 0/24 | 0.871 | 12.97 |

The CPU replay accepted 99 of 117 images (84.6% coverage). All 99 accepted cases matched the panel labels. Damage recall was 40/47. The highest absolute difference across probabilities and similarities was 0.00000251 or less. Graph timing excludes decoding and mobile overhead. Four soybean chewing examples failed the score threshold and two failed similarity. Additional independently sourced backgrounds, fields and non-insect controls are needed before changing model calibration.

## Later physical acceptance checklist

- Verify update installation preserves language and server preferences. Check permission denials and small screens.
- Disable network connectivity and disconnect USB. Scan credited photos for each supported crop. Confirm wheat rejection, blank-photo abstention, EXIF orientation and recovery after invalid files. Compare decisions against laptop evidence.
- Restart and open local history. Compare two records of one crop. Confirm deletion removes only the selected local copy.
- Export and reopen a PDF in each language. Inspect characters, page breaks, photograph and score. Test cancellation and authorized sharing.
- Check camera shutter, microphone, stop, spoken output, location consent and external Maps. Verify server mode and Grad-CAM separately.
- Measure first and repeated scan latency and memory while changing crops. Confirm network loss never redirects a local photograph.
