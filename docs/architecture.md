# Architecture

[Demo.10 submission guide and current verification limits](FINAL_ACCEPTANCE.md). The final candidate requires crop confirmation. See [Demo.10 Galaxy A55 results](A55_DEMO10.md) for the tested Field build.

Demo.9 introduces a local account gate and separate guest and member folders. See [account and storage architecture](DEMO9.md), [ER and workflow diagrams](diagrams.md) and [experimental routing](CROP_ROUTING.md). A crop choice is mandatory before offline inference.

## Local scans

Flutter calls the Android field channel. A single worker decodes and rotates each image, converts RGB to a normalized tensor and runs the selected ONNX graph. The application checks image quality, similarity and confidence before mapping a symptom to a suspected insect group. A temporary directory holds the photo and JSON until both writes succeed. Each published folder uses a random identifier in private no-backup storage. Local and remote history are separate. See [offline.md](offline.md) for the implementation and limits.

## Optional server scan and report

1. Flutter stores language and server preferences locally. The six ARB catalogs translate crop names, symptoms, probable causes, uncertainty and conservative advice. After preview, server mode posts multipart image, crop and language to /scan/.
2. FastAPI validates the selection and upload. Pillow accepts JPEG, PNG and WebP up to 10 MiB and 20 million pixels. It applies EXIF orientation, converts to RGB and saves a randomly named JPEG bounded by 1600 pixels under backend/uploads.
3. At startup the registry validates local artifacts/<crop>.pt independently. CPU inference runs in a worker thread. Small or low-contrast images, poor feature similarity and low scores can yield uncertain. Missing checkpoints yield unsupported. Neither status attributes a pest. For accepted labels the server maps the symptom to a possible cause and exports Grad-CAM when the activation map has positive values.
4. SQLite stores scan metadata. GET /history/ and /history/{id} supply previous reports. GET /history/{id}/explanation serves the overlay or 404. DELETE /history/{id} commits row deletion and attempts cleanup of unshared managed photos and overlays. The private demo has no authentication or per-user separation. Use USB loopback and non-sensitive images.
5. Flutter renders the report from the returned fields. Android document creation lets the user choose a destination for UTF-8 text or a PDF. Sharing uses the platform share sheet. Both include the currently selected language. Grad-CAM stays on the server.

## Other services

Weather and shop lookup request location on demand and round coordinates to three decimal places. Open-Meteo supplies weather and Overpass queries mapped farm suppliers within a selected 5, 15 or 30 km radius. An explicit Google Maps action opens a separate search or directions. Providers receive the search or destination. Verify licences and availability independently. Voice commands and speech output depend on installed Android services, which may use the network.

## Model lifecycle

Each pilot uses a reviewed CSV with file hashes, labels, train/validation/test partitions and group identifiers. Preserve the original source and review records. Run the linked crop-specific checks before fitting. Frozen features, resume files, weights, photos and databases remain local. Only aggregate reports and review metadata belong in Git. Recheck the installed artifacts with python -m ml.verify_api after deployment. Its temporary server isolates history and uploads. Compare the HTTP replay with offline metrics because JPEG conversion can change borderline scores.

## Provider boundaries and privacy

The Flutter nearby handler obtains GPS only for a requested lookup, or uses
manual coordinates. ForecastCache accepts a fetch function so tests can
inject bad payloads and time transitions. The Open-Meteo adapter requests
seven days and validates current and daily fields before replacing a good
entry. The fresh interval is 15 minutes. On provider failure, including HTTP
429, only a same-key, same-day response under two hours old may be shown
with a stale warning. A clock reversal invalidates reuse. The cache is in memory.

Overpass uses the selected radius and rounded coordinates as the query key.
A valid response is sorted by distance. A failed or partial response falls
through to the second host. If both fail, users can explicitly open Maps.
The app cannot establish dealer licensing. Even a government office tag
is a map observation. A future registry adapter must supply a verifiable
licence identifier, issuing authority and expiry before displaying approval.
Bhashini, K-Kisan and NPSS remain prospective integrations requiring access,
purpose-specific consent and failure handling. No credentials are embedded.

The [Android speech API](https://developer.android.com/reference/android/speech/SpeechRecognizer)
may use a remote service and is unsuitable for continuous listening.
A first-use disclosure precedes initialization. The user initiates each command.
“Hey Krishi” is optional within an active session. A foreground wake model
would require reusable keyword audio, speaker-separated evaluation, false
activation tests in farm noise, battery measurement and a visible opt-in.
No continuous microphone service runs.

## Build and storage decisions

Gradle checks the exact export inventory against tracked SHA-256 digests.
Decision.java applies the same ordered rejection rules in Android and in
the host replay. Pixels.java reads tall input columns by stride, avoiding
a temporary copy of the entire RGB array. APK library compression reduces
download size at the cost of extraction on installation. Measure installed
storage and startup on hardware. No model weights were quantized.

## Tea on plain white paper

See [tea validation](TEA.md). The four-crop registry dispatches to CPU
models. Tea uses MobileNetV3 Small with a three-way head. Before inference,
Python and Java check the same 60 border points. A photo needs at least
45 light, near-neutral points. Server Grad-CAM runs on the final feature
map. Android uses the ONNX probabilities and centroid similarity and
keeps normalization operations separate to preserve score parity.
The localized summary supplies the possible cause and differential for
history, comparison, PDF and readout. Legacy wheat records remain readable.
