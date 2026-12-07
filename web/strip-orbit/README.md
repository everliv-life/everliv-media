# Shop Oral Strips orbit banner (MKT-015)

Founder-approved technical direction (Dec 7, 2026): plain HTML/CSS/JS, no libraries, no apps.
**Install only in a duplicate (unpublished) theme. No publishing before final founder approval.**

## Files
- `sections/ev-strip-orbit.liquid` – the section (schema: collection, model image + offsets, copy, CTA, timing, visible tins).
- `assets/ev-orbit.js`, `assets/ev-orbit.css` – the component (also run standalone in the Marketing proof of concept).
- `orbit-images/` – 7 angles × 6 live strips (`<id>_y<angle>.webp`; front 640 px, sides 480 px).
- `tools-orbit_render.py` – Blender render for new strips (floating tin, fixed camera/lights; see launch template item 06).

## Install (duplicate theme)
1. Upload `ev-orbit.js` and `ev-orbit.css` to Assets; add `sections/ev-strip-orbit.liquid`.
2. Metafields (Products): `custom.orbit_images` = list of files; `custom.flavor` = single-line text.
3. For each live strip: upload its 7 `orbit-images` files to Content > Files and attach them to `custom.orbit_images`; set `custom.flavor` (Cranberry, Raspberry, Mango & Orange, Mango, Raspberry, Raspberry).
4. Add the section to the Oral Strips collection template in place of the current banner; choose the collection; upload the model cut-out (transparent PNG/WebP) to the section's Model setting.
5. Heading is an H2 (see RST-030 H1 decision).

## Behaviour
- Products = the collection as the storefront sees it (published only). `orbit-hide` tag removes one. Sold-out products show "Sold out" (setting to drop them).
- Missing images: a missing angle falls back to the nearest decoded angle; a product with no usable image is removed and the ring re-spaces; no products → static fallback row.
- More than N products: at most `max_slots` (default 8) are on the ring; the rest queue behind and rotate in. No limit on the count.
- Motion (v6): continuous orbit, one product per `period` on average, gently slower while a tin passes the front; hover, keyboard focus, touch or Pause glide it to a stop on the nearest tin so it can be read and clicked; caption crossfades. Each tin shows the nearest pre-decoded angle with a small CSS perspective correction (≤12°), so angle changes don't pop. Fronts load first, side angles when the browser is idle.
- Accessibility: pause button, prev/next, arrow keys, swipe (vertical scroll untouched), pauses off screen and in background tabs, prefers-reduced-motion = no auto-rotation, foreground tin and caption link to the product page.
- Model is one image + three offsets in the section settings; replacing it touches nothing else.

## Measure in the preview (vs the current banner)
LCP, CLS, total transferred bytes on first view (desktop + mobile), main-thread time while rotating, and INP when tapping prev/next. Record in MKT-015 column P.
