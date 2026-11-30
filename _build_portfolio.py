import html, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
c = open('site-src/legacy-contact.html').read()   # frozen copy of the old Contact page (only its header is used)
hs = c.index('<header class="hero">'); he = c.index('</header>') + len('</header>')
header = c[hs:he].replace('Contact', 'Portfolio', 1) if False else c[hs:he]
header = header.replace('id="contactLine"', 'id="pfLine"')
header = re.sub(r'\s*<p class="standfirst standfirst-bold">.*?</p>', '', header, flags=re.S)
import re
header = re.sub(r'(<h2>\s*)Contact(\s*</h2>)', r'\1Portfolio\2', header)
header = re.sub(r'\s*<div class="standfirst hero-strap hero-ticker">.*?</div>\s*</div>\s*</div>', '', header, flags=re.S)
V = '20261109m'

# Descriptions of each Digital image, for screen readers
ALT = {
 'elect-results': 'Live election results: an electorate map beside a 3D horseshoe seating plan of Parliament',
 'policy-grid': 'The NZ Herald\u2019s party policy interactive, comparing parties\u2019 policies by topic',
 'mmp': 'Title card of an animated explainer: What is MMP? Mixed-Member-Proportional',
 'policy-match': 'Opening screen of a quiz: Which party matches your politics?',
 'whenua': 'Title artwork for Whenua: Your Land, Our History, showing an elder and a child walking towards a coastal landscape',
 'fentanyl': 'Illustration of a fentanyl pill pack: A Crisis Waiting to Happen',
 'wellington': '3D model of central Wellington and its harbour, built from open data',
 'auckland': '3D model of Auckland\u2019s CBD and waterfront',
 'viva': 'Grid of restaurant photos from the Viva Top 50 Auckland restaurants guide',
 'drone': '3D render of an Iranian Shahed-136 drone',
 'minwage': 'The minimum wage calculator, with hours worked and the income left at the end of the year',
 'deep-trouble': 'Cover of Deep Trouble: how climate change has reached the world\u2019s end, showing icy water under a green sky',
 'the-spy': 'Illustrated cover for The Spy Who Came in from the Cold, with a portrait of the spy and Vladimir Putin',
}

def tile(cls, thumb, title, meta, group, full=None, video=None, href=None, preview=None, top=False, icon=None, ext=False, frame=None, linktext=None, note=None):
    a = ['class="pf-tile pf-reveal %s%s"' % (cls, ' top' if top else ''), 'data-group="%s"' % group,
         'data-title="%s"' % html.escape(title), 'data-meta="%s"' % html.escape(meta)]
    if full: a.append('data-full="%s"' % full)
    if video: a.append('data-video="%s"' % video)
    if frame: a.append('data-frame="%s"' % frame)
    if preview: a.append('data-preview="%s"' % preview)
    if linktext: a.append('data-linktext="%s"' % html.escape(linktext))
    if note: a.append('data-note="%s"' % html.escape(note))
    tag, close = 'button type="button"', 'button'
    if href and not full and not video and not frame:
        tag = 'a href="%s"' % href + (' target="_blank" rel="noopener noreferrer"' if ext else '')
        close = 'a'
    elif href:
        a.append('data-href="%s"' % href)
    if thumb:
        media = '<img src="assets/portfolio/thumbs/%s.jpg" alt="%s" loading="lazy"/>' % (thumb, html.escape(ALT.get(thumb, '')))
    else:
        media = '<video src="%s" muted playsinline preload="metadata"></video>' % video
    ic = '<span class="pf-icon" aria-hidden="true">%s</span>' % icon if icon else ''
    return '<%s %s aria-label="%s">%s%s<span class="pf-cap"><b>%s</b><span>%s</span></span></%s>' % (
        tag, ' '.join(a), html.escape(title), media, ic, html.escape(title), html.escape(meta), close)

PLAY, OUT, ZOOM = '▶', '↗', '⤢'
NZH_W = "https://www.nzherald.co.nz/hawkes-bay-today/news/whenua-interactive-the-history-of-how-new-zealand-land-moved-out-of-maori-ownership-use-our-map-to-search-your-area/AK3CEOK5QVGYLE6MO5UGI4H5ZA/"
VIVA = "https://www.nzherald.co.nz/viva/food-drink/the-viva-top-50-auckland-restaurants-2025/premium/CYNLC3WLTJFPLMJL3GXCHBHXQQ/"
WOB = "https://insights.nzherald.co.nz/data/media/67a3e171ebe3-Comp-1_1.mp4"

digital = [
 tile('lg', 'whenua', 'Whenua: Our Land, Our History', 'Design lead · Interactive', 'dig', href=NZH_W, icon=OUT, ext=True),
 tile('', 'fentanyl', 'Fentanyl in New Zealand', 'Motion graphics', 'dig', video='assets/images/turning-ideas.mp4', preview='assets/images/turning-ideas.mp4', icon=PLAY),
 tile('wide', 'wellington', 'Wellington in 3D', '3D · Open data', 'dig', frame='model.html?city=wellington', icon='\u2922'),
 tile('', 'auckland', 'Auckland in 3D', '3D · Blender · three.js', 'dig', frame='model.html?city=auckland', icon='\u2922'),
 tile('framed', 'viva', 'Viva Top 50 Auckland Restaurants', 'Interactive design · Figma', 'dig', href=VIVA, icon=OUT, ext=True, top=True),
 tile('', 'drone', 'Iran’s Shahed-136 drone', 'Interactive graphic · 3D', 'dig', frame='assets/images/drone-embed.html', preview='assets/images/DRONE5.mp4', icon='\u2922'),
 tile('lg right framed', 'minwage', 'Can you live on the minimum wage?', 'Data interactive · Concept', 'dig', href='assets/work/minwage-interactive.html', icon='\u2197', ext=True, top=True),
 '<button type="button" class="pf-tile pf-reveal pf-loop" data-group="dig" data-video="%s" data-loop="1" data-title="How the wobble seam works" data-meta="Motion graphics · Sport" aria-label="How the wobble seam works"><video src="%s" muted loop playsinline preload="metadata" aria-hidden="true"></video><span class="pf-icon" aria-hidden="true">⤢</span><span class="pf-cap"><b>How the wobble seam works</b><span>Motion graphics · Sport</span></span></button>' % (WOB, WOB),
 tile('', 'deep-trouble', 'Deep Trouble', 'Immersive long-form', 'dig', href='assets/images/shorthand-showcase.html', icon=OUT, ext=True),
 tile('wide', 'the-spy', 'The Spy', 'Immersive long-form', 'dig', href='assets/images/shorthand-the-spy.html', icon='\u2197', ext=True),
]

# ---- Election 2026: a full-width block at the top of Digital ----
RESULTS = "https://www.nzherald.co.nz/nz/nz-election-results-live-explore-electorates-parliament-and-voting-places/ODTVE6BTZJDJ3ODDBMAYGLGWAY/"
POLICY = "https://www.nzherald.co.nz/nz/politics/election-2026-education-health-housing-tax-every-major-party-policy-so-far/premium/FWB6GDGKLVAIRBHCPDWFQ7ISX4/"
election = [
 tile('full', 'elect-results', 'Election results live', 'Design and build · Electorate map · 3D Parliament', 'elect', href=RESULTS, icon=OUT, ext=True),
 ('<div class="pf-cell">' +
  tile('', 'policy-grid', 'Every major party policy', 'Policy grid · With the Herald product team', 'elect', href=POLICY, icon=OUT, ext=True) +
  '<p class="pf-tilenote">Subscriber story: this one sits behind the NZ Herald paywall.</p></div>'),
 tile('', 'mmp', 'What is MMP?', 'Motion graphics · Explainer', 'elect', video='assets/images/mmp-explainer.mp4', preview='assets/images/mmp-explainer.mp4', icon=PLAY),
 tile('', 'policy-match', 'Policy Match', 'Unpublished prototype · Design and build', 'elect', href='assets/work/policy-match.html', icon=OUT, ext=True),
]
ELECTION = ('<div class="pf-elect pf-reveal"><h3 class="pf-elect-title">Election 2026</h3>'
    '<p class="pf-elect-lede">For the NZ Herald\u2019s 2026 election coverage I designed and built interactive graphics, most notably the live Electorate Map and a 3D seating plan of Parliament, using Figma, Blender, Illustrator and Claude Code.</p></div>'
    '<div class="pf-grid pf-grid--elect">' + ''.join(election) + '</div>'
    '<h3 class="pf-more">More digital work</h3>')

prnt = [tile('lg', 'print-11', 'Weekend Herald and Canvas relaunch', '[Role, year] · Redesign', 'prn', full='assets/images/HZ11.jpg', icon=ZOOM),
        tile('tall', 'ft-wrap', 'The world’s biggest newspaper', 'Financial Times · Building wrap', 'prn', full='assets/images/ft-two-ifc.jpg', icon=ZOOM, top=True)]
for n, t, c2 in [('04', 'Financial Times special reports', ''), ('05', 'The National Business Review Magazine', ''),
                 ('08', 'Lightning likely to strike twice', 'wide'), ('06', 'Rugby News covers', ''),
                 ('07', 'Fault lines: the trouble with Chorus', ''), ('09', 'Dive into the deep blue yonder', ''),
                 ('10', 'Sunday Insight', ''), ('12', 'Stats that matter', 'wide'), ('13', 'Game over', ''),
                 ('14', 'Junior Fa v Joseph Parker', '')]:
    prnt.append(tile(c2, 'print-' + n, t, '[Publication, year · role]', 'prn', full='assets/images/HZ%d.jpg' % int(n), icon=ZOOM))

ill = [tile('lg' if i == 1 else '', 'ill-%02d' % i, 'Editorial illustration %d' % i, '[Publication · story]', 'ill',
            full='assets/images/illustrations/ill-%02d.jpg' % i) for i in range(1, 38)]

import json
studio = json.load(open('assets/portfolio/studio.json'))
def stile(it, label=None):
    cls = 'pf-feature' if it['feature'] else 'pf-mtile'
    t, m = html.escape(it.get('title', '')), html.escape(it.get('medium', ''))
    alt = html.escape(it.get('alt', '')) or t   # description for screen readers
    meta = '<span>%s</span>' % m if m else ''
    return ('<button type="button" class="pf-tile %s pf-reveal" style="--ar:%s" data-group="studio" data-full="assets/portfolio/full/%s.jpg?v=2" '
            'data-title="%s" data-meta="%s" aria-label="%s"><img src="assets/portfolio/thumbs/%s.jpg?v=2" alt="%s" loading="lazy"/>'
            '<span class="pf-cap"><b>%s</b>%s</span></button>') % (cls, it['ar'], it['name'], t, m, (alt + ((', ' + m) if m else ((', ' + t) if t and alt != t else ''))), it['name'], alt, t, meta)
def studio_group(g, sub):
    items = [x for x in studio if x['group'] == g]
    feat = [x for x in items if x['feature']]
    rest = [x for x in items if not x['feature']]
    label = 'Portrait' if g == 'people' else 'Pet portrait'
    lab = lambda x: ('It\u2019s a Wonderful Life' if x['name'] == 'studio-01' else ('British bulldog' if x['feature'] and g == 'pets' else ('Wildlife' if x['kind'] == 'Wildlife' else label)))
    if g == 'pets':
        # Bulldog large on the left, the first six pets in two rows beside it.
        beside, rest = rest[:6], rest[6:]
        return ('<p class="pf-subhead">%s</p>' % sub +
                '<div class="pf-featurerow">' + ''.join(stile(x, lab(x)) for x in feat) +
                '<div class="pf-masonry pf-beside">' + ''.join(stile(x, lab(x)) for x in beside) + '</div></div>' +
                '<div class="pf-masonry">' + ''.join(stile(x, lab(x)) for x in rest) + '</div>')
    # People: one continuous run (oils, then pencil), after the large feature.
    return ('<p class="pf-subhead">%s</p>' % sub + ''.join(stile(x, lab(x)) for x in feat) +
            '<div class="pf-masonry">' + ''.join(stile(x, lab(x)) for x in rest) + '</div>')
def runs(items):
    # Start a new row block whenever the kind changes (paintings, then pencil drawings).
    out = []
    for x in items:
        if out and out[-1][0]['kind'] == x['kind']: out[-1].append(x)
        else: out.append([x])
    return out
gal = studio_group('pets', 'Pets and wildlife') + studio_group('people', 'People')

commission = '''<div class="pf-commission pf-reveal">
<h3>Commission a portrait</h3>
<p>A hand-painted portrait of your pet, or someone special, makes a gift that lasts. I take on a small number of commissions each year.</p>
<a class="project-button" href="contact.html">Get in touch about a commission<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"></path></svg></a>
</div>'''

def section(sid, num, title, count, lede, body):
    return '''<section class="pf-section" id="%s">
<div class="pf-inner">
<div class="pf-head">
<span class="pf-num">%s</span>
<h2 class="pf-title">%s</h2>
<span class="pf-count">%s</span>
<p class="pf-lede">%s</p>
</div>
%s
</div>
</section>
''' % (sid, num, title, count, lede, body)

PRINTCAP = '<p class="pf-slidecap" id="printCap" aria-live="polite" data-items="%s"></p>' % html.escape(open('assets/portfolio/print.json').read().replace('\n', ''))
sections = (
    section('digital', '01', 'Digital', '14 projects', 'Interactive graphics, data interactives, motion explainers and 3D. <span class="pf-hover-only">Hover over a motion piece to preview it.</span><span class="pf-touch-only">Tap any piece to open it.</span>', ELECTION + '<div class="pf-grid">' + ''.join(digital) + '</div>') +
    section('print', '02', 'Print', '36 pieces', 'Newspaper and magazine design: covers, features, special reports, infographics and full redesigns.', '<div class="pf-slideshow pf-reveal"><iframe src="assets/images/slideshow-print-portfolio.html?v=3" title="Print: a slideshow of newspaper and magazine design" loading="lazy" scrolling="no"></iframe></div>' + PRINTCAP) +
    section('illustration', '03', 'Illustration', '38 illustrations', 'Editorial illustration on deadline: ideas created to stop readers and sell the story, often in hours rather than weeks.', '<div class="pf-slideshow pf-reveal"><iframe src="assets/images/slideshow-illustrations.html?v=3" title="Editorial illustration: a slideshow of 38 illustrations" loading="lazy" scrolling="no"></iframe></div>')
)

page = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Paul Slater | Portfolio</title>
<!-- Link preview (LinkedIn, Facebook, messages, email). Image: assets/images/share-site.jpg, 1200 x 630. -->
<link rel="canonical" href="https://slatesdesign.com/portfolio.html">
<meta name="description" content="Election graphics, data interactives, interactive graphics, motion explainers and 3D, plus print design and editorial illustration, by Paul Slater.">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Paul Slater">
<meta property="og:url" content="https://slatesdesign.com/portfolio.html">
<meta property="og:title" content="Paul Slater | Portfolio">
<meta property="og:description" content="Election graphics, data interactives, interactive graphics, motion explainers and 3D, plus print design and editorial illustration, by Paul Slater.">
<meta property="og:image" content="https://slatesdesign.com/assets/images/share-site.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Paul Slater, visual storyteller">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="assets/style.css?v=%(V)s">
<link rel="stylesheet" href="assets/portfolio/portfolio.css?v=31">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/svg+xml" href="assets/icons/favicon.svg">
<link rel="apple-touch-icon" href="assets/icons/apple-touch-icon.png">
</head>
<body class="pf-page">
<a class="skip-link" href="#main">Skip to content</a>
<!-- Generated by _build_portfolio.py: edit that script and re-run it rather than editing this file by hand. -->
<div class="page">
<nav class="top-nav">
<a href="index.html">Home</a>
<a href="portfolio.html" class="active">Portfolio</a>
<a href="cv.html">CV</a>
<a href="contact.html">Contact</a>
<a href="studio.html" class="nav-studio">Studio</a>
</nav>
%(header)s
<nav class="standfirst hero-strap pf-strapnav" aria-label="Portfolio sections">
<ul>
<li><a href="#digital">Digital</a></li>
<li><a href="#print">Print</a></li>
<li><a href="#illustration">Illustration</a></li>
<li class="pf-marker" aria-hidden="true"></li>
</ul>
</nav>
<main id="main" tabindex="-1">
<p class="standfirst standfirst-bold pf-intro">A selection of my work across digital, print and editorial illustration. Select any piece to see it larger. For paintings, drawings and portrait commissions, visit the <a href="studio.html">Studio</a>.</p>

<div class="pf-wide">
%(sections)s
</div>
</main>
</div>

<div class="pf-lightbox" role="dialog" aria-modal="true" aria-hidden="true" aria-label="Image viewer">
<span class="pf-lb-count"></span>
<button class="pf-lb-btn pf-lb-close" type="button" aria-label="Close"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
<button class="pf-lb-btn pf-lb-prev" type="button" aria-label="Previous"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M15 6l-6 6 6 6"/></svg></button>
<button class="pf-lb-btn pf-lb-next" type="button" aria-label="Next"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 6l6 6-6 6"/></svg></button>
<div class="pf-lb-stage"></div>
<div class="pf-lb-cap"><b></b><span></span><a href="#" target="_blank" rel="noopener noreferrer" hidden>View the project &#8599;</a></div>
</div>

<script src="assets/script.js?v=%(V)s"></script>
<script src="assets/portfolio/portfolio.js?v=16"></script>
<!-- Cloudflare Web Analytics (free, no cookies). Dashboard: dash.cloudflare.com > Web Analytics -->
<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "823ba0a74bb848538b2c510ffbc7a151"}'></script>
</body>
</html>
''' % {'V': V, 'header': header, 'sections': sections}
# Tile icons: line icons in the same style as the arrow on the orange buttons
_svg = lambda d: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="%s"></path></svg>' % d
ICONS = {
    '\u2197': _svg('M7 17 17 7M8 7h9v9'),                                  # open in a new tab
    '\u2922': _svg('M14 4h6v6M10 20H4v-6M20 4l-6.5 6.5M4 20l6.5-6.5'),     # expand
    '\u25B6': _svg('M8 5.5v13l10.5-6.5z'),                                 # play
}

# Speed (Largest Contentful Paint): pieces visible as soon as the page opens load
# straight away (no lazy loading) and skip the fade-in; the first gets top priority.
def eager(html_text, names):
    for i, n in enumerate(names):
        m = re.search(r'<(?:a|button) [^>]*class="([^"]*pf-reveal[^"]*)"[^>]*><img src="assets/portfolio/thumbs/%s\.jpg[^"]*"[^>]*?loading="lazy"/>' % re.escape(n), html_text)
        if not m:
            print('eager: not found', n); continue
        tag = m.group(0)
        new = tag.replace(m.group(1), ' '.join(c for c in m.group(1).split() if c != 'pf-reveal'), 1)
        new = new.replace(' loading="lazy"/>', ' fetchpriority="high"/>' if i == 0 else '/>')
        html_text = html_text.replace(tag, new, 1)
    return html_text

for ch, svg in ICONS.items():
    page = page.replace('<span class="pf-icon" aria-hidden="true">%s</span>' % ch, '<span class="pf-icon" aria-hidden="true">%s</span>' % svg)
page = eager(page, ['elect-results', 'policy-grid', 'mmp', 'policy-match'])
open('site-src/legacy-portfolio.html', 'w').write(page)   # old Portfolio (no longer published)
print('ok', len(page))
exec(open('_build_studio.py').read())
