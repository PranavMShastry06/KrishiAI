# Private API reference

Demo.9 member sessions never authenticate to FastAPI. The existing API remains a guest-only app option with shared history. Keep it private. No fifth-model endpoint is deployed.

Run ./start_mac.sh in the prepared repository. Use http://127.0.0.1:8000/docs
for the generated schema and /openapi.json for tooling. This single-user demo
shares history with every caller. Keep the service on loopback with one worker.
The API returns English identifiers. Flutter localizes the report for display.

| Request | Meaning |
|---|---|
| GET / | Application and version |
| GET /health | Service status, model_loaded and loaded_crops. Inspect the list even when healthy. |
| GET /models | Per-crop availability, labels, architecture and version where loaded |
| GET /crops and GET /languages | Known input options. The chooser lists maize, rice, soybean and tea. Legacy wheat requests still return unsupported. |
| POST /scan/ | Multipart image, crop and optional language, default English |
| GET /history/ | Shared records, newest first with ID as tie breaker |
| GET /history/{id} | One saved record. Use its numeric id or the scan_id from creation. |
| GET /history/{id}/explanation | Available completed scan overlay as JPEG, otherwise 404 |
| DELETE /history/{id} | Delete the row, then attempt removal of unshared managed photo and overlay |

Use a credited non-sensitive sample for the following example. This creates
a persistent server record. Run python -m ml.verify_api instead for isolated tests.

```bash
curl -fsS http://127.0.0.1:8000/models
curl -fsS -F crop=maize -F language=English \
  -F image=@artifacts/demo-samples/images/maize-fall_armyworm-1.jpg \
  http://127.0.0.1:8000/scan/
```

A successful upload returns scan_id, image, language, crop, status and
nullable pest, damage_type, confidence and recommendation. The image field
is a managed filename. There is no original-photo download route.
A completed result is experimental. A healthy or non-insect label has no pest.
An uncertain result can retain a low score but must suppress attribution.
Unsupported means the crop is known but no usable checkpoint is loaded.

JPEG, PNG and WebP are limited to 10 MiB and 20 million pixels. Invalid content
or unknown selections return 400, oversized uploads 413, missing fields 422,
absent records 404 and failed scan persistence 500. The size check happens
after multipart parsing. Private no-store responses do not replace authentication.
SQLite lives at backend/krishi.db and managed files under backend/uploads.
A failed cleanup can leave orphan files. Review logged cleanup failures privately.

Tea expects a single leaf on plain white paper. An accepted punctures
label maps to Tea mosquito bug as a possible cause. The recommendation
mentions green mirid and blister blight. Reject off-domain photos as
uncertain. Use [the study](TEA.md) to interpret the score and coverage.
