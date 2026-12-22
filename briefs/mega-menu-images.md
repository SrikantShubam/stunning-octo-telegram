# Image brief: mega menu division banners

**For:** codex-nilay
**Project:** MMDAI static site, `C:\work job\MMDAI Project\static mmdai`
**Deliver to:** `assets/img/mega/` (new folder). One file per division, named exactly as in the table below.

## The problem

When you hover "Our services" in the header, each division shows a banner across the top of the menu panel. On desktop the banner is about **1130 × 168 px**: the division name, tagline and a "See … services" button sit on the left, over a dark green gradient.

Today the banner reuses the division photos in `assets/img/divisions/`. Those photos are **portrait (1086 × 1448)**, so the banner shows only a thin, zoomed-in strip of each one. It looks blurry and random, for example half a face and the corner of a laptop.

Leave the portrait photos alone; the division pages, cards and guides use them. Make new **wide** images just for the menu.

## Format

| | |
|---|---|
| Size | **2400 × 400 px** (6 : 1). It must stay sharp on high-DPI screens at 1130 × 168. |
| File type | WebP, quality about 80, each **under 120 KB** |
| Safe area | The left **55%** sits under the text and a dark gradient (near-black green, `rgba(8,20,16,.78)` fading to clear). Keep it calm and low in detail; darker is fine. |
| Subject | Put the main subject in the **right 40%**, fully inside the frame, with nothing important cut by the top or bottom edge. |
| Crop test | It must still read when cropped to the centre 1600 × 400 for narrower windows. |

## Look and feel

- **Brand:** green `#0bad77`, charcoal `#232323`, near-black backgrounds. Use green as a small accent (a screen glow, a plant, a lit sign), never a wash.
- **Tone:** calm, premium, corporate, a little cinematic. Low-key lighting, shallow depth of field, real textures. No stock-photo grins, no thumbs-up, no handshakes in front of a skyline.
- **Setting:** modern India. Indian people and offices, Indian documents and places (Ranchi and Jharkhand where it fits). Clothing is business casual.
- **Consistency:** the six should look like one set, with the same camera height, light direction (from the right) and colour grade.
- **No readable text** apart from generic shapes: no real brand logos, no Bajaj, NSE or SEBI marks, no fake company names, no legible numbers on documents or screens.
- **Faces** are optional. If people appear, show them from the side or back, or partly out of focus, so the image doesn't look like a specific person or a testimonial.

## The six images

| File | Division | Tagline shown on top | Subject idea (right side of the frame) |
|---|---|---|---|
| `taxation.webp` | Taxation | Income tax, GST and TDS, filed right and on time. | A tidy desk with a laptop showing a blurred tax portal-style form, a calculator and a stack of papers; a hand with a pen. |
| `business-consulting.webp` | Business Consulting | Start the right structure and stay compliant. | Two people across a meeting table reviewing a bound document, with a soft glass partition behind; or company incorporation papers with a stamp. |
| `software-and-web.webp` | Software and Web | Websites, web apps and software, built and maintained in-house. | A developer's dual monitors with blurred code and a website layout, desk lamp glow, green accent from the screen. |
| `coal-trading.webp` | Coal Trading | Coal to your specification, sourced, checked and delivered. | A coal yard or railway siding at dusk with loaded wagons or trucks, or a close-up of a coal sample in a gloved hand beside a weighbridge. Industrial but clean. |
| `financial-services.webp` | Financial Services | Investing that starts with your goals and risk appetite. | A couple or individual at home reviewing a tablet with a soft growth chart (no numbers); warm light, a plant. |
| `broking.webp` | Broking | Demat and trading accounts with Bajaj Broking, set up with our help. | A trader's screens with candlestick charts in green and red, blurred; side view of a person, night-time office glow. |

## When done

1. Put the six files in `assets/img/mega/`.
2. Tell the main session. It will add an `"menu_image"` field per division in `content/divisions.json`, point the banner in `tools/build_divisions.py` (the `mm-pane-img` block) at it, set `object-position: right center`, rebuild, and check desktop and the 960 px breakpoint.

Do not edit HTML, CSS or the builders yourself. Images only.
