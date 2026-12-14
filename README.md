# Eaglesnest – direct-booking website (draft)

Static one-page site for the Eaglesnest waterfront home on Roberts Bay, Sidney BC.

## Layout
- `public/` – the website Netlify serves (`index.html`, `styles.css`, `site.js`, `thanks.html`, `images/`)
- `_source/listing-content.md` – listing text and all 25 reviews (reviews are built from this file)
- `_source/photos_manifest.py` – which photos appear, their captions, categories and the 12 featured ones
- `_source/build_site.py` – regenerates `public/index.html`: `python3 _source/build_site.py`
- `netlify.toml` – tells Netlify to publish the `public/` folder

## Editing
- Page copy: edit the text inside `_source/build_site.py`, then rebuild.
- Reviews: edit `_source/listing-content.md`, then rebuild.
- Photos: put new files in `public/images/full/` (max ~2000 px wide) and `public/images/thumb/` (~720 px), named `<category>-<id>.jpg`, then add them to `photos_manifest.py`.

## Before going live
- Remove the `noindex` line and the draft banner in `build_site.py`.
- Replace the temporary Airbnb photos with originals.
- In Netlify: Forms → enable form detection, and set an email notification for the `enquiry` form.
- Decide on the guest count (4 vs. up to 6) and the pet policy wording.
