# Private FastAPI scan storage

This guide applies to the optional server. Offline Android scans stay on
the phone. Firebase sign-in does not isolate the server's shared history.
Keep the API private even when cache controls are enabled.

## What the server writes

The upload handler accepts one still JPEG, PNG or WebP image per request.
It rejects files over 10 MiB and images over 20 million pixels. It applies
the EXIF orientation before resizing to fit within 1600 by 1600 pixels.
The stored JPEG omits input metadata. Content visible in the photograph
can still identify people or places.

New photos and generated Grad-CAM overlays use exclusive file creation.
On POSIX systems they request owner-only access. Existing files keep their
previous permissions. A pre-existing overlay blocks a new scan with the
same generated name. These safeguards do not encrypt the SQLite database.

## If a request fails

| Symptom | What to check |
|---|---|
| 400 on an upload | Verify the crop, language and still-image format. Export a single frame from an animation before submitting. |
| 413 | Check file size before changing image resolution. |
| 500 while saving | Check available storage and write access for the server account. Retaking a photograph cannot fix a full disk. |
| 404 for an explanation | Confirm the record is completed. Legacy, missing and symlinked overlays are unavailable. |
| 500 while deleting | Read the record again. A failed commit rolls back before photo cleanup. |

Cleanup after a successful deletion only targets managed, unshared files.
If cleanup logs a warning, preserve the database and uploads together for
review. Never purge the uploads folder to fix a single record.

## Isolated checks

Run from the repository root. The tests create disposable photos and
SQLite databases, including fixtures for write failures and name collisions.

```sh
.venv/bin/python -m unittest discover -s tests -p test_uploads.py
.venv/bin/python -m unittest discover -s tests -p test_scan_history.py
.venv/bin/python -m unittest discover -s tests -p test_api_contract.py
```
