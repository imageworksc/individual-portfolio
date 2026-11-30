# DESIGN.md — Individual portfolio pages

The visual contract for the project pages in this repo. Every value was read
from the live portfolio at https://imageworksc.github.io/portfolio-iwc/ and
confirmed in a real browser at 390, 1440 and 3840 px. Nothing in the pages may
use a colour, size or motion value that is not on this sheet, except a
client's own colours and faces, which `css/brand.css` keeps apart.

All names are prefixed `ip-` (see README, Running inside Drupal).

## 1. Tokens

Set on `.ip-scope` (`css/styles.css`, TOKENS).

| Token | Value | Use |
|---|---|---|
| `--ip-navy` | `#143C66` | links, chip fill, item heads |
| `--ip-blue` | `#1266B5` | the page headline, eyebrows |
| `--ip-green` | `#80C34A` | CTA button, link hover, focus ring |
| `--ip-ink` | `#333E46` | body text |
| `--ip-muted` | `#4A5E72` | lead copy, captions |
| `--ip-muted-2` | `#7C8CA0` | small labels, the browser's address |
| `--ip-card-bg` | `#EDF1F7` | frame and tile ground |
| `--ip-line` | `rgba(20,60,102,.10)` | hairlines |
| `--ip-r` / `--ip-r-card` | `2px` / `8px` | controls and chips / frames and tiles |
| `--ip-shadow-card` | `inset 0 0 0 1px rgba(20,60,102,.04), 0 4px 20px rgba(9,40,80,.04)` | resting |
| `--ip-shadow-card-hover` | `inset 0 0 0 1px rgba(20,60,102,.05), 0 10px 30px rgba(9,40,80,.07)` | lifted 6px |
| `--ip-cta-band` | `linear-gradient(135deg, #1266b5, #0a2c4d)` | closing band, the blue band |
| `--ip-ease` | `cubic-bezier(.16,.84,.44,1)` | the button lift |
| `--ip-ease-out` | `cubic-bezier(.2,.75,.25,1)` | entrance and reveal |

A branding page sets its client's colours on `#ip-main` (`ip-brand--<client>`):
`--ip-brand-dark` (the reversed mark's ground) and `--ip-brand-1..3` (the
stripe under the stage).

## 2. Type

Family: `'Plus Jakarta Sans'`, 400–800, from Google Fonts; antialiased,
`line-height: 1.65`.

| Step | Size | Weight / leading / tracking | Used for |
|---|---|---|---|
| `--ip-step-3` | `clamp(32px, 4.2vw, 48px)` | 800 / 1.12 / -.8px, blue | page headline (two lines at most) |
| `--ip-step-2` | `clamp(26px, 3vw, 38px)` | 800 / 1.15 / -.5px | the CTA's title |
| `--ip-step-1` | `18px` | 400 / 1.75, muted | lead copy, max-width 720px |
| `--ip-step-0` | `clamp(15.5px, .25vw + 15px, 17px)` | 400 / 1.65, ink | body |
| `--ip-step-sm` | `14px` | 600–700 | links, captions |

A client's face (Inter, Poppins, Figtree) is loaded only for its specimen card
and never used for page chrome.

## 3. Layout

- Content measure `1160px` (`--ip-wrap`), lead copy `720px` (`--ip-measure`).
- Section padding `clamp(56px, 7vw, 96px)` vertical, 24px horizontal (16px
  under 720px). Grid gap `28px`.

## 4. Primitives

| Primitive | Anatomy | States |
|---|---|---|
| `.ip-chip` | 30px high, 0 12px, 2px radius, frosted white ring, 13px 600 muted | `--on`: navy fill, white text; links and buttons: navy text on `rgba(20,60,102,.07)` on hover |
| `.ip-eyebrow` | 13px 700 uppercase `.12em`, blue | — |
| `.ip-browser` | 8px radius, 34px chrome bar with three dots and an address pill | a container |
| `.ip-live` | the build in the browser frame, scaled to fit | asleep: drifts down by itself, a "Click to try it" chip; awake (`is-live`): takes the pointer |
| `.ip-view` | Desktop / Mobile chips over the stage | Mobile holds the stage to 420px and reloads the build at a phone's width |
| `.ip-board` | the mark on white and on the brand's dark, an 8px three-colour stripe under it | rises with the hero |
| `.ip-logo` | a 4:3 tile (1:1 for a symbol), the mark fitted inside an inset | hover: lift 6px |
| `.ip-shot` | a piece in a card frame at its natural aspect, caption under it | hover: lift 6px; click: opens the lightbox |
| `.ip-lightbox` | `<dialog>` over a `rgba(15,46,79,.92)` backdrop, the image in a scrolling box up to 1400px | closes on Escape, the backdrop or the button (which takes focus) |
| `.ip-swatch` / `.ip-type` | the client's colours as tall swatches beside the type specimen | — |
| `.ip-cta` | gradient band, 1px white dots at .07 every 24px, white title, pale-blue lead, 58px green button | button: lift 3px, `brightness(1.04)`, shadow `0 4px 12px rgba(20,40,80,.18)` |

## 5. Motion

- Wash: three radial washes (green top-left, blue top-right, sky low) drifting
  on 71 / 97 / 127 s loops with a 47 s sheen, masked out by 88% of 1040px.
- Entrance: `ipRise` (opacity and 20px, .7 s `--ip-ease-out`) on the hero, then
  the stage at .2 s. Blocks below the fold use the same curve as they enter
  (`.ip-rv` → `is-in`), staggered .1 s.
- Only `transform`, `opacity` and `filter` move.
- `prefers-reduced-motion: reduce` removes every transform and animation, and
  the live frame no longer drifts.

## 6. Responsive

- `≥2200px`: the page is zoomed up in steps on `html:has(#ip-main)` — 1.25 at
  2200, 1.5 at 2800, 1.85 at 3400, 2.4 at 4400 — so QHD, 4K and 5K displays see
  the composition at the proportions it was drawn at. Media queries still read
  the real viewport; nothing full-screen is sized in viewport units (the
  lightbox is a fixed box with `inset: 0`).
- `≤1100px`: logo grids and four-up pieces go two-up; palette and type stack.
- `≤720px`: one column; the board's two grounds stack; 16px gutters.
- `≤420px`: the headline scales with the screen; chips and the button tighten.

## 7. Accessibility

- Text on navy and blue grounds is white or `rgba(226,238,252,.82)`, ≥ 6:1.
- Eyebrows are blue (5.5:1) rather than the brand green, which fails at 13px.
- Every control has a `:focus-visible` green ring; mouse focus shows none.
- Alt text describes what each image shows.
