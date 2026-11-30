# slatesdesign.com

The portfolio site of **Paul Slater**, a visual storyteller and designer based in Auckland, New Zealand.

**Live site:** [slatesdesign.com](https://slatesdesign.com)

I designed and built this site myself, rather than using a template or a website builder. It's a hand-written static site, and I maintain and publish it myself through GitHub. I used AI as a coding partner throughout: I bring the design, the content and the decisions, and AI helps me write and debug the code. It's how I've been teaching myself front-end development.

---

## The pages

| Page | What it is |
|---|---|
| [Home](https://slatesdesign.com) | A bold typographic opening, About me, then "How I work": five principles, each with a project and what it achieved. |
| [Portfolio](https://slatesdesign.com/portfolio.html) | Work grouped as Election 2026, Data and interactive, Motion and 3D, Editorial and print, and Illustration. |
| [CV](https://slatesdesign.com/cv.html) | Experience, moments that shaped me, skills, and a downloadable PDF. |
| [Contact](https://slatesdesign.com/contact.html) | Email, LinkedIn, Instagram and the CV. |
| [Studio](https://slatesdesign.com/studio.html) | Portrait commissions: gallery, kind words, pricing and process. |

## How it's built

- **Plain HTML, CSS and JavaScript.** No framework.
- **Design (December 2026 redesign):** light slate palette, Rokkitt headlines (self-hosted) with Helvetica body text, all set as variables at the top of `assets/site.css`.
- **3D cities with [three.js](https://threejs.org):** Auckland and Wellington, modelled in Blender and compressed with meshopt. They load only when they come near the screen.
- **A small Python build script:** `_build_site.py` generates Portfolio, CV, Contact and Studio. The homepage (`index.html`) is hand-edited.
- **Accessible and fast:** skip link, landmarks, image descriptions, keyboard focus, reduced-motion support; images in WebP; models load on demand.
- **Hosting:** GitHub Pages with a custom domain. **Analytics:** Cloudflare Web Analytics (cookie-free).

## Project structure

```
index.html                       Homepage (hand-edited)
portfolio.html, cv.html,
contact.html, studio.html        Generated: edit _build_site.py or site-src/ instead
_build_site.py                   Builds the generated pages (run: python3 _build_site.py)
_build_portfolio.py, _build_studio.py   Legacy scripts, now only used to produce the Studio
                                 gallery content (site-src/studio-generated.html)
site-src/                        Content sources: CV text, Studio output, CV print layout
model.html                       Full-window 3D city viewer
assets/
  site.css                       Site styles (design variables at the top)
  fonts/                         Rokkitt (self-hosted, OFL licence)
  three.js                       The 3D city scenes
  portfolio/                     Studio gallery data, thumbnails, viewer script and styles
  images/, work/                 Media, embeds and standalone project pages
```

## Running it locally

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

A local server is needed (rather than opening the files directly) so the 3D models can load.

## Copyright

The code is shared so people can see how the site works. All artwork, illustrations, photographs, writing and published project work remain © Paul Slater (or their original publishers) and may not be reused without permission.
