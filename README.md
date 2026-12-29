# Individual portfolio pages — ImageWorks Creative

One page per project for the
[ImageWorks Creative portfolio](https://imageworksc.github.io/portfolio-iwc/),
set in the portfolio's own type, colour and motion. A website page carries the
project's own build, running in a frame: the whole homepage drifting down by
itself so its scroll animations play, live to the pointer after a click, and
switchable between desktop and mobile. A branding page shows the mark, the
pieces or the photographed print work, with the palette and type. A gallery
page shows a project delivered as images — screenshots, mockups, photographs —
each at its own size and opening full size.

The pages are listed on the main portfolio's grid (`portfolio-iwc`, built from
its `works/` folders); this site has no list of its own, and its root address
sends a visitor on to the portfolio. A page lives at
`https://imageworksc.github.io/individual-portfolio/<page>.html`.

The pages built by hand:

| Page | Project |
|---|---|
| [`crown-point.html`](crown-point.html) | Crown Point Construction: homepage |
| [`atlantic-sun-control.html`](atlantic-sun-control.html) | Atlantic Sun Control: homepage |
| [`silk-vision.html`](silk-vision.html) | Silk Vision: Ziplyft and entropion subpages |
| [`casey-margenau.html`](casey-margenau.html) | Casey Margenau Fine Homes & Estates: homepage |
| [`mason-dixon.html`](mason-dixon.html) | Mason Dixon Animal Emergency Hospital: homepage |
| [`highbrow-magazine.html`](highbrow-magazine.html) | Highbrow Magazine: homepage |
| [`barr-group.html`](barr-group.html) | Barr Group: homepage |
| [`wssa.html`](wssa.html) | Wine & Spirits Shippers Association: homepage |
| [`st-michaels.html`](st-michaels.html) | St. Michael's: homepage |
| [`crown-point-logo.html`](crown-point-logo.html) | Crown Point Construction: logo redesign |
| [`silk-vision-logo.html`](silk-vision-logo.html) | Silk Vision: logo and palette |
| [`wssa-logo.html`](wssa-logo.html) | WSSA: logo and palette |
| [`silk-vision-ads.html`](silk-vision-ads.html) | Silk Vision: social ad campaign |
| [`asc-logo.html`](asc-logo.html) | Atlantic Sun Control: logo redesign and animation |
| [`kmi-logo.html`](kmi-logo.html) | KMI: logo and certification badge |
| [`ziplyft-social.html`](ziplyft-social.html) | Ziplyft at Silk Vision: social media |
| [`boneal-brochure.html`](boneal-brochure.html) | Boneal: brochure |
| [`bonedge-brochure.html`](bonedge-brochure.html) | BonEDGE: brochure |
| [`boneal-wall-graphic.html`](boneal-wall-graphic.html) | Boneal: wall graphic |
| [`govdatahosting-business-cards.html`](govdatahosting-business-cards.html) | GovDataHosting: business cards and icons |
| [`silk-vision-brochure.html`](silk-vision-brochure.html) | Silk Vision: LASIK brochure |

Then 237 gallery pages, one per client and kind of work, named
`<client>-<type>.html` (`apogee-homepage.html`, `jackwax-logo.html`…) and listed
in `tools/projects.json`. They come from the "Portfolio 2026" delivery, laid out
as the portfolio's categories: Website (homepage, subpages, apps, other),
Branding (logo, brochures & print, ad design, signage & wall art) and Social
media.

"Next project" walks the hand-built pages in the order above, then the gallery
pages, and the last leads back to the first. `option-9.html`, Crown Point's old address, redirects to
`crown-point.html`.

## Files

```
*.html                one page per project (above) — written by tools/pages.py
index.html            sends the root address on to the main portfolio
css/styles.css        shared: Drupal, tokens, base, icons, wash, top row, hero,
                      chips, section, stage, CTA, motion, large screens
css/web.css           the website pages: desktop/mobile view, browser frame, live frame
css/brand.css         the branding pages: board, logos, pieces, print, palette,
                      type, lightbox, and each client's colours
js/app.js             title fit, reveal, lightbox, live frames, desktop/mobile view
tools/pages.py        writes every page from one shell
tools/projects.json   the gallery pages: lane, type, client and images
tools/embed_build.py  bundles a project's build and embeds it in its page
assets/<project>/site/   the images, fonts and video each embedded build uses
assets/brand/<project>/  the logos, pieces and photographs the branding pages show
assets/projects/<page>/  the images of each gallery page, as delivered
DESIGN.md             the design contract: tokens, type, primitives, motion
```

No build step for viewing: open any page directly, or serve the folder
(`python3 -m http.server`).

## How the code is organised

- **One shell for every page.** `tools/pages.py` holds it — the stand-in Drupal
  field, `<main id="ip-main">`, the icon sprite, the wash, the top row, the hero
  and the closing band — and each page's own data and blocks. Change a page
  there and run `python3 tools/pages.py`; don't edit the HTML by hand. It reads
  each website page's embedded build back before rewriting the page, so it
  never loses one.
- **HTML** carries structure only: no `style=` attributes and no inline
  scripts besides the embedded builds. Every icon is a `<symbol>` in the
  sprite, placed with `<svg class="ip-ic"><use href="#ip-i-…">`.
- **CSS** is a shared sheet plus one for each kind of page. Each opens with a
  table of contents and is divided into `/* ===== SECTION ===== */` blocks.
  A client's colours (swatches, the stripe under the stage) live in
  `brand.css`, not in the shared tokens.
- **JavaScript** is one file of modern syntax in an IIFE, in five parts. It
  marks state with `is-` classes and lets the stylesheets decide what they
  mean; the values it writes are measurements (the headline size when two
  lines will not fit, a live frame's width, height and scale).

## Running inside Drupal

A page is pasted into the `field--name-field-html-code` field of the
imageworkscreative.com theme (Bootstrap 3 plus the theme's own CSS). These
rules keep it rendering the same there as on staging, as on the site's other
landing pages:

- **Paste only `<main id="ip-main">`** (it includes the icon sprite and, on a
  website page, the embedded build), with the fonts from the page's `<head>`
  and the stylesheets and script from staging, absolute, with the current
  `?v=` values from the page:

  ```html
  <link rel="stylesheet" href="https://imageworksc.github.io/individual-portfolio/css/styles.css?v=…">
  <link rel="stylesheet" href="https://imageworksc.github.io/individual-portfolio/css/web.css?v=…">   <!-- or brand.css -->
  <main id="ip-main" class="ip-scope html-wrapper">…</main>
  <script src="https://imageworksc.github.io/individual-portfolio/js/app.js?v=…"></script>
  ```

- **Paths:** everything inside `<main>` that points at a file of this site is
  absolute, so it loads from staging wherever the page is shown. An embedded
  build is handed to its frame as `srcdoc`, which resolves paths against the
  page holding it; `app.js` gives it a `<base>` at the address it was itself
  loaded from, so the build's images load from staging too.
- **Everything of ours is prefixed `ip-`**: classes, ids, custom properties
  and keyframes. The theme styles `.btn`, `.lead`, `.wrap` and Bootstrap's
  `.hidden`, and defines `--navy`, `--green` and `--blue` on the field itself,
  so unprefixed names would be overridden. The tokens sit on `.ip-scope`.
- **Element rules are scoped with `:where(.ip-scope)`**. They reset the
  theme's `h1`–`h3`, `p`, list, figure and link rules inside the page only and
  never reach the site's header and footer. `:where()` adds no specificity, so
  component classes still win without `!important`.
- **Sizes are in px.** The theme sets `html { font-size: 10px }`, so any `rem`
  would shrink. Media queries are in px too.
- **`#ip-main` clears floats** and carries `html-wrapper`, the theme's opt-out
  for its link and list rules. Never use `id="main"` or the class `section`:
  the theme caps them at 975–1000px.
- **Link colours are restated on hover and focus** (top row, chips, button), so
  Bootstrap's `a:hover` can't recolour them; its focus ring shows for the
  keyboard only.
- **Overflow:** the theme hides the field's horizontal overflow; `styles.css`
  switches it to `overflow-x: clip` only when the field holds `#ip-main`.
- **The lightbox** is built inside `#ip-main`, so the page's tokens reach it.
- **`body { margin: 0 }`** is staging only, scoped to `body:has(#ip-main)`.
- No inline width patches in the field. If one seems needed, the fix belongs
  in these files.

## Testing

Before handing off, test inside a copy of the live page with the theme CSS
loaded, at 390, 768, 1440, 1920 and 2560 wide, plus 3840 and 5120. Staging
alone won't show theme conflicts. Above 2200px the page scales up with `zoom`
(1.25, 1.5, 1.85, 2.4 — the same steps as the site's other landing pages) so
it keeps its proportions on QHD, 4K and 5K displays; nothing full-screen is
sized in viewport units, which `zoom` multiplies.

Bump the versions in `tools/pages.py` (`VERSION`) whenever a stylesheet or
`app.js` changes, and rewrite the pages: Pages serves everything with
`max-age=600`, and a browser holding one file while it refetches another would
render a page unstyled.

## Publishing

GitHub Pages deploys from `main` through `.github/workflows/pages.yml`. Push
to `main` and the site rebuilds.

## Making a page for another project

1. Add the page to `WEB` or `BRAND` in `tools/pages.py`, in the place it should
   take in the "Next project" order — or, for a project delivered as images,
   add an entry to `tools/projects.json` and its images under
   `assets/projects/<page>/`.
2. For a website, embed its build (below), then run `python3 tools/pages.py`.
3. Add the project to the main portfolio: a folder under `portfolio-iwc/works/`
   with its `project.json` and its `thumbnail/` (see that repo's README).

## Embedding a project's build

The frame runs the project's real homepage, so its hovers and scroll
animations can be seen and tried. The build is not loaded from the client's
domain — a portfolio page usually may not read, or even frame, a page on
another domain — but carried inside the page itself, minified, and handed to
the frame as `srcdoc`. That makes the frame part of the page's own origin
wherever it is served, and it never touches the client's site or its
analytics.

1. Copy the build's images into `assets/<project>/site/`, keeping the folders
   they had under the build's own `assets/`.
2. Put the markers `<!-- BUILD:<name> -->` and `<!-- /BUILD:<name> -->` in the
   page (`tools/pages.py` writes them for every frame it lists).
3. Run
   `python3 tools/embed_build.py <URL or path/to/index.html> <page>.html <name> assets/<project>/site/`
   — it minifies the build, points its images at the new folder and writes it
   between the markers. Run it again whenever the build changes.

Given the build's published URL instead of a file, the script bundles it
first: the site's own stylesheets and scripts are written inline, and every
image, font and video it uses is downloaded into `assets/<project>/site/` and
the references pointed there (Font Awesome, too big to carry, is pointed at the
same version on cdnjs). `--hide "<selectors>"` hides parts of the live site in
the frame, such as a cookie banner. Analytics and tracking scripts are left
out, so portfolio visits never count in the client's reports. A page given a
local file has to be one page with its CSS and JS inline and its images under
a relative `assets/` path. Inside the frame its `#` links scroll the frame,
links to other sites open in a new tab, and its other links and its form do
nothing.
