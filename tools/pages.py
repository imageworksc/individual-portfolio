#!/usr/bin/env python3
"""Write every project page from one shell.

    python3 tools/pages.py

Each page is the same shell — the stand-in Drupal field, <main id="ip-main">,
the icon sprite, the wash, the top row, the hero and the closing band — around
its own stage and sections. PAGES lists them in the order "Next project" walks
them, and the last leads back to the first: the live websites (WEB), the
branding pages made by hand (BRAND), then the projects delivered as images
(GALLERY), which are read from tools/projects.json — one entry per page, with
its lane, type, client and images under assets/projects/<page>/.

A website page carries its project's build, minified, between
<!-- BUILD:name --> markers (tools/embed_build.py writes it). The build is read
from the page before it is rewritten and put back unchanged, so the two tools
can be run in any order.

Everything inside <main> that points at a file of this site is absolute, so
the page works unchanged when <main> is pasted into Drupal on another domain.
The stylesheet and script links in <head> stay relative for staging; the README
gives the absolute ones to paste. Bump the versions below whenever a
stylesheet or the script changes.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://imageworksc.github.io/individual-portfolio/"
PORTFOLIO = "https://imageworksc.github.io/portfolio-iwc/"
START = "https://www.imageworkscreative.com/start-a-project"
VERSION = {"styles": 20, "web": 1, "brand": 9, "app": 22}
JAKARTA = "family=Plus+Jakarta+Sans:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400"

LANES = {
    "web": ("monitor", "Web"),
    "branding": ("pennant", "Branding"),
    "social": ("megaphone", "Social and Ads"),
}

SPRITE = """  <!-- ===== ICONS =====
       Every mark on the page, drawn once on a 24px grid. Each use sets its
       own size and stroke through .ip-ic in css/styles.css. -->
  <svg class="ip-sprite" aria-hidden="true" focusable="false">
    <symbol id="ip-i-arrow-r" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>
    <symbol id="ip-i-arrow-l" viewBox="0 0 24 24"><path d="M19 12H5M11 18l-6-6 6-6"/></symbol>
    <symbol id="ip-i-arrow-cta" viewBox="0 0 24 24"><path d="M5 12h14M12 5l7 7-7 7"/></symbol>
    <symbol id="ip-i-monitor" viewBox="0 0 24 24"><rect x="2.5" y="4" width="19" height="14" rx="2"/><path d="M8 21h8M12 18v3"/></symbol>
    <symbol id="ip-i-phone" viewBox="0 0 24 24"><rect x="6.5" y="2.5" width="11" height="19" rx="2"/><path d="M11 18.5h2"/></symbol>
    <symbol id="ip-i-pennant" viewBox="0 0 24 24"><path d="M5 21V3M5 4l15 5.5L5 15"/></symbol>
    <symbol id="ip-i-megaphone" viewBox="0 0 24 24"><path d="M15 4.5 7 9.5H4.5A1.5 1.5 0 0 0 3 11v2a1.5 1.5 0 0 0 1.5 1.5H7l8 5z"/><path d="M18.5 9.2a4.2 4.2 0 0 1 0 5.6"/></symbol>
    <symbol id="ip-i-close" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></symbol>
  </svg>
"""

WASH = """
  <!-- ===== WASH ===== -->
  <div class="ip-wash" aria-hidden="true">
    <span class="ip-wash__g"></span>
    <span class="ip-wash__b"></span>
    <span class="ip-wash__s"></span>
  </div>
"""

CTA = f"""
  <!-- ===== CTA ===== -->
  <section class="ip-cta" aria-labelledby="ip-cta-title">
    <div class="ip-cta__in">
      <h2 class="ip-cta__title" id="ip-cta-title">Have a project in mind?</h2>
      <p class="ip-cta__lead">Whether you need a brand or a website that moves, our senior team handles it start to finish — all under one roof.</p>
      <a class="ip-cta__btn" href="{START}">Get started today<svg class="ip-ic" aria-hidden="true"><use href="#ip-i-arrow-cta"/></svg></a>
    </div>
  </section>
"""


def asset(path):
    return SITE + path


def icon(name, small=False):
    cls = "ip-ic ip-ic--sm" if small else "ip-ic"
    return f'<svg class="{cls}" aria-hidden="true"><use href="#ip-i-{name}"/></svg>'


def delay(i):
    return f" ip-rv-d{i % 4}" if i % 4 else ""


# ---------- the shell ----------

def page_html(p, nxt, body, builds=""):
    fonts = "&".join([JAKARTA] + p.get("fonts", []))
    sheet = "web" if p["kind"] == "web" else "brand"
    brand = f" ip-brand--{p['brand']}" if p.get("brand") else ""
    lane_icon, lane = LANES[p["lane"]]
    chips = "\n".join(f'        <span class="ip-chip">{c}</span>' for c in p["chips"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{p['title']} — Portfolio — ImageWorks Creative</title>
  <meta name="description" content="{p['desc']}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?{fonts}&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="css/styles.css?v={VERSION['styles']}">
  <link rel="stylesheet" href="css/{sheet}.css?v={VERSION[sheet]}">
</head>
<body>

<!-- Staging stand-in for the Drupal field the page is pasted into. In Drupal,
     paste only the main element (#ip-main) and the stylesheet and script
     links: see README, Running inside Drupal. -->
<div class="field--name-field-html-code">
<main id="ip-main" class="ip-scope html-wrapper{brand}">

{SPRITE}{WASH}
  <!-- ===== TOP ROW ===== -->
  <nav class="ip-top" aria-label="Portfolio navigation">
    <div class="ip-wrap">
      <a class="ip-back" href="{PORTFOLIO}">{icon('arrow-l')}Back to portfolio</a>
      <a class="ip-fwd" href="{asset(nxt)}">Next project{icon('arrow-r')}</a>
    </div>
  </nav>

  <!-- ===== HERO: the lane, the name and the project ===== -->
  <header class="ip-hero">
    <div class="ip-hero__in">
      <div class="ip-chips">
        <a class="ip-chip ip-chip--on" href="{PORTFOLIO}">{icon(lane_icon, True)}{lane}</a>
{chips}
      </div>
      <h1 class="ip-title" data-lines="2">{p['name']}</h1>
      <p class="ip-hero__lead"><strong>Project:</strong> {p['project']}</p>
    </div>
  </header>
{body}{CTA}{builds}
</main>
</div>

<script src="js/app.js?v={VERSION['app']}"></script>
</body>
</html>
"""


# ---------- website pages ----------

def web_body(p):
    figs = []
    for url, build, title, caption in p["frames"]:
        cap = f"\n        <figcaption>{caption}</figcaption>" if caption else ""
        figs.append(f"""      <figure class="ip-live ip-rv">
        <div class="ip-browser">
          <div class="ip-browser__bar" aria-hidden="true"><i></i><i></i><i></i><span class="ip-browser__url">{url}</span></div>
          <div class="ip-live__view">
            <iframe data-build="{build}" title="{title}" tabindex="-1"></iframe>
            <button type="button" class="ip-live__on"><span class="ip-live__chip">Click to try it</span></button>
          </div>
        </div>{cap}
      </figure>""")
    return f"""
  <!-- ===== STAGE: the site itself, live =====
       The build runs inside the frame. Until it is clicked it drifts down the
       page by itself (app.js, LIVE), so its scroll animations play; a click
       hands it the pointer, and leaving the frame hands it back. -->
  <div class="ip-stage">
    <div class="ip-wrap">
      <div class="ip-view" role="group" aria-label="View the site on">
        <button type="button" class="ip-chip ip-chip--on" data-view="desktop" aria-pressed="true">{icon('monitor', True)}Desktop</button>
        <button type="button" class="ip-chip" data-view="mobile" aria-pressed="false">{icon('phone', True)}Mobile</button>
      </div>
{chr(10).join(figs)}
    </div>
  </div>
"""


def read_builds(p):
    """The page's embedded builds, read back from the page on disk."""
    names = [f[1] for f in p["frames"]]
    for src in [p["file"]] + p.get("was", []):
        path = os.path.join(ROOT, src)
        if not os.path.exists(path):
            continue
        h = open(path, encoding="utf-8").read()
        blocks = []
        for name in names:
            m = re.search(rf"<!-- BUILD:{name} -->(.*?)<!-- /BUILD:{name} -->", h, re.S)
            if not m:
                break
            blocks.append(f"  <!-- BUILD:{name} -->\n  {m.group(1).strip()}\n  <!-- /BUILD:{name} -->")
        if len(blocks) == len(names):
            return f"""
  <!-- ===== THE BUILD =====
       {p['build_note']}, minified, for the frames above (app.js, LIVE).
       Written by tools/embed_build.py — run it again rather than editing. -->
{chr(10).join(blocks)}
"""
    sys.exit(f"{p['file']}: no embedded build for {', '.join(names)} — run tools/embed_build.py first")


WEB = [
    dict(file="crown-point.html", was=["option-9.html"], title="Crown Point Construction",
         desc="A homepage for an owner-led remodeling and custom home builder in St. Petersburg, Florida — web design by ImageWorks Creative.",
         name="Crown Point Construction", project="Custom website design.",
         frames=[("crownpointconstruction.com", "crownpoint", "Crown Point Construction homepage, live", None)],
         build_note="Crown Point's homepage"),
    dict(file="atlantic-sun-control.html", title="Atlantic Sun Control",
         desc="A homepage for a window film contractor serving Northern Virginia, Maryland and Washington, D.C. — web design by ImageWorks Creative.",
         name="Atlantic Sun Control", project="Custom website design.",
         frames=[("atlanticsun.net", "asc", "Atlantic Sun Control homepage, live", None)],
         build_note="Atlantic Sun Control's homepage"),
    dict(file="silk-vision.html", title="Silk Vision &amp; Surgical Center",
         desc="Two treatment subpages — Ziplyft and entropion — for an eye care practice in Northern Virginia — web design by ImageWorks Creative.",
         name="Silk Vision &amp; Surgical Center", project="Custom subpage design.",
         frames=[("silkvision.net/ziplyft", "svziplyft", "Silk Vision Ziplyft subpage, live", "Ziplyft"),
                 ("silkvision.net/entropion", "sventropion", "Silk Vision entropion subpage, live", "Entropion")],
         build_note="Silk Vision's Ziplyft and entropion subpages"),
    dict(file="casey-margenau.html", title="Casey Margenau Fine Homes &amp; Estates",
         desc="A luxury real estate homepage for Northern Virginia's top-producing team — web design by ImageWorks Creative.",
         name="Casey Margenau Fine Homes &amp; Estates", project="Custom website design.",
         frames=[("caseymargenau.com", "casey", "Casey Margenau homepage, live", None)],
         build_note="Casey Margenau's homepage"),
    dict(file="mason-dixon.html", title="Mason Dixon Animal Emergency Hospital",
         desc="A homepage for a 24/7 emergency veterinary hospital in Shrewsbury, Pennsylvania — web design by ImageWorks Creative.",
         name="Mason Dixon Animal Emergency Hospital", project="Custom website design.",
         frames=[("masondixonveter.com", "masondixon", "Mason Dixon Animal Emergency Hospital homepage, live", None)],
         build_note="Mason Dixon's homepage"),
    dict(file="highbrow-magazine.html", title="Highbrow Magazine",
         desc="A homepage for an online magazine of arts, culture, news, travel and food — web design by ImageWorks Creative.",
         name="Highbrow Magazine", project="Custom website design.",
         frames=[("highbrowmagazine.com", "highbrow", "Highbrow Magazine homepage, live", None)],
         build_note="Highbrow Magazine's homepage"),
    dict(file="barr-group.html", title="Barr Group",
         desc="A homepage for an expert witness search firm serving attorneys in technical litigation — web design by ImageWorks Creative.",
         name="Barr Group", project="Custom website design.",
         frames=[("barrgroup.com", "barrgroup", "Barr Group homepage, live", None)],
         build_note="Barr Group's homepage"),
    dict(file="wssa.html", title="Wine &amp; Spirits Shippers Association",
         desc="A homepage for North America's oldest shippers' association, serving importers, exporters and distributors in the alcohol beverage industry — web design by ImageWorks Creative.",
         name="Wine &amp; Spirits Shippers Association", project="Custom website design.",
         frames=[("wssa.com", "wssa", "WSSA homepage, live", None)],
         build_note="WSSA's homepage"),
    dict(file="st-michaels.html", title="St. Michael&rsquo;s",
         desc="A homepage for a service-disabled veteran-owned firm in back office management for government agencies — web design by ImageWorks Creative.",
         name="St. Michael&rsquo;s", project="Custom website design.",
         frames=[("stmichaelsinc.com", "stmichaels", "St. Michael's homepage, live", None)],
         build_note="St. Michael's homepage"),
]
for _p in WEB:
    _p.update(kind="web", lane="web", chips=["Website design", "Interactions"])


# ---------- branding pages: the blocks ----------

def board(light, dark, alt_light, alt_dark, dark_class="", size=None):
    wh = f' width="{size[0]}" height="{size[1]}"' if size else ""
    cls = f' class="{dark_class}"' if dark_class else ""
    return f"""
  <!-- ===== STAGE: the mark, on white and on the brand's dark ===== -->
  <div class="ip-stage">
    <div class="ip-wrap">
      <div class="ip-board">
        <div class="ip-board__panel ip-board__panel--light">
          <img src="{asset(light)}"{wh} alt="{alt_light}">
        </div>
        <div class="ip-board__panel ip-board__panel--dark">
          <img src="{asset(dark)}"{wh}{cls} alt="{alt_dark}">
        </div>
        <span class="ip-board__stripe" aria-hidden="true"><i></i><i></i><i></i></span>
      </div>
    </div>
  </div>
"""


def board_pieces(comment, items):
    """items: (src, alt) — three pieces side by side."""
    imgs = "\n".join(f'        <img src="{asset(src)}" width="1080" height="1080" alt="{alt}">' for src, alt in items)
    return f"""
  <!-- ===== STAGE: {comment} ===== -->
  <div class="ip-stage">
    <div class="ip-wrap">
      <div class="ip-board ip-board--pieces">
{imgs}
        <span class="ip-board__stripe" aria-hidden="true"><i></i><i></i><i></i></span>
      </div>
    </div>
  </div>
"""


def logos(label, items, cols="", symbol=False):
    """items: (src, ground, caption, alt, img class)"""
    figs = []
    for i, (src, ground, cap, alt, extra) in enumerate(items):
        cls = f' class="{extra}"' if extra else ""
        sym = " ip-logo--symbol" if symbol else ""
        figs.append(f'        <figure class="ip-rv{delay(i)}"><div class="ip-logo ip-logo--{ground}{sym}">'
                    f'<img src="{asset(src)}"{cls} alt="{alt}" loading="lazy"></div><figcaption>{cap}</figcaption></figure>')
    grid = "ip-logos" + "".join(f" ip-logos--{c}" for c in cols.split())
    return f"""
  <!-- ===== {label.upper()} ===== -->
  <section class="ip-section">
    <div class="ip-wrap">
      <h2 class="ip-label ip-rv"><span class="ip-eyebrow">{label}</span></h2>
      <div class="{grid}">
{chr(10).join(figs)}
      </div>
    </div>
  </section>
"""


def pieces(label, items, cols=""):
    """items: (src, caption, alt, w, h) — shots that open full size."""
    out = (f'      <h2 class="ip-label ip-label--light ip-rv"><span class="ip-eyebrow">{label}</span></h2>\n'
           f'      <div class="ip-pieces{" ip-pieces--" + cols if cols else ""}">\n')
    for i, (src, cap, alt, w, h) in enumerate(items):
        out += (f'        <figure class="ip-shot ip-rv{delay(i)}">\n'
                f'          <button type="button" class="ip-shot__frame" data-zoom="{asset(src)}" aria-label="Open {cap} full size">'
                f'<img src="{asset(src)}" width="{w}" height="{h}" alt="{alt}" loading="lazy"></button>\n'
                f'          <figcaption>{cap}</figcaption>\n'
                f'        </figure>\n')
    return out + "      </div>\n"


def band(comment, body):
    return f"""
  <!-- ===== {comment} ===== -->
  <section class="ip-section ip-band">
    <div class="ip-wrap">
{body}    </div>
  </section>
"""


def palette(swatches, type_card=None):
    sw = "\n".join(
        f'          <div class="ip-swatch"><i class="ip-sw-{c}{" is-light" if light else ""}"></i><b>{n}</b><span>{hx}</span></div>'
        for c, n, hx, light in swatches)
    if type_card:
        face, cls, weights, meta = type_card
        w = "\n".join(f'            <span class="ip-fw-{fw}">{nm}</span>' for fw, nm in weights)
        card = f"""
        <div class="ip-type ip-type--{cls} ip-rv ip-rv-d1">
          <div class="ip-type__aa ip-fw-{weights[0][0]}" aria-hidden="true">Aa</div>
          <div class="ip-type__name">{face}</div>
          <div class="ip-type__meta">{meta}</div>
          <div class="ip-type__weights">
{w}
          </div>
        </div>"""
    else:
        card = ""
    label = "Palette &amp; type" if type_card else "Palette"
    solo = "" if type_card else " ip-palette--solo"
    return f"""
  <!-- ===== {"PALETTE & TYPE" if type_card else "PALETTE"} ===== -->
  <section class="ip-section">
    <div class="ip-wrap">
      <h2 class="ip-label ip-rv"><span class="ip-eyebrow">{label}</span></h2>
      <div class="ip-palette{solo}">
        <div class="ip-swatches ip-rv">
{sw}
        </div>{card}
      </div>
    </div>
  </section>
"""


def print_stage(img, w, h, label, alt):
    return f"""
  <!-- ===== STAGE: the piece, opened full size ===== -->
  <div class="ip-stage">
    <div class="ip-wrap">
      <figure class="ip-shot ip-print">
        <button type="button" class="ip-shot__frame" data-zoom="{asset(img)}" aria-label="Open the {label} full size"><img src="{asset(img)}" width="{w}" height="{h}" alt="{alt}"></button>
      </figure>
    </div>
  </div>
"""


# ---------- branding pages ----------

C = "assets/brand/crownpoint/"
S = "assets/brand/silkvision/"
W = "assets/brand/wssa/"
A = "assets/brand/silkvision-ads/"
X = "assets/brand/asc/"
K = "assets/brand/kmi/"
Z = "assets/brand/ziplyft-social/"
PR = "assets/brand/print/"

ADS = [(key, label, [(f"{key}1-pterigion", "Pterygium treatment"), (f"{key}2-lasik", "LASIK"), (f"{key}3-rle", "Refractive lens exchange")])
       for key, label in (("a", "Layout A"), ("b", "Layout B"), ("c", "Layout C"))]
BADGES = [("badge.png", "Round"), ("badge-2027-a.png", "2027 · A"), ("badge-2027-b.png", "2027 · B"),
          ("badge-2027-c.png", "2027 · C"), ("badge-2027-d.png", "2027 · D"), ("badge-2027-e.png", "2027 · E")]

BRAND = [
    dict(file="crown-point-logo.html", brand="crown", fonts=["family=Inter:wght@400;600"],
         title="Crown Point Construction logo",
         desc="A logo redesign for Crown Point Construction, a St. Petersburg general contractor: the name spelled out in full beside the orange crown, a badge and a crown symbol, on light and dark — by ImageWorks Creative.",
         chips=["Logo design", "Symbol"], name="Crown Point Construction", project="Logo redesign.",
         body=lambda: board(C + "crown-point-option-1-badge-light.svg", C + "crown-point-option-1-badge-dark.svg",
                            "The Crown Point Construction logo on white: the orange badge with the crown, beside CROWN POINT in semibold and CONSTRUCTION in regular.",
                            "The same logo on black, the name in white.")
         + logos("Logo", [
             (C + "crown-point-option-1-badge-light.svg", "white", "Badge, on light", "The logo with the badge, for light grounds.", ""),
             (C + "crown-point-option-1-crown-light.svg", "white", "Crown, on light", "The logo with the crown on its own, for light grounds.", ""),
             (C + "crown-point-option-1-badge-dark.svg", "dark", "Badge, on dark", "The logo with the badge, for dark grounds.", ""),
             (C + "crown-point-option-1-crown-dark.svg", "dark", "Crown, on dark", "The logo with the crown on its own, for dark grounds.", "")])
         + logos("Symbols", [
             (C + "crown-point-symbol-badge.svg", "white", "Badge", "The symbol: the white crown in the orange badge.", ""),
             (C + "crown-point-symbol-crown.svg", "white", "Crown", "The symbol: the orange crown on its own.", "")], cols="2", symbol=True)
         + palette([("crown-orange", "Crown Orange", "#FD673D", False), ("crown-ink", "Ink Black", "#0B0B0B", False), ("white", "White", "#FFFFFF", True)],
                   ("Inter", "inter", [("600", "SemiBold"), ("400", "Regular")], "CROWN POINT in SemiBold, CONSTRUCTION in Regular"))),
    dict(file="silk-vision-logo.html", brand="silk", fonts=["family=Poppins:wght@400;500;600;700"],
         title="Silk Vision logo",
         desc="The Silk Vision & Surgical Center logo on light and dark, with the brand's blue, plum and type — by ImageWorks Creative.",
         chips=["Logo", "Brand palette"], name="Silk Vision", project="Logo and brand palette.",
         body=lambda: board(S + "logo.png", S + "logo.png",
                            "The Silk Vision & Surgical Center logo in its blue and grey, on white.",
                            "The same logo in white, on navy.", "ip-white", (2001, 494))
         + logos("Logo", [
             (S + "logo.png", "white", "Full colour", "Full-colour logo on white.", ""),
             (S + "logo.png", "mist", "On a tint", "Full-colour logo on a pale grey ground.", ""),
             (S + "logo.png", "c1", "White, on blue", "All-white logo on the brand blue.", "ip-white"),
             (S + "logo.png", "c3", "White, on plum", "All-white logo on plum.", "ip-white")])
         + palette([("silk-blue", "Brand Blue", "#005894", False), ("silk-navy", "Deep Navy", "#013559", False),
                    ("silk-plum", "Plum", "#800080", False), ("silk-grey", "Silver", "#8B9DA1", False)],
                   ("Poppins", "poppins", [("600", "SemiBold"), ("500", "Medium"), ("400", "Regular")], "Titles and buttons, with Inter for text"))),
    dict(file="wssa-logo.html", brand="wssa",
         title="WSSA logo",
         desc="The Wine & Spirits Shippers Association logo on light and dark, with its navy and orange — by ImageWorks Creative.",
         chips=["Logo", "Brand palette"], name="Wine &amp; Spirits Shippers Association", project="Logo and brand palette.",
         body=lambda: board(W + "logo.png", W + "logo.png",
                            "The WSSA logo: the letters in navy with an orange bottle, over Wine &amp; Spirits Shippers Association.",
                            "The same logo in white, on navy.", "ip-white", (748, 305))
         + logos("Logo", [
             (W + "logo.png", "white", "Full colour", "Full-colour logo on white.", ""),
             (W + "logo.png", "mist", "On a tint", "Full-colour logo on a pale grey ground.", ""),
             (W + "logo.png", "dark", "White, on navy", "All-white logo on navy.", "ip-white"),
             (W + "logo.png", "c3", "White, on orange", "All-white logo on orange.", "ip-white")])
         + palette([("wssa-navy", "Navy", "#233146", False), ("wssa-orange", "Orange", "#F0981F", False), ("white", "White", "#FFFFFF", True)])),
    dict(file="silk-vision-ads.html", brand="silk", fonts=["family=Poppins:wght@300;600;700"],
         title="Silk Vision ads",
         desc="A Spanish-language social ad campaign for Silk Vision & Surgical Center: three treatments in three layouts, 1080 × 1080 — by ImageWorks Creative.",
         chips=["Ad design", "Social"], name="Silk Vision", project="Social ad campaign, in Spanish.",
         body=lambda: board_pieces("one ad from each layout, side by side", [
             (A + "a1-pterigion.jpg", "Layout A: pterygium treatment, “Tratamiento de pterigión (carnosidad)”, over a photo of an eye exam."),
             (A + "b2-lasik.jpg", "Layout B: LASIK vision correction."),
             (A + "c3-rle.jpg", "Layout C: refractive lens exchange.")])
         + band("THE CAMPAIGN: three layouts, each across the three treatments", "".join(
             pieces(label, [(f"{A}{fn}.jpg", cap, f"{label}, {cap}.", 1080, 1080) for fn, cap in items]) for _, label, items in ADS))
         + palette([("silk-blue", "Brand Blue", "#005894", False), ("silk-navy", "Deep Navy", "#013559", False),
                    ("silk-plum", "Plum", "#800080", False), ("white", "White", "#FFFFFF", True)],
                   ("Poppins", "poppins", [("700", "Bold"), ("600", "SemiBold"), ("300", "Light")], "Headlines, labels and the location line"))),
    dict(file="asc-logo.html", brand="asc", fonts=["family=Figtree:wght@600"],
         title="Atlantic Sun Control logo",
         desc="A new logo for Atlantic Sun Control, a window film installer: the sun rising over the Atlantic in bands that read as reflection and as layers of film, beside the name in Figtree — with its symbol and its animation. By ImageWorks Creative.",
         chips=["Logo design", "Animation"], name="Atlantic Sun Control", project="Logo redesign.",
         body=lambda: board(X + "logo-light.svg", X + "logo-dark.svg",
                            "The Atlantic Sun Control logo on white: an orange sun over horizontal bands, beside Atlantic Sun Control in two lines.",
                            "The same logo on ink, the name in white.")
         + logos("Logo", [
             (X + "logo-light.svg", "white", "Logo, on light", "The logo for light grounds.", ""),
             (X + "logo-dark.svg", "dark", "Logo, on dark", "The logo for dark grounds.", ""),
             (X + "symbol-light.svg", "white", "Symbol, on light", "The symbol: the sun over the bands.", ""),
             (X + "symbol-dark.svg", "dark", "Symbol, on dark", "The symbol for dark grounds.", "")])
         + logos("In motion", [
             (X + "logo-animated-light.svg", "white", "The sun rises, then the bands appear", "The animated logo on white: the sun rises over the horizon, the bands appear one by one, then the name.", ""),
             (X + "logo-animated-dark.svg", "dark", "The same, on dark", "The animated logo on ink.", "")], cols="2 wide")
         + palette([("asc-orange", "Orange", "#E8540A", False), ("asc-ink", "Ink", "#1E2129", False), ("white", "White", "#FFFFFF", True)],
                   ("Figtree", "figtree", [("600", "SemiBold")], "Atlantic Sun Control, set on two lines"))),
    dict(file="kmi-logo.html", brand="kmi",
         title="KMI logo and badge",
         desc="A logo and a certification badge for the International Knowledge Management Institute: the KMI wordmark under an arc, and the Certified AI & KM Professional badge, round and hexagonal — by ImageWorks Creative.",
         chips=["Logo design", "Badge"], name="International Knowledge Management Institute", project="Logo and certification badge.",
         body=lambda: board(K + "logo.png", K + "logo.png",
                            "The KMI logo in indigo: the letters KMI under a sweeping arc, over Certified AI &amp; KM Professional.",
                            "The same logo in white, on indigo.", "ip-white", (1600, 736))
         + logos("Logo", [
             (K + "logo.png", "white", "Logo", "The KMI logo, the line under it in one row.", ""),
             (K + "logo-2.png", "white", "Version 2", "A second version of the logo.", ""),
             (K + "logo-option-1.png", "white", "Option 1", "Option 1: the line set in two rows.", ""),
             (K + "logo-option-2.png", "white", "Option 2", "Option 2.", "")])
         + logos("Certification badge", [(K + f, "white", cap, f"The Certified AI &amp; KM Professional badge, {cap}.", "") for f, cap in BADGES],
                 cols="3", symbol=True)
         + palette([("kmi-indigo", "Indigo", "#281E69", False), ("kmi-navy", "Navy", "#0E2D8A", False),
                    ("kmi-orange", "Orange", "#F5781E", False), ("white", "White", "#FFFFFF", True)])),
    dict(file="ziplyft-social.html", brand="zip", lane="social", fonts=["family=Poppins:wght@400;500;600;700"],
         title="Ziplyft social media",
         desc="Instagram carousels and posts launching Ziplyft, a minimally invasive eyelid lift, at Silk Vision & Surgical Center, in Silk Vision's blue. By ImageWorks Creative.",
         chips=["Carousels", "Posts"], name="Ziplyft", project="Social media for Silk Vision&rsquo;s Ziplyft launch.",
         body=lambda: board_pieces("one carousel, its three pages side by side", [
             (Z + "silk-carousel-2-page-1.jpg", "Carousel page 1: Meet Ziplyft, beside a close-up of an eyelid."),
             (Z + "silk-carousel-2-page-2.jpg", "Carousel page 2: Real Patient Results, before and after."),
             (Z + "silk-carousel-2-page-3.jpg", "Carousel page 3: Lift Your Expectations, two patient quotes.")])
         + band("THE POSTS: opened full size",
                pieces("Carousel", [
                    (Z + "silk-carousel-1-page-2.jpg", "Designed for real life", "Designed for Real Life. Real Results: minimally invasive, quick recovery, natural results.", 1080, 1080),
                    (Z + "silk-carousel-2-page-1.jpg", "Meet Ziplyft", "Meet Ziplyft: minimal bruising, no sutures, minimal bleeding, faster recovery.", 1080, 1080),
                    (Z + "silk-carousel-2-page-2.jpg", "Real patient results", "Real Patient Results: two patients, before and after.", 1080, 1080),
                    (Z + "silk-carousel-2-page-3.jpg", "Lift your expectations", "Lift Your Expectations: two patient quotes.", 1080, 1080)], "4")
                + pieces("Now offering", [
                    (Z + "silk-now-offering.jpg", "Now offering · A", "Now offering Ziplyft: before and after stacked, benefits down the side.", 1080, 1080),
                    (Z + "silk-now-offering-b.jpg", "Now offering · B", "Now offering Ziplyft: before and after side by side, benefits along the foot.", 1080, 1080)], "2"))
         + palette([("silk-navy", "Deep Navy", "#013559", False), ("zip-sky", "Sky", "#35A7E0", False), ("white", "White", "#FFFFFF", True)],
                   ("Poppins", "poppins", [("600", "SemiBold"), ("500", "Medium"), ("400", "Regular")], "Titles, with Inter for text"))),
    dict(file="boneal-brochure.html", brand="print",
         title="Boneal brochure",
         desc="A brochure for Boneal, a manufacturing and logistics company: Make. Manage. Move. — by ImageWorks Creative.",
         chips=["Print", "Brochure"], name="Boneal", project="Brochure.",
         body=lambda: print_stage(PR + "boneal-brochure.jpg", 1000, 750, "brochure",
                                  "The Boneal brochure standing open on a grey ground: a cover of photo tiles in blue, and the line Make. Manage. Move.")),
    dict(file="bonedge-brochure.html", brand="print",
         title="BonEDGE brochure",
         desc="A brochure for BonEDGE, Boneal's supply chain service: Take command of your supply chain — by ImageWorks Creative.",
         chips=["Print", "Brochure"], name="BonEDGE", project="Brochure.",
         body=lambda: print_stage(PR + "boneal-bonedge-brochure.jpg", 1000, 675, "brochure",
                                  "BonEDGE brochure pages fanned out: Take command of your supply chain, over photos of logistics work.")),
    dict(file="boneal-wall-graphic.html", brand="print",
         title="Boneal wall graphic",
         desc="An office wall graphic for Boneal: hexagons of photography around Complex problems, Integration and Aerospace & Defense — by ImageWorks Creative.",
         chips=["Print", "Signage"], name="Boneal", project="Wall graphic.",
         body=lambda: print_stage(PR + "boneal-wall-graphic.jpg", 1000, 750, "wall graphic",
                                  "A Boneal wall graphic in a meeting room: a field of hexagons, some holding photos, around the words Complex Problems, Integration and Aerospace &amp; Defense.")),
    dict(file="govdatahosting-business-cards.html", brand="print",
         title="GovDataHosting business cards",
         desc="Business cards for GovDataHosting, a FedRAMP-authorized cloud host for government, with its set of service icons — by ImageWorks Creative.",
         chips=["Print", "Business cards", "Icons"], name="GovDataHosting", project="Business cards and icons.",
         body=lambda: print_stage(PR + "govdatahosting-business-cards.webp", 1000, 667, "business cards",
                                  "GovDataHosting business cards, front and back, in orange and blue: FedRAMP JAB Authorized, High Impact Level.")
         + logos("Icons", [
             (PR + "gdh-icon-govdatahosting-cloud-platform.svg", "white", "Cloud platform", "Icon: a cloud with a check mark, in blue and orange.", ""),
             (PR + "gdh-icon-aws-govcloud-infrastructure.svg", "white", "AWS GovCloud", "Icon: a cloud on a screen, in blue and orange.", ""),
             (PR + "gdh-icon-microsoft-azure-government.svg", "white", "Azure Government", "Icon: two stacked panels with an arrow, in blue and orange.", "")],
             cols="3", symbol=True)),
    dict(file="silk-vision-brochure.html", brand="silk",
         title="Silk Vision LASIK brochure",
         desc="A tri-fold LASIK brochure for Silk Vision & Surgical Center: What's the real cost of LASIK? — by ImageWorks Creative.",
         chips=["Print", "Brochure"], name="Silk Vision", project="LASIK tri-fold brochure.",
         body=lambda: print_stage(PR + "silk-vision-lasik-brochure.jpg", 1000, 698, "brochure",
                                  "The Silk Vision LASIK tri-fold, open and closed: a smiling couple on the cover, the laser and the surgeon inside, and the question What's the real cost of LASIK?")),
]
for _p in BRAND:
    _p.setdefault("lane", "branding")
    _p["kind"] = "brand"

# ---------- gallery pages: a project shown as its images ----------
# tools/projects.json lists them: the work delivered as images (screenshots,
# mockups, photographs), one page per client and kind of work. Each image is
# shown at its own size, one under the other, and opens full size.

def gallery_body(p):
    n = len(p["images"])
    figs = []
    for i, img in enumerate(p["images"]):
        alt = f"{p['type']} for {p['name']}" + (f", {i + 1} of {n}" if n > 1 else "")
        reveal = f' class="ip-shot ip-rv"' if i else ' class="ip-shot"'
        lazy = ' loading="lazy"' if i else ""
        figs.append(f'      <figure{reveal}>\n'
                    f'        <button type="button" class="ip-shot__frame" data-zoom="{asset(img["src"])}" aria-label="Open {alt} full size">'
                    f'<img src="{asset(img["src"])}" width="{img["w"]}" height="{img["h"]}" alt="{alt}"{lazy}></button>\n'
                    f'      </figure>')
    return f"""
  <!-- ===== STAGE: the work, each image opened full size ===== -->
  <div class="ip-stage">
    <div class="ip-wrap ip-gallery">
{chr(10).join(figs)}
    </div>
  </div>
"""


GALLERY = []
for _g in json.load(open(os.path.join(ROOT, "tools", "projects.json"), encoding="utf-8")):
    _name = _g["name"].replace("&", "&amp;")
    _type = _g["type"].replace("&", "&amp;")
    GALLERY.append(dict(
        file=_g["file"], kind="gallery", lane=_g["lane"], images=_g["images"],
        title=f"{_name} {_type.lower()}",
        desc=f"{_type} for {_name} — by ImageWorks Creative.",
        chips=[_type], name=_name, type=_g["type"], project=_g["project"],
    ))

PAGES = WEB + BRAND + GALLERY

# Old addresses that must keep working, and the page each now is.
MOVED = {"option-9.html": "crown-point.html"}


def redirect_html(to):
    url = asset(to)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Moved</title>
  <meta name="robots" content="noindex">
  <link rel="canonical" href="{url}">
  <meta http-equiv="refresh" content="0; url={url}">
  <script>location.replace("{url}");</script>
</head>
<body>
  <p><a href="{url}">This page has moved.</a></p>
</body>
</html>
"""


def main():
    pages = []
    for i, p in enumerate(PAGES):
        nxt = PAGES[(i + 1) % len(PAGES)]["file"]
        if p["kind"] == "web":
            html = page_html(p, nxt, web_body(p), read_builds(p))
        elif p["kind"] == "gallery":
            html = page_html(p, nxt, gallery_body(p))
        else:
            html = page_html(p, nxt, p["body"]())
        pages.append((p["file"], html))
    for name, html in pages:
        with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
            f.write(html)
    for old, new in MOVED.items():
        with open(os.path.join(ROOT, old), "w", encoding="utf-8") as f:
            f.write(redirect_html(new))
    print(f"wrote {len(pages)} pages and {len(MOVED)} redirect")


if __name__ == "__main__":
    main()
