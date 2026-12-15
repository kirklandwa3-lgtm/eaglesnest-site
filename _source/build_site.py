"""Builds public/index.html from listing-content.md (reviews) and photos_manifest.py.

Run:  python3 _source/build_site.py
Edit the page copy in the PAGE_* strings below; reviews come from the markdown file.
"""
import html, re, json, pathlib, importlib.util

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_source"
OUT = ROOT / "public" / "index.html"

spec = importlib.util.spec_from_file_location("m", SRC / "photos_manifest.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
e = html.escape

# ---------- reviews from markdown ----------
md = (SRC / "listing-content.md").read_text(encoding="utf-8")
rev_md = md.split("## Guest Reviews", 1)[1].split("## Editing Notes", 1)[0]
reviews = []
for chunk in rev_md.split("\n### ")[2:]:          # skip "Rating summary"
    head, *rest = chunk.strip().split("\n")
    who, when = [s.strip() for s in head.rsplit("–", 1)]
    name, _, place = who.partition(",")
    meta = rest[0].strip("* ").replace("★★★★★", "").strip(" ·") if rest else ""
    body, reply = [], None
    for ln in rest[1:]:
        ln = ln.strip()
        if ln.startswith("> "):
            reply = re.sub(r"^> \*\*Host response \(([^)]+)\):\*\*\s*", r"\1|", ln)
        elif ln:
            body.append(ln)
    reviews.append(dict(name=name.strip(), place=place.strip(), when=when, stay=meta,
                        body=body, reply=reply))

def review_card(r):
    paras = "".join(f"<p>{e(p)}</p>" for p in r["body"])
    reply = ""
    if r["reply"]:
        d, t = r["reply"].split("|", 1)
        reply = f'<details class="reply"><summary>Host reply · {e(d)}</summary><p>{e(t)}</p></details>'
    sub = " · ".join(x for x in [r["place"], r["stay"]] if x)
    return (f'<article class="review"><div class="stars" aria-label="5 out of 5 stars">★★★★★</div>{paras}'
            f'<footer><strong>{e(r["name"])}</strong><span>{e(r["when"])}</span>'
            f'{f"<small>{e(sub)}</small>" if sub else ""}</footer>{reply}</article>')

# ---------- gallery ----------
def tile(i, cat, cap, idx):
    f = f"{cat}-{i:03d}.jpg"
    feat = ' feat' if i in m.FEATURED else ''
    return (f'<figure class="tile{feat}" data-cat="{cat}"><button type="button" data-full="images/full/{f}" '
            f'data-idx="{idx}" aria-label="Open photo: {e(cap)}"><img src="images/thumb/{f}" alt="{e(cap)}" '
            f'loading="lazy" decoding="async"></button><figcaption>{e(cap)}</figcaption></figure>')
tiles = "".join(tile(i, c, cap, n) for n, (i, c, cap) in enumerate(m.PHOTOS))
tabs = '<button class="tab active" data-filter="all">All</button>' + "".join(
    f'<button class="tab" data-filter="{k}">{e(v)}</button>' for k, v in m.CATS)

AMENITIES = {
 "Views & location": ["Bay view, waterfront", "Beach access (beachfront)", "Private entrance", "Free parking for two vehicles"],
 "Kitchen & dining": ["Full kitchen: fridge, stove, oven, dishwasher, microwave", "Coffee maker, kettle, toaster, blender, rice maker",
                      "Cooking basics, dishes, wine glasses, baking sheet", "Dining table; BBQ grill and utensils"],
 "Comfort": ["Gas fireplace, heating, ceiling and portable fans", "Egyptian cotton linens, extra pillows and blankets",
             "Room-darkening shades, hangers, iron", "Hair dryer, shampoo, towels, essentials"],
 "Work & play": ["Wifi and ethernet", "Dedicated workspace with monitor and printer", "Smart TV with Netflix and cable, DVD library",
                 "Sony sound system; books, music and board games"],
 "Outdoors": ["Two sit-on-top kayaks", "Private patio, sundeck and garden", "Outdoor furniture and dining area",
              "Binoculars and telescope for wildlife and stargazing"],
 "Laundry & safety": ["Washer and dryer (shared with owner's suite)", "Smoke and carbon monoxide alarms",
                      "Fire extinguisher, first aid kit", "Self check-in with lockbox"],
}
amen_html = "".join(f'<div class="amen"><h3>{e(k)}</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in v)}</ul></div>'
                    for k, v in AMENITIES.items())

featured = [
 ("We enjoyed summer evenings drinking a cocktail with the water lapping at our feet while watching the glow of the setting sun on Mount Baker.", "Roger, Scottsdale, Arizona"),
 ("We loved the sun-room with the telescope and binoculars, through which we observed orcas, seals, ospreys, bald eagles, and the moon.", "Maria, Vancouver"),
 ("It's tough to beat the view from this home, even on a rainy day.", "Diana, Monument, Colorado"),
]
feat_html = "".join(f'<blockquote><p>“{e(q)}”</p><cite>{e(c)}</cite></blockquote>' for q, c in featured)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Eaglesnest · Waterfront Home on Roberts Bay, Sidney BC</title>
<meta name="description" content="A furnished waterfront home on Roberts Bay in Sidney-by-the-Sea, BC. Long stays for snowbirds, summer visitors, relocations and remote workers.">
<meta name="robots" content="noindex, nofollow"><!-- DRAFT: remove this line when the site goes live -->
<meta property="og:title" content="Eaglesnest · Waterfront Home on Roberts Bay">
<meta property="og:image" content="images/full/view-107.jpg">
<link rel="stylesheet" href="styles.css">
</head>
<body>
<div class="draft-banner">Draft for review · photos are temporary · not yet public</div>
<header class="nav" id="top">
  <a class="brand" href="#top">Eaglesnest</a>
  <nav aria-label="Main">
    <a href="#home">The Home</a><a href="#gallery">Photos</a><a href="#reviews">Reviews</a>
    <a href="#location">Location</a><a href="#details">Details</a><a class="btn small" href="#contact">Enquire</a>
  </nav>
</header>

<section class="hero" style="--hero:url('images/full/view-107.jpg')">
  <div class="hero-inner">
    <p class="eyebrow">Roberts Bay · Sidney-by-the-Sea · British Columbia</p>
    <h1>A waterfront home for long, unhurried stays</h1>
    <p class="lede">Sunrise over Mount Baker, kayaks at the water's edge, and a 20-minute beach walk into town.</p>
    <div class="hero-cta"><a class="btn" href="#contact">Check availability</a><a class="btn ghost" href="#gallery">See photos</a></div>
  </div>
</section>

<section class="facts" aria-label="Key facts">
  <div><strong>3</strong><span>bedrooms</span></div>
  <div><strong>1.5</strong><span>baths</span></div>
  <div><strong>4</strong><span>guests</span></div>
  <div><strong>1,500</strong><span>sq ft upper level</span></div>
  <div><strong>5.0★</strong><span>25 guest reviews</span></div>
</section>

<section id="home" class="section split">
  <div>
    <p class="eyebrow">The home</p>
    <h2>Your own front window on the bay</h2>
    <p>Pink sunrises silhouette a distant, snow-capped Mount Baker and glint off duck trails across the mirrored waters of the Roberts Bay bird sanctuary. Watch kayakers set off to explore the Gulf Islands National Park, or amble along tree-lined All Bay Road, where fine dining mingles with marinas and yacht charters.</p>
    <p>You have the entire upper level of this two-storey home, plus the entrance lobby and office: a living room with gas fireplace, a sunroom, three outdoor patios, two full bedrooms, 1.5 bathrooms, and a media room with a queen sofa bed.</p>
    <p>The house is set up to feel like home, with libraries of music, films and books, board games, a remote-work office with monitor and printer, two sit-on-top kayaks, and binoculars and a telescope in the sunroom for morning coffee or full-moon nights. The open kitchen has its own barbecue patio.</p>
  </div>
  <img src="images/full/living-001.jpg" alt="The sunroom overlooking Roberts Bay" loading="lazy">
</section>

<section class="section who">
  <p class="eyebrow center">Who stays here</p>
  <h2 class="center">Made for longer stays</h2>
  <div class="cards">
    <div class="card"><h3>Snowbirds</h3><p>Sept 15 – Mar 31. The Saanich Peninsula is the mildest, driest, sunniest corner of Canada. Ask about the snowbird-season rate.</p></div>
    <div class="card"><h3>Summer long stays</h3><p>April – September: kayaking, cycling, golf, Gulf Islands ferries, Butchart Gardens and whale-watching.</p></div>
    <div class="card"><h3>Relocating</h3><p>Many guests have used Eaglesnest as a base while house-hunting on the Island, and several became neighbours.</p></div>
    <div class="card"><h3>Remote work &amp; family</h3><p>A dedicated office downstairs, fast wifi, and room for the kids to roam.</p></div>
  </div>
</section>

<section id="gallery" class="section">
  <p class="eyebrow center">Photos</p>
  <h2 class="center">Around the house and the bay</h2>
  <div class="tabs" role="toolbar" aria-label="Filter photos">{tabs}</div>
  <div class="grid collapsed">{tiles}</div>
  <p class="center"><button class="btn more-btn" type="button">Show all {len(m.PHOTOS)} photos</button></p>
</section>

<section id="reviews" class="section reviews-sec">
  <p class="eyebrow center">Guest reviews</p>
  <h2 class="center">5.0 from 25 reviews</h2>
  <div class="scores">
    <span>Cleanliness <b>4.8</b></span><span>Accuracy <b>5.0</b></span><span>Check-in <b>5.0</b></span>
    <span>Communication <b>5.0</b></span><span>Location <b>5.0</b></span><span>Value <b>4.9</b></span>
  </div>
  <div class="featured">{feat_html}</div>
  <div class="reviews">{"".join(review_card(r) for r in reviews)}</div>
  <p class="center note">Reviews from guests' stays, 2014–2026.</p>
</section>

<section id="location" class="section split">
  <div>
    <p class="eyebrow">Location</p>
    <h2>Sidney-by-the-Sea</h2>
    <p>A beachfront home on Roberts Bay in North Saanich, about 20 minutes' walk along the water to Sidney's bookstores, theatres, aquarium, cafés and whale-watching tours. Restaurants and marinas on Harbour Road are 5 minutes away on foot.</p>
    <h3>Getting around</h3>
    <ul class="ticks">
      <li>Buses to Victoria and Vancouver every 30 minutes from the corner</li>
      <li>BC Ferries (Swartz Bay), the Anacortes ferry, and Victoria Airport are all within 10 minutes' drive</li>
      <li>Float planes to Vancouver harbour and the Gulf Islands</li>
      <li>Bike-friendly everywhere, with the Lochside Trail nearby</li>
      <li>Downtown Victoria is about 25–30 minutes by car</li>
    </ul>
    <p class="note">Exact address provided after booking.</p>
  </div>
  <div class="map">
    <iframe title="Map of Sidney and Roberts Bay" loading="lazy"
      src="https://www.openstreetmap.org/export/embed.html?bbox=-123.43%2C48.64%2C-123.37%2C48.68&amp;layer=mapnik"></iframe>
  </div>
</section>

<section id="details" class="section">
  <p class="eyebrow center">Details</p>
  <h2 class="center">What's included</h2>
  <div class="amenities">{amen_html}</div>

  <div class="split thirds">
    <div class="card"><h3>Sleeping</h3><ul>
      <li><b>Primary bedroom:</b> queen bed, ensuite, walk-in closet</li>
      <li><b>Second bedroom:</b> double bed and single bed</li>
      <li><b>Media room:</b> queen sofa bed and 65" smart TV</li></ul></div>
    <div class="card"><h3>House rules</h3><ul>
      <li>Check-in after 4:00 pm · check-out by 11:00 am</li>
      <li>Self check-in with lockbox</li>
      <li>No smoking or vaping · no parties or events</li>
      <li>Pets by special arrangement for stays of 12+ weeks</li>
      <li>Suits families and respectful couples</li></ul></div>
    <div class="card"><h3>Good to know</h3><ul>
      <li>No air conditioning (fans provided)</li>
      <li>Stairs from the entrance foyer to the main living area</li>
      <li>Waterfront: supervise children near the water</li>
      <li>Some spaces (yard, laundry) are shared with the owner's suite</li></ul></div>
  </div>
</section>

<section id="contact" class="section contact">
  <div class="contact-inner">
    <p class="eyebrow center">Enquire</p>
    <h2 class="center">Ask about dates and long-stay rates</h2>
    <p class="center">Book directly with the owner. Send your dates and we'll reply with availability and pricing.</p>
    <form name="enquiry" method="POST" data-netlify="true" netlify-honeypot="company" action="/thanks.html">
      <input type="hidden" name="form-name" value="enquiry">
      <p class="hidden"><label>Leave this empty <input name="company"></label></p>
      <div class="row"><label>Name<input name="name" required autocomplete="name"></label>
        <label>Email<input type="email" name="email" required autocomplete="email"></label></div>
      <div class="row"><label>Arrival<input type="date" name="arrival"></label>
        <label>Departure<input type="date" name="departure"></label>
        <label>Guests<input type="number" name="guests" min="1" max="6" value="2"></label></div>
      <label>Message<textarea name="message" rows="4" placeholder="Tell us a little about your trip"></textarea></label>
      <button class="btn" type="submit">Send enquiry</button>
    </form>
    <p class="center note">Prefer email? Write to <a href="mailto:eaglesnest.sidney@yahoo.com">eaglesnest.sidney@yahoo.com</a></p>
  </div>
</section>

<footer class="foot">
  <p><strong>Eaglesnest</strong> · Roberts Bay, Sidney, British Columbia</p>
  <p class="note">Hosted by Adrian · welcoming guests since 2011</p>
  <p class="note"><a href="mailto:eaglesnest.sidney@yahoo.com">eaglesnest.sidney@yahoo.com</a></p>
</footer>

<div class="lightbox" hidden aria-modal="true" role="dialog" aria-label="Photo viewer">
  <button class="lb-close" aria-label="Close">×</button>
  <button class="lb-prev" aria-label="Previous photo">‹</button>
  <figure><img alt=""><figcaption></figcaption></figure>
  <button class="lb-next" aria-label="Next photo">›</button>
</div>
<script src="site.js" defer></script>
</body>
</html>
"""
OUT.write_text(page, encoding="utf-8")
print(f"wrote {OUT} – {len(reviews)} reviews, {len(m.PHOTOS)} photos")
