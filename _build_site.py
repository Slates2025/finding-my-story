# Builds portfolio.html, cv.html, contact.html and studio.html (the homepage,
# index.html, is hand-edited). Styles: assets/site.css.
#
#   python3 _build_site.py
#
# Content sources:
#   Portfolio  - the `groups` list below (cards) and the slideshow sections
#   CV         - site-src/cv-content.html (roles, "Moments that shaped me", skills)
#   Contact    - in this file
#   Studio     - generated first by the legacy scripts (_build_portfolio.py runs
#                _build_studio.py, which reads assets/portfolio/studio.json and the
#                PRICES / STEPS / QUOTES lists) into site-src/studio-generated.html;
#                this script then wraps it in the new page design.
import os, re, html, sys, subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def read(p): return open(p, encoding='utf-8').read()

# 1. Regenerate the Studio gallery/content with the legacy scripts
subprocess.run([sys.executable, '_build_portfolio.py'], check=True, stdout=subprocess.DEVNULL)

SEO = {
 'Portfolio': ('Interactive Graphics &amp; Data Visualisation Portfolio | Paul Slater', 'Election graphics, data interactives, interactive graphics, motion explainers and 3D, plus print design and editorial illustration, by Paul Slater.', 'portfolio.html', 'share-site.jpg', 'Paul Slater, visual storyteller'),
 'CV': ('CV | Paul Slater, Editorial &amp; Data Visualisation Designer', 'Editorial design, creative leadership and digital storytelling, from the Financial Times in London and Hong Kong to NZME in Auckland.', 'cv.html', 'share-site.jpg', 'Paul Slater, visual storyteller'),
 'Contact': ('Contact Paul Slater | Designer &amp; Illustrator, NZ', 'Get in touch with Paul Slater, visual storyteller, about a project, a role or a portrait commission.', 'contact.html', 'share-site.jpg', 'Paul Slater, visual storyteller'),
 'Studio': ('Portrait Commissions for Pets &amp; People | Paul Slater', 'Hand-drawn and painted pet and people portraits in Auckland, from your favourite photo. Pencil, pastel, colour pencil and oils. Commissions from $350.', 'studio.html', 'share-studio.jpg', 'A pastel portrait of a British bulldog and a pencil portrait of Ray Charles by Paul Slater'),
}
ANALYTICS = """<script>
/* Pinned nav: a fine line appears under it once the page has scrolled */
(function(){var h=document.querySelector('.site-head');if(!h)return;
function f(){h.classList.toggle('is-stuck',window.scrollY>4);}f();window.addEventListener('scroll',f,{passive:true});})();
</script>
<!-- Cloudflare Web Analytics (free, no cookies). Dashboard: dash.cloudflare.com > Web Analytics -->
<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "823ba0a74bb848538b2c510ffbc7a151"}'></script>
"""
def finish(page):
    """Root-relative paths, analytics before </body>."""
    page = page.replace('../assets/', 'assets/').replace('../model.html', 'model.html')
    return page.replace('</body>', ANALYTICS + '</body>', 1)

CSSV = 'v=7'   # bump when assets/site.css changes
ARROW = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>'

def head(key, extra_css=''):
    title, desc, url, img, alt = SEO[key]
    return '''<!DOCTYPE html>
<html lang="en-NZ">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="https://slatesdesign.com/%(url)s">
<!-- Link preview (LinkedIn, Facebook, messages, email) -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="Paul Slater">
<meta property="og:url" content="https://slatesdesign.com/%(url)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:image" content="https://slatesdesign.com/assets/images/%(img)s?v=2">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="%(alt)s">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/svg+xml" href="assets/icons/favicon.svg">
<link rel="apple-touch-icon" href="assets/icons/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/rokkitt-regular.woff2" as="font" type="font/woff2" crossorigin>
%(extra)s<link rel="stylesheet" href="assets/site.css?%(v)s">
</head>
''' % dict(title=title, desc=desc, url=url, img=img, alt=alt, extra=extra_css, v=CSSV)

def nav(current):
    items = [('Portfolio', 'portfolio.html'), ('About', 'index.html#about'), ('CV', 'cv.html'), ('Contact', 'contact.html')]
    lis = '<li><a href="index.html" data-label="Home">Home</a></li>'
    lis += ''.join('<li><a href="%s"%s data-label="%s">%s</a></li>' % (h, ' aria-current="page"' if t == current else '', t, t) for t, h in items)
    lis += '<li class="studio"><a href="studio.html"%s data-label="Studio">Studio</a></li>' % (' aria-current="page"' if current == 'Studio' else '')
    return '''<a class="skip-link" href="#main">Skip to content</a>
<header class="site-head top-nav">
  <nav class="nav wrap" aria-label="Main">
    <ul>%s</ul>
  </nav>
</header>
''' % lis

def page_head(title, lead=None, extra=''):
    return '''  <section class="page-head wrap">
    <h1>%s</h1>
    %s%s
  </section>
''' % (title, '<p class="lead page-lead">%s</p>' % lead if lead else '', extra)

FOOT = '''<footer class="site-foot">
  <div class="wrap foot-inner">
    <div class="foot-brand">
      <a class="foot-name" href="index.html">Paul Slater</a>
      <p>Visual storyteller</p>
    </div>
    <nav class="foot-links" aria-label="Footer">
      <ul>
        <li><a href="portfolio.html">Portfolio</a></li>
        <li><a href="index.html#about">About</a></li>
        <li><a href="cv.html">CV</a></li>
        <li><a href="contact.html">Contact</a></li>
        <li><a href="studio.html">Studio</a></li>
      </ul>
      <ul>
        <li><a href="https://www.linkedin.com/in/paul-slater-60a20854/" target="_blank" rel="noopener noreferrer">LinkedIn</a></li>
        <li><a href="https://www.instagram.com/slatesart/" target="_blank" rel="noopener noreferrer">Instagram</a></li>
        <li><a href="../assets/Paul-Slater-CV.pdf" download="Paul-Slater-CV.pdf">Download CV</a></li>
      </ul>
    </nav>
  </div>
  <div class="wrap foot-base">
    <p>© 2026 Paul Slater | Slates Design</p>
    <p>Designed and built by Paul Slater, with assistance from Claude Code</p>
  </div>
</footer>
'''

# ------------------------------------------------------------------ Portfolio
NZH_W = "https://www.nzherald.co.nz/hawkes-bay-today/news/whenua-interactive-the-history-of-how-new-zealand-land-moved-out-of-maori-ownership-use-our-map-to-search-your-area/AK3CEOK5QVGYLE6MO5UGI4H5ZA/"
# Viva Top 50 (2026), a premium (paywalled) NZ Herald story
VIVA = "https://www.nzherald.co.nz/viva/food-drink/the-viva-top-50-restaurants-in-auckland-2026/premium/VXWJZLCFCJESBCGSJXLL334S6U/"
WOB = "https://insights.nzherald.co.nz/data/media/67a3e171ebe3-Comp-1_1.mp4"
RESULTS = "https://www.nzherald.co.nz/nz/nz-election-results-live-explore-electorates-parliament-and-voting-places/ODTVE6BTZJDJ3ODDBMAYGLGWAY/"
POLICY = "https://www.nzherald.co.nz/nz/politics/election-2026-education-health-housing-tax-every-major-party-policy-so-far/premium/FWB6GDGKLVAIRBHCPDWFQ7ISX4/"

def card(thumb, title, line, tag, href, ext=True, wide=False, note='', video=None, framed=False, full=False):
    media = ('<video src="%s" muted loop autoplay playsinline aria-hidden="true"></video>' % video) if video else \
            '<img src="../assets/portfolio/thumbs/%s.jpg?v=3" alt="" loading="lazy">' % thumb
    tgt = ' target="_blank" rel="noopener noreferrer"' if ext else ''
    return ('<a class="card%s%s" href="%s"%s><span class="card-media">%s</span>'
            '<span class="card-tag">%s</span><span class="card-title">%s</span><span class="card-line">%s</span>%s</a>') % (
        (' card--full' if full else (' card--wide' if wide else '')), ' card--framed' if framed else '', href, tgt, media, html.escape(tag), html.escape(title), html.escape(line),
        '<span class="card-note">%s</span>' % html.escape(note) if note else '')

groups = [
 ('election', 'Election 2026', 'band--mist', 'Live results graphics, a policy grid, an explainer and a prototype for the NZ Herald’s 2026 election coverage.', [
   card('elect-results', 'Election results live', 'A live electorate map and a 3D seating plan of Parliament, fed by Electoral Commission results.', 'Design and build · 3D', RESULTS, framed=True),
   card('mmp', 'What is MMP?', 'An animated explainer of New Zealand’s voting system.', 'Motion graphics', '../assets/images/mmp-explainer.mp4'),
   card('policy-match', 'Policy Match', 'A quiz matching readers with parties. Designed and built, not published.', 'Prototype · Design and build', '../assets/work/policy-match.html', framed=True),
   card('policy-grid', 'Every major party policy', 'A policy grid built with the Herald’s product team.', 'Data · Product', POLICY, note='Subscriber story: behind the NZ Herald paywall.', framed=True),
 ]),
 ('data', 'Data and interactive', 'band--white', 'Interactive stories and tools that help people explore complicated subjects.', [
   card('whenua', 'Whenua: Our Land, Our History', 'Design lead on an interactive history now used as a teaching resource.', 'Design lead · Interactive', NZH_W, wide=True),
   card('minwage', 'Can you live on the minimum wage?', 'A calculator I designed and built. Tell it about your life; it works out what’s left.', 'Data interactive · Concept', '../assets/work/minwage-interactive.html', framed=True),
   card('viva', 'Viva Top 50 Auckland Restaurants 2026', 'An interactive guide to the city’s best restaurants. As design lead, I designed and built the prototype in Figma.', 'Design lead · Interactive', VIVA, framed=True, note='Subscriber story: behind the NZ Herald paywall.'),
   card('deep-trouble', 'Deep Trouble', 'Immersive long-form: how climate change has reached the world’s end.', 'Long-form · Shorthand', '../assets/images/shorthand-showcase.html'),
   card('the-spy', 'The Spy Who Came in From the Cold', 'An illustrated long-form story.', 'Long-form · Shorthand', '../assets/images/shorthand-the-spy.html'),
 ]),
 ('motion', 'Motion and 3D', 'band--slate-light', 'Explainers, animation and explorable 3D cities.', [
   card('wellington', 'Wellington in 3D', 'A city built from open government data. Drag to explore.', '3D · Open data', '../model.html?city=wellington', ext=True, wide=True),
   card('fentanyl', 'Fentanyl in New Zealand', 'A motion graphic on a crisis waiting to happen.', 'Motion graphics', '../assets/images/turning-ideas.mp4'),
   card('drone', 'Iran’s Shahed-136 drone', 'An interactive 3D breakdown of how the drone works.', 'Interactive · 3D', '../assets/images/drone-embed.html'),
   card('auckland', 'Auckland in 3D', 'A hand-built model of the CBD and waterfront. Red marks development projects that were in trouble at the time.', '3D · Blender', '../model.html?city=auckland'),
   card(None, 'How the wobble seam works', 'An animated explainer for cricket fans.', 'Motion graphics · Sport', WOB, video=WOB),
 ]),
]
pf_sections = ''
for gid, gtitle, band, glead, cards in groups:
    pf_sections += '''  <section class="band %s" id="%s" aria-labelledby="%s-t">
    <div class="wrap">
      <h2 id="%s-t" class="group-title">%s</h2>
      <p class="group-lead">%s</p>
      <div class="cards%s">%s</div>
    </div>
  </section>
''' % (band, gid, gid, gid, gtitle, glead, ' cards--two' if len(cards) == 4 else '', ''.join(cards))   # four cards sit as two rows of two
pf_sections += '''  <section class="band band--white" id="print" aria-labelledby="print-t">
    <div class="wrap">
      <h2 id="print-t" class="group-title">Editorial and print</h2>
      <p class="group-lead">Newspaper and magazine design: covers, features, special reports, infographics and full redesigns.</p>
      <div class="slideshow"><iframe src="../assets/images/slideshow-print-portfolio.html?v=3" title="Print: a slideshow of newspaper and magazine design" loading="lazy" scrolling="no"></iframe></div>
    </div>
  </section>
  <section class="band band--mist" id="illustration" aria-labelledby="ill-t">
    <div class="wrap">
      <h2 id="ill-t" class="group-title">Illustration</h2>
      <p class="group-lead">Editorial illustration on deadline: ideas created to stop readers and sell the story, often in hours rather than weeks.</p>
      <div class="slideshow"><iframe src="../assets/images/slideshow-illustrations.html?v=3" title="Editorial illustration: a slideshow" loading="lazy" scrolling="no"></iframe></div>
    </div>
  </section>
'''
jump = '<ul class="jump">' + ''.join('<li><a href="#%s">%s</a></li>' % (a, b) for a, b in [
    ('election', 'Election 2026'), ('data', 'Data and interactive'), ('motion', 'Motion and 3D'), ('print', 'Editorial and print'), ('illustration', 'Illustration')]) + '</ul>'
portfolio = head('Portfolio') + '<body>\n' + nav('Portfolio') + '<main id="main" tabindex="-1">\n' + \
    page_head('Portfolio', 'A selection of my work, from live election graphics and data interactives to 3D, print and illustration', jump) + \
    pf_sections + '</main>\n' + FOOT + '</body>\n</html>\n'
open('portfolio.html', 'w').write(finish(portfolio))

# ------------------------------------------------------------------ CV
cv = read('site-src/cv-content.html')
intro = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', re.search(r'<section class="cv-intro">.*?<p class="standfirst standfirst-bold">(.*?)</p>', cv, re.S).group(1))).strip()
intro = intro.replace('For more than three decades I\'ve helped', 'I\'ve spent my career helping')
i = cv.index('<section class="experience">'); j = cv.index('</section>', i)
roles = cv[i + len('<section class="experience">'):j]
roles = roles.replace('<h2>', '<h3 class="role-title">').replace('</h2>', '</h3>').replace('href="portfolio.html', 'href="portfolio.html')
def accordion_body(label):
    k = cv.index(label); e = cv.index('</section>', k)
    seg = cv[k:e]
    a = seg.index('<h3>'); b = seg.rindex('</p>') + 4
    return seg[a:b]
moments = accordion_body('Moments that shaped me</h2>')
skills_raw = accordion_body('Skills</h2>')
def skill_list(body):
    out = []
    for ptxt in re.findall(r'<p[^>]*>(.*?)</p>', body, re.S):
        t = re.sub(r'\s+', ' ', ptxt).strip()
        if ':' in t:   # e.g. "HTML • CSS • JavaScript: a working knowledge…" -> one line with a note
            t, note = t.split(':', 1)
            out.append('%s<span class="skill-note">%s</span>' % (' · '.join(x.strip() for x in t.split('•')), note.strip()[0].upper() + note.strip()[1:]))
        else:
            out += [x.strip() for x in t.split('•') if x.strip()]
    return '<ul class="skill-list">' + ''.join('<li>%s</li>' % x for x in out) + '</ul>'
skills = ''.join('<div class="skill"><h3>%s</h3>%s</div>' % (t, skill_list(body)) for t, body in re.findall(r'<h3>(.*?)</h3>(.*?)(?=<h3>|$)', skills_raw, re.S))
cvpage = head('CV') + '<body>\n' + nav('CV') + '<main id="main" tabindex="-1">\n' + \
    page_head('CV', None, '<p class="page-intro">%s</p><a class="btn" href="../assets/Paul-Slater-CV.pdf" download="Paul-Slater-CV.pdf">Download CV (PDF)</a>' % html.escape(intro)) + \
    '''  <section class="band band--mist" aria-labelledby="exp-t">
    <div class="wrap col-wrap">
      <h2 id="exp-t">Experience</h2>
      <div class="roles">%s</div>
    </div>
  </section>
  <section class="band band--white" aria-labelledby="sk-t">
    <div class="wrap">
      <h2 id="sk-t" class="skills-title">Skills</h2>
      <div class="skills">%s</div>
    </div>
  </section>
  <section class="band band--mist" aria-labelledby="mom-t">
    <div class="wrap col-wrap moments">
      <h2 id="mom-t">Moments that shaped me</h2>
      %s
    </div>
  </section>
''' % (roles, skills, moments) + '</main>\n' + FOOT + '</body>\n</html>\n'
open('cv.html', 'w').write(finish(cvpage))

# ------------------------------------------------------------------ Contact
contact = head('Contact') + '<body>\n' + nav('Contact') + '<main id="main" tabindex="-1">\n' + \
    page_head('Contact', 'Whether you have a project in mind, a question, or simply want to say hello, I’d be delighted to hear from you') + \
    '''  <section class="band band--mist">
    <div class="wrap contact-list">
      <a class="contact-item" href="mailto:paulrobertslater1972@gmail.com"><span class="ci-label">Email</span><span class="ci-value">paulrobertslater1972@gmail.com</span></a>
      <a class="contact-item" href="https://www.linkedin.com/in/paul-slater-60a20854/" target="_blank" rel="noopener noreferrer"><span class="ci-label">LinkedIn</span><span class="ci-value">linkedin.com/in/paul-slater</span></a>
      <a class="contact-item" href="https://www.instagram.com/slatesart/" target="_blank" rel="noopener noreferrer"><span class="ci-label">Instagram</span><span class="ci-value">@slatesart</span></a>
      <a class="contact-item" href="../assets/Paul-Slater-CV.pdf" download="Paul-Slater-CV.pdf"><span class="ci-label">CV</span><span class="ci-value">Download (PDF)</span></a>
    </div>
  </section>
''' + '</main>\n' + FOOT + '</body>\n</html>\n'
open('contact.html', 'w').write(finish(contact))

# ------------------------------------------------------------------ Studio (reuses the current gallery and viewer)
st = read('site-src/studio-generated.html')
mi = st.index('<main'); mi = st.index('>', mi) + 1; me = st.index('</main>')
body = st[mi:me]
lb = st[st.index('<div class="pf-lightbox"'):st.index('<script src="assets/script.js')]
strip = st[st.index('<nav class="standfirst hero-strap pf-strapnav"'):st.index('</nav>', st.index('pf-strapnav')) + 6]
fix = lambda t: t   # content paths are already root-relative
extra_css = '<link rel="stylesheet" href="../assets/portfolio/portfolio.css?v=31">\n<link rel="stylesheet" href="../assets/portfolio/studio.css?v=21">\n'
studio = head('Studio', extra_css) + \
    '<body class="pf-page st-page rd-studio">\n' + nav('Studio') + \
    page_head('Portrait commissions', None) + fix(strip) + '\n<main id="main" tabindex="-1">\n' + fix(body) + '</main>\n' + FOOT + fix(lb) + \
    '<script src="../assets/portfolio/portfolio.js?v=16"></script>\n</body>\n</html>\n'
open('studio.html', 'w').write(finish(studio))
print('ok: portfolio, cv, contact, studio')
