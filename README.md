# Digital Dignity social media assets

Public media for Buffer posts, served via https://dd-media.digitaldignity.workers.dev/<path>
(e.g. /media/2026-12-14-tip.jpg for files in media/).

- `brand.py` – image cards (1080×1350): `brand.card(spec, "logo.png", out)`
- `reel.py` – 9:16 reels with Kokoro voice: `KOKORO_DIR=<dir with kokoro.onnx, voices.bin> python3 reel.py spec.json out.mp4` (see `example_reel.json`)
- `media/` – weekly rendered files, named `YYYY-MM-DD-<slug>.(jpg|mp4)`
