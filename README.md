# stunning-octo-telegram

Static HTML/CSS/JS build of the MMDAI homepage (from `Design 2.png`). No build step. This is the reference for a later move to Next.js.

## Run locally

```
python -m http.server 5500
```

Then open http://localhost:5500.

## Structure

```
index.html          Homepage, one <section> per design block (ids: about, services, broking, why, testimonials, press, instagram, contact)
css/styles.css      All styles. Design tokens are CSS variables in :root
js/main.js          Header, hero division slideshow, accordion, reels, contact form, scroll reveal
assets/fonts/       Geist + Geist Mono (brand fonts)
assets/img/         Photos (WebP), logos, small thumbnails; divisions/ holds one image per division
assets/icons/       SVG icons and partner logos from MMDAI V2.zip
```

## Placeholders to replace before launch

- Testimonials repeat the same sample quote ("Rajesh Khurana, Fion Tech").
- "Trusted by" shows the WhatsApp, Zoom, Canva and Slack logos from the design.
- The contact form only validates and shows a confirmation. It needs a backend (the current site uses `functions/api/consultation.js`).
- The footer X link, Risk Disclosure and Privacy Policy have no real URLs yet.
- Hero copy for divisions 2 to 6 and accordion text for divisions 2 to 6 were written to match the taxation slide. Please review them.
