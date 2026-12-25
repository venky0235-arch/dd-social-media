# Digital Dignity social media tools

**Before planning any week, read `references/NOTES.md`** (the owner's reference designs and which ideas to adopt).

**Current house style (owner's choice, 8 Dec 2026): premium "B Cinematic".**
- Cards: `python3 -c "import luxe; luxe.card(dict(template='cinematic', series='Google Ads', kicker='...', headline='Text with *gold italic phrase*', photo='photos/<slug>.jpg', body='...', cta='Read the guide'), 'media/<date>-<slug>.jpg')"`
  (`luxe.py` also has `editorial` = type only, no photo, used as the fallback, and `arch`.)
- Reels: spec with `"style": "cinematic"`, `"series"`, and a `photo` on every scene → `python3 reel.py spec.json media/<date>-<slug>.mp4`.
- Fonts in `fonts/` (Cormorant Garamond, Playfair Display, Manrope; SIL OFL).
- Pop-out cards (mixed in on Tue/Sat, gold or black): `python3 -c "import pop; pop.card(dict(bg='gold', script='Keep your', headline='Leads *on track*', tagline='...', photo='photos/<slug>.jpg', zoom=1.45, dy=-195, pop_y=.45), 'media/<date>-<slug>.jpg')"`.
  Needs the cut-out model at `~/models/isnet.onnx` (see `cutout.py`); tune `zoom`/`dy`/`dx`/`pop_y` by looking at the render.
The sections below describe the older `design.py` templates, kept for reference only.

Brand: black background, gold #E5AB33, white Poppins text. Rendered in headless Chrome (Playwright).

## Image cards (1080x1350) — `design.py`
```
python3 -c "import design; design.card(spec, 'media/2026-12-15-slug.jpg')"
```
Markup in any text: `*gold words*`, `_marker highlight_`. Common keys: `template`, `series` (top-right pill), `kicker`, `headline`, `body`, `cta` (footer button).

| template | use for | extra keys |
|---|---|---|
| `photo` | stock photo on top, headline below | `photo` (photos/<slug>.jpg) |
| `statement` | bold tip / opinion | `ghost` (big outline number/word) |
| `panel` | UI-style list (lead log, audit, checklist) | `panel_title`, `rows: [{label, tag, good?}]` |
| `myth` | myth vs reality | `myth`, `points: [..]` |
| `cta` | consultation / tool offer | `tiles: [{icon, label}]`, `button` |

Icons (`design.ICONS`): target, chart, clock, page, search, users, phone, calendar, megaphone, funnel, check, x, arrow, spark.

## Reels (1080x1920) — `reel.py`
```
export KOKORO_DIR=~/kokoro; python3 reel.py spec.json media/2026-12-16-slug.mp4
```
Spec: `logo`, `voice`, `series`, `scenes`. Scene: `kicker`, `headline` (*gold*), `say` (spoken), `cap` (on-screen caption if different), `items` (animated checklist), `icon` (big glowing icon when no items), `button` (pulsing CTA, use on the last scene), `photo` (full-screen photo background).
Motion: word-by-word headline reveal, karaoke captions synced to the voice, progress bar, drifting background. ~3 min render for a 20 s reel.

`brand.py` holds the logo keying (and the old v1 card renderer).

## Stock photos (Unsplash) — `photos/`
1. Add lines `slug | search query` to `photos/requests.txt` (e.g. `2026-12-15-clinic | indian doctor clinic reception`), commit and push.
2. The `stock-photos` GitHub Action downloads a new portrait photo for each slug into `photos/<slug>.jpg` (+ credit in `.txt`, used IDs in `used.txt` so photos never repeat). Takes ~1 min; then `git pull`.
3. Use it as `photo="photos/<slug>.jpg"` in a card or reel scene.
Needs the repo secret `UNSPLASH_ACCESS_KEY` (the Access Key from unsplash.com/developers).
Pixabay: with the repo secret `PIXABAY_API_KEY` (free key from pixabay.com/api/docs), a request falls back to Pixabay when Unsplash has no new photo; add a third field to use Pixabay only: `slug | search query | pixabay`. Pixabay photos are free for commercial use; the credit is still saved in photos/<slug>.txt. Unsplash photos are free for commercial use; put the credit line from photos/<slug>.txt in the caption ("📷 Name on Unsplash").

## Beat-cut kinetic reels — `kinetic.py`
One word per music beat, cream/black flashes, gold accent words, logo end card (concept from the owner's 9 Dec reference, `references/2026-12-09-beat-cut-reference-sheet.png`).
`python3 kinetic.py kinetic_example.json media/<date>-<slug>.mp4` (~10 s render). Spec: `music`, `cuts` (beat times), `beats: [{word, top?, bg: cream|dark, gold?, logo?}]`. Swap the words; keep `cuts` when reusing the same track.

## Venkat's cloned voice — `clone.py`
Zero-shot voice cloning (ZipVoice via sherpa-onnx, CPU, ~1 min per 15 s of speech): `python3 clone.py "Script text." out.wav 1.1`.
Reference: `voice/venkat-prompt.wav` + its exact transcript in `clone.py` (the `voice/` folder is git-ignored: the repo is public).
Models in `~/models/zipvoice/` from github.com/k2-fsa/sherpa-onnx/releases (tts-models: sherpa-onnx-zipvoice-distill-int8-zh-en-emilia, lexicon-en-us.txt; vocoder-models: vocos_24khz.onnx).
In a reel spec, give a scene `"audio": "voice/<clip>.wav"` to use a recorded or cloned clip instead of the Kokoro voice.
