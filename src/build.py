#!/usr/bin/env python3
"""Genera la web estàtica de vicentflor.com a partir de src/content.json.

Ús:  python3 src/build.py

No necessita dependències. Escriu els HTML a l'arrel del repositori
(index.html, llibres/, articles/, publicacions/, 404.html) i també
sitemap.xml, robots.txt i llms.txt.
"""
import datetime
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")

with open(os.path.join(SRC, "content.json"), encoding="utf-8") as f:
    C = json.load(f)
with open(os.path.join(SRC, "icons.json"), encoding="utf-8") as f:
    ICONS = json.load(f)

SITE = C["site"]
BASE = "https://" + SITE["domain"]
YEAR = datetime.date.today().year
ASSET_VERSION = datetime.datetime.now().strftime("%Y%m%d%H%M")


def e(s):
    return html.escape(s or "", quote=True)


def icon(name, size=24, cls=""):
    svg = ICONS[name]
    attrs = f'<svg width="{size}" height="{size}"'
    if cls:
        attrs += f' class="{cls}"'
    attrs += ' aria-hidden="true" focusable="false"'
    return svg.replace("<svg", attrs, 1)


def ext(href):
    """Atributs per a enllaços externs."""
    return f'href="{e(href)}" target="_blank" rel="noopener noreferrer"'


# Colors dels enllaços a xarxes (en passar el ratolí), com a la web original.
SOCIAL_HOVER = {
    "Bluesky": "group-hover:text-[#0560FF]",
    "X": "group-hover:text-black",
    "LinkedIn": "group-hover:text-[#0077b5]",
    "Facebook": "group-hover:text-[#1877F2]",
    "Instagram": "group-hover:text-[#E4405F]",
}
SOCIAL_ICON = {"Bluesky": "bluesky", "X": "x", "LinkedIn": "linkedin",
               "Facebook": "facebook", "Instagram": "instagram"}

NAV = [("/", "Presentació"), ("/llibres", "Llibres"), ("/en-parlen", "En parlen"),
       ("/entrevistes", "Entrevistes"),
       ("/articles", "Articles"), ("/investigacio", "Investigació"), ("/actes", "Actes"), ("/premis", "Premis")]
FOOT_NAV = NAV


# ---------------------------------------------------------------- temes

import re
import unicodedata


def fold(text):
    """Minúscules i sense accents (per a la cerca)."""
    t = unicodedata.normalize("NFD", (text or "").lower().replace("’", "'"))
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def topics_for(item):
    """Temes d'un article: els que indique a mà ("topics") o, si no, els que
    corresponen a les paraules clau definides a content.json > articles > topics."""
    if item.get("topics"):
        return item["topics"]
    text = (item.get("title", "") + " " + item.get("summary", "")).lower().replace("’", "'")
    return [t["id"] for t in C["articles"].get("topics", [])
            if any(re.search(k, text) for k in t["keywords"])]


# ---------------------------------------------------------------- capçalera

def header(path):
    links = []
    mobile = []
    for href, label in NAV:
        active = path == href
        cls_top = "text-neutral-900" if active else "text-neutral-700 hover:text-neutral-900"
        cls_scr = "text-white" if active else "text-neutral-200 hover:text-white"
        bar = "scale-x-100" if active else "scale-x-0 group-hover:scale-x-100"
        cur = ' aria-current="page"' if active else ""
        links.append(
            f'<a href="{href}"{cur} class="text-base font-medium transition-all duration-300 relative group px-1 py-1 {cls_top}" '
            f'data-top="{cls_top}" data-scrolled="{cls_scr}">{label}'
            f'<span class="absolute bottom-0 left-0 w-full h-0.5 bg-orange-500 transform origin-left transition-transform duration-300 {bar}"></span></a>')
        mcls = ("bg-orange-900/30 text-orange-400 border-l-4 border-orange-500" if active
                else "text-neutral-300 hover:bg-neutral-800 hover:text-white")
        mobile.append(f'<a href="{href}"{cur} class="block py-3 px-4 rounded-lg text-lg font-medium transition-all duration-200 {mcls}">{label}</a>')
    soc_top = "text-neutral-700 hover:text-orange-600 hover:bg-black/5"
    soc_scr = "text-neutral-300 hover:text-orange-500 hover:bg-white/5"
    socials = "".join(
        f'<a {ext(s["href"])} aria-label="{e(s["label"])}" class="p-2 rounded-full transition-all duration-300 transform hover:scale-110 {soc_top}" '
        f'data-top="{soc_top}" data-scrolled="{soc_scr}">{icon(SOCIAL_ICON[s["label"]], 18)}</a>'
        for s in SITE["socials"])
    msocials = "".join(
        f'<a {ext(s["href"])} aria-label="{e(s["label"])}" class="text-neutral-400 hover:text-orange-500 transition-colors">{icon(SOCIAL_ICON[s["label"]], 24)}</a>'
        for s in SITE["socials"])
    return f'''<nav id="site-nav" class="fixed top-0 left-0 right-0 z-50 transition-all duration-300 bg-transparent py-4"
  data-top="bg-transparent py-4" data-scrolled="bg-neutral-900/95 backdrop-blur-md shadow-lg py-2">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    <div class="flex justify-between items-center">
      <a href="/" class="flex-shrink-0 group flex items-center gap-2">
        <span class="text-2xl font-bold transition-colors text-neutral-900 group-hover:text-orange-600"
          data-top="text-neutral-900 group-hover:text-orange-600" data-scrolled="text-white group-hover:text-orange-500">{e(SITE["name"])}</span>
      </a>
      <div class="hidden lg:flex items-center space-x-8">
        <div class="flex items-center space-x-6">{"".join(links)}</div>
        <div class="h-6 w-px bg-neutral-300" data-top="bg-neutral-300" data-scrolled="bg-neutral-700"></div>
        <div class="flex items-center space-x-2">{socials}</div>
      </div>
      <button id="menu-toggle" type="button" aria-label="Menú" aria-expanded="false" aria-controls="mobile-menu"
        class="lg:hidden p-2 rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-orange-500 text-neutral-900 hover:bg-black/10"
        data-top="text-neutral-900 hover:bg-black/10" data-scrolled="text-white hover:bg-white/10">
        <span data-icon="open">{icon("menu", 28)}</span><span data-icon="close" hidden>{icon("x-close", 28)}</span>
      </button>
    </div>
  </div>
  <div id="mobile-menu" class="lg:hidden bg-neutral-900 border-t border-neutral-800 overflow-hidden" hidden>
    <div class="px-4 py-6 space-y-4">
      {"".join(mobile)}
      <div class="pt-4 mt-4 border-t border-neutral-800 flex space-x-6 px-4">{msocials}</div>
    </div>
  </div>
</nav>'''


# ---------------------------------------------------------------- peu

def footer():
    nav = "".join(
        f'<a href="{h}" class="block text-neutral-400 hover:text-orange-500 hover:translate-x-2 transition-all duration-300">{l}</a>'
        for h, l in FOOT_NAV)
    soc = [s for s in SITE["socials"] if s["label"] != "Instagram"]
    btns = "".join(
        f'<a {ext(s["href"])} aria-label="{e(s["label"])}" class="p-3 rounded-full bg-neutral-900 hover:bg-orange-500 text-neutral-400 hover:text-white transition-all duration-300 transform hover:scale-110 shadow-lg border border-neutral-800 hover:border-orange-500">{icon(SOCIAL_ICON[s["label"]], 22)}</a>'
        for s in soc)
    btns += f'<a href="mailto:{e(SITE["email"])}" aria-label="Correu Electrònic" class="p-3 rounded-full bg-neutral-900 hover:bg-orange-500 text-neutral-400 hover:text-white transition-all duration-300 transform hover:scale-110 shadow-lg border border-neutral-800 hover:border-orange-500">{icon("mail", 22)}</a>'
    first, last = SITE["name"].split(" ", 1)
    return f'''<footer class="bg-neutral-950 text-white pt-16 pb-8 border-t border-orange-900/30">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    <div class="grid grid-cols-1 md:grid-cols-12 gap-12 mb-12">
      <div class="md:col-span-5 space-y-6">
        <h3 class="text-2xl font-bold text-white mb-2">{first} <span class="text-orange-500">{last}</span></h3>
        <p class="text-neutral-400 leading-relaxed text-lg max-w-md">{e(SITE["tagline"])}</p>
      </div>
      <div class="md:col-span-3">
        <h3 class="text-xl font-bold text-white mb-6 border-b-2 border-orange-500 pb-2 inline-block">Navegació</h3>
        <nav class="space-y-4" aria-label="Peu de pàgina">{nav}</nav>
      </div>
      <div class="md:col-span-4">
        <h3 class="text-xl font-bold text-white mb-6 border-b-2 border-orange-500 pb-2 inline-block">Contacte</h3>
        <div class="flex flex-wrap gap-4 mb-8">{btns}</div>
        <div class="bg-neutral-900/50 p-4 rounded-lg border border-neutral-800 hover:border-orange-500/30 transition-colors">
          <p class="text-sm text-neutral-500 mb-1">Correu de contacte</p>
          <a href="mailto:{e(SITE["email"])}" class="text-lg font-medium text-orange-500 hover:text-orange-400 transition-colors break-all">{e(SITE["email"])}</a>
        </div>
      </div>
    </div>
    <div class="pt-8 border-t border-neutral-800 flex flex-col md:flex-row justify-between items-center gap-4">
      <p class="text-sm text-neutral-500 text-center md:text-left">© {YEAR} {e(SITE["name"])}. Tots els drets reservats.</p>
      <a href="#top" id="back-to-top" class="group flex items-center gap-2 text-sm text-neutral-500 hover:text-orange-500 transition-colors">Tornar a dalt
        <span class="p-2 bg-neutral-900 rounded-full group-hover:bg-orange-500 group-hover:text-white transition-all duration-300">{icon("arrow-up", 16)}</span></a>
    </div>
  </div>
</footer>'''


def social_row(size_cls="w-12 h-12", dark=False, size=20):
    out = []
    for s in SITE["socials"]:
        if dark:
            cls = f"inline-flex items-center justify-center {size_cls} bg-white/5 hover:bg-white/10 text-white rounded-full backdrop-blur-md border border-white/10 hover:border-orange-500/50 transition-all duration-300 group"
        else:
            cls = f"inline-flex items-center justify-center {size_cls} bg-white text-neutral-600 rounded-full border border-neutral-200 hover:border-orange-500 shadow-sm hover:shadow-md transition-all duration-300 transform hover:-translate-y-1 group"
        out.append(f'<a {ext(s["href"])} aria-label="Connecta en {e(s["label"])}" class="{cls}">'
                   f'{icon(SOCIAL_ICON[s["label"]], size, "transition-colors duration-300 " + SOCIAL_HOVER[s["label"]])}</a>')
    return "".join(out)


def connect_block():
    return f'''<div class="mt-24 pt-12 border-t border-neutral-200 flex flex-col items-center" data-reveal>
  <h3 class="text-2xl font-bold text-neutral-900 mb-6 tracking-tight">Connecta a les xarxes</h3>
  <div class="flex flex-wrap justify-center gap-4">{social_row()}</div>
</div>'''


# ---------------------------------------------------------------- plantilla

def page(path, body, extra_head=""):
    meta = C["pages"].get(path, C["pages"]["/"])
    canonical = BASE + (path if path != "/" else "/")
    og_img = BASE + "/assets/img/og-image.jpg"
    person = {
        "@context": "https://schema.org", "@type": "Person", "name": SITE["name"],
        "url": BASE + "/", "email": "mailto:" + SITE["email"],
        "jobTitle": "Escriptor i sociòleg", "birthPlace": "València",
        "sameAs": [s["href"] for s in SITE["socials"] if s["href"].count("/") > 3],
    }
    return f'''<!doctype html>
<html lang="ca">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(meta["title"])}</title>
<meta name="description" content="{e(meta["description"])}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:locale" content="ca_ES">
<meta property="og:site_name" content="{e(SITE["name"])}">
<meta property="og:title" content="{e(meta["title"])}">
<meta property="og:description" content="{e(meta["description"])}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/favicon-192.png" type="image/png" sizes="192x192">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/styles.css?v={ASSET_VERSION}">
<link rel="stylesheet" href="/assets/site.css?v={ASSET_VERSION}">
<script>document.documentElement.classList.add('js')</script>
<script type="application/ld+json">{json.dumps(person, ensure_ascii=False)}</script>
{extra_head}</head>
<body id="top">
<div class="min-h-screen bg-neutral-50 flex flex-col">
{header(path)}
<main class="flex-grow">
{body}
</main>
{footer()}
</div>
<script src="/assets/main.js?v={ASSET_VERSION}" defer></script>
</body>
</html>
'''


# ---------------------------------------------------------------- pàgines

def home():
    h = C["home"]
    col = h["collage"]
    collage = "".join(
        f'\n      <a href="{e(b["href"])}" class="collage-item collage-{e(b["slug"])}" title="{e(b["title"])}">'
        f'<img src="/{e(b["src"])}" alt="Coberta de {e(b["title"])}" loading="lazy"></a>' for b in col["books"])
    quotes = "".join(
        f'\n      <figure class="quote-card" data-reveal><blockquote>«{rich(q["text"])}»</blockquote>'
        f'<figcaption>{e(q["author"])}</figcaption></figure>' for q in h["quotes"])
    hero = h["hero"]
    news = ""
    if hero.get("news"):
        n = hero["news"]
        news = f'\n      <p class="mb-10 text-sm text-neutral-500"><a href="{e(n["url"])}" target="_blank" rel="noopener" class="inline-flex items-center gap-1.5 hover:text-orange-600 transition-colors">{icon("award", 16, "text-orange-500")}{e(n["text"])}</a></p>'
    first, last = SITE["name"].split(" ", 1)
    intro = h["about"][0]
    facts = "".join(f'''
<div class="about-fact">
  <div class="about-icon">{icon(a["icon"], 20)}</div>
  <div><h3>{e(a["title"])}</h3><p>{rich(a["text"])}</p></div>
</div>''' for a in h["about"][1:])
    areas = "".join(f'''
<a href="{e(a["href"])}" class="section-card group" data-reveal>
  <span class="section-card-icon">{icon(a["icon"], 22)}</span>
  <span class="section-card-body"><span class="section-card-title">{e(a["title"])}</span><span class="section-card-text">{e(a["text"])}</span></span>
  {icon("arrow-right", 18, "section-card-arrow")}
</a>''' for a in h["areas"])
    body = f'''
<section class="hero relative overflow-hidden bg-neutral-50">
  <div class="hero-media" aria-hidden="false">
    <img src="/{hero["image"]}" alt="{e(hero["image_alt"])}" width="900" height="1125" fetchpriority="high">
  </div>
  <div class="hero-content relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    <div class="hero-text text-center md:text-left" data-reveal>
      <span class="inline-block bg-orange-500 text-white px-4 py-1 rounded-full text-sm font-bold shadow-lg mb-6 uppercase tracking-wider">{e(hero["kicker"])}</span>
      <h1 class="text-5xl md:text-7xl font-bold text-neutral-900 mb-4 leading-tight tracking-tight">{first} <span class="text-orange-500">{last}</span></h1>
      <p class="hero-book text-5xl md:text-7xl font-bold text-neutral-800 mb-4 leading-tight tracking-tight italic">{e(hero["title2"])}</p>{news}
      <div class="flex flex-col sm:flex-row gap-4 justify-center md:justify-start">
        <a href="/llibres#ficcio" class="inline-flex items-center justify-center px-8 py-4 bg-orange-500 hover:bg-orange-600 text-white font-medium rounded-lg transition-all duration-300 transform hover:scale-105 shadow-lg shadow-orange-500/30">Descobreix&nbsp;<em>Terres Bàrbares</em> {icon("arrow-right", 20, "ml-2")}</a>
        <a href="/llibres" class="inline-flex items-center justify-center px-8 py-4 bg-white border-2 border-neutral-200 text-neutral-700 font-medium rounded-lg hover:border-orange-500 hover:text-orange-600 transition-all duration-300">Tots els llibres</a>
      </div>
    </div>
  </div>
</section>

<section class="py-20 bg-neutral-100 relative overflow-hidden">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
    <h2 class="section-kicker mb-10">{e(col["title"])}</h2>
    <div class="books-collage" data-reveal>{collage}
    </div>
    <div class="quotes-grid">{quotes}
    </div>
  </div>
</section>

<section class="about-section">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    <div class="about-grid">
      <figure class="about-photo" data-reveal>
        <div class="about-frame"><img src="/assets/img/vicent-flor-retrat.webp?v=2" alt="Retrat de Vicent Flor" width="640" height="720" loading="lazy"></div>
        <figcaption>Foto: Germán Caballero</figcaption>
      </figure>
      <div class="about-text" data-reveal>
        <h2 class="section-kicker">Sobre l'autor</h2>
        <p class="about-lead">{e(intro["text"])}</p>
        <div class="about-facts">{facts}</div>
      </div>
    </div>
  </div>
</section>

<section class="py-16 bg-neutral-100 border-t border-neutral-200">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    <h2 class="section-kicker mb-8">Seccions</h2>
    <div class="sections-grid">{areas}
    </div>
  </div>
</section>

<section class="py-24 bg-white border-t border-neutral-200">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    <div class="p-12 bg-neutral-50 rounded-2xl text-center border border-neutral-200 shadow-sm" data-reveal>
      <h2 class="text-3xl font-bold text-neutral-900 mb-4 tracking-tight">{e(h["follow"]["title"])}</h2>
      <p class="text-lg text-neutral-600 mb-10 font-light max-w-2xl mx-auto">{e(h["follow"]["text"])}</p>
      <div class="flex flex-wrap justify-center gap-6 mx-auto">{social_row("w-14 h-14", size=24)}</div>
    </div>
  </div>
</section>'''
    return page("/", body)


def page_header(title, intro, mb="mb-16", tracking=""):
    return f'''<div class="text-center {mb}" data-reveal>
  <h1 class="text-5xl font-bold text-neutral-900 mb-4{tracking}">{e(title)}</h1>
  <p class="text-xl text-neutral-600 max-w-3xl mx-auto{' font-light' if tracking else ''}">{e(intro)}</p>
</div>'''


def books():
    L = C["llibres"]
    secs = []
    for sec in L["sections"]:
        cards = []
        for i, b in enumerate(sec["books"]):
            row = "md:flex-row-reverse" if i % 2 else "md:flex-row"
            tags = f'<span class="px-3 py-1 bg-neutral-900 text-white text-xs font-bold rounded-full tracking-wider">{e(b["year"])}</span>'
            tags += f'<span class="px-3 py-1 bg-neutral-100 text-neutral-600 text-xs font-medium rounded-full border border-neutral-200 uppercase tracking-tighter">{e(b["publisher"])}</span>'
            if b.get("year2"):
                tags += f'<span class="px-3 py-1 bg-neutral-900 text-white text-xs font-bold rounded-full tracking-wider">{e(b["year2"])}</span>'
            if b.get("note"):
                tags += f'<span class="px-3 py-1 bg-neutral-100 text-neutral-600 text-xs font-medium rounded-full border border-neutral-200">{e(b["note"])}</span>'
            if b.get("editions"):
                tags += f'<span class="px-3 py-1 bg-neutral-100 text-neutral-600 text-xs font-medium rounded-full border border-neutral-200 uppercase tracking-tighter">{e(b["editions"])}</span>'
            if b.get("award"):
                tags += f'<span class="px-3 py-1 bg-orange-100 text-orange-700 text-xs font-bold rounded-full border border-orange-300 uppercase tracking-wider flex items-center gap-1.5 shadow-sm">{icon("award", 14, "text-orange-600")}{e(b["award"])}</span>'
            sub = f'<p class="text-xl text-neutral-500 italic font-light">{e(b["subtitle"])}</p>' if b.get("subtitle") else ""
            bid = f' id="{e(b["id"])}"' if b.get("id") else ""
            cards.append(f'''
<div{bid} class="flex flex-col {row} gap-8 items-stretch scroll-mt-24 bg-white rounded-2xl shadow-sm border border-neutral-200 hover:shadow-xl transition-all duration-500 overflow-hidden group" data-reveal>
  <div class="w-full md:w-1/3 relative bg-neutral-50 flex items-center justify-center p-8 min-h-[400px]">
    <div class="relative w-60 md:w-72 shadow-2xl transform transition-transform duration-500 group-hover:scale-105">
      <img src="/{b["cover"]}" alt="{e(b["title"])}" class="w-full h-auto object-cover rounded-sm shadow-lg border border-neutral-200" loading="lazy">
      <div class="absolute top-0 left-0 w-1.5 h-full bg-gradient-to-r from-white/30 to-transparent mix-blend-overlay"></div>
    </div>
  </div>
  <div class="w-full md:w-2/3 p-8 md:p-12 flex flex-col justify-center">
    <div class="mb-6">
      <div class="flex flex-wrap items-center gap-2 mb-4">{tags}</div>
      <h3 class="text-3xl font-bold text-neutral-900 mb-2 tracking-tight">{e(b["title"])}</h3>
      {sub}
    </div>
    <div class="book-desc text-neutral-600 mb-10 leading-relaxed font-light text-lg">{"".join(f"<p>{rich(x)}</p>" for x in b["description"].split(chr(10)*2))}</div>
    <div class="flex flex-col sm:flex-row gap-4 mt-auto">
      <a {ext(b["info_url"])} class="inline-flex items-center justify-center px-8 py-3.5 bg-white hover:bg-neutral-50 text-neutral-900 font-medium rounded-lg border border-neutral-300 hover:border-neutral-900 transition-all duration-300 transform hover:translate-y-[-2px]">Més Informació {icon("external-link", 16, "ml-2.5 opacity-50")}</a>
      <a {ext(b["buy_url"])} class="inline-flex items-center justify-center px-8 py-3.5 bg-neutral-900 hover:bg-neutral-800 text-white font-medium rounded-lg transition-all duration-300 transform hover:translate-y-[-2px] shadow-lg group/btn">{icon("shopping-cart", 18, "mr-2.5 group-hover/btn:scale-110 transition-transform")}Comprar Llibre</a>
    </div>
  </div>
</div>''')
        secs.append(f'''
<section id="{sec["id"]}">
  <div class="flex items-center gap-4 mb-10 border-b border-neutral-200 pb-4" data-reveal>
    {icon("book-open", 32, "text-orange-500")}
    <h2 class="text-4xl font-bold text-neutral-900 tracking-tight uppercase">{e(sec["title"])}</h2>
  </div>
  <div class="space-y-16">{"".join(cards)}
  </div>
</section>''')
    body = f'''<div class="min-h-screen bg-neutral-50 pt-32 pb-16">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    {page_header(L["title"], L["intro"], tracking=" tracking-tight", mb="mb-10")}
    {subnav(L["sections"])}
    <div class="space-y-24">{"".join(secs)}
    </div>
    {connect_block()}
  </div>
</div>'''
    return page("/llibres", body)


def subnav(sections):
    links = "".join(
        f'<a href="#{sec["id"]}" class="px-5 py-2 rounded-full bg-white border border-neutral-200 text-neutral-700 font-medium hover:border-orange-500 hover:text-orange-600 transition-colors">{e(sec["title"])}</a>'
        for sec in sections)
    return f'<nav class="flex flex-wrap justify-center gap-3 mb-16" aria-label="Subseccions">{links}</nav>'


def rich(t):
    """Escapa el text i converteix *així* en cursiva."""
    t = re.sub(r"\*(.+?)\*", r"<em>\1</em>", e(t))
    # [text](https://...) → enllaç extern
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
                  r'<a href="\2" target="_blank" rel="noopener" class="text-orange-600 underline underline-offset-2 hover:text-orange-700">\1</a>', t)


def section_title(sec, icon_name="book-open"):
    return f'''<div class="flex items-center gap-4 mb-8 border-b border-neutral-200 pb-4" data-reveal>
    {icon(icon_name, 28, "text-orange-500")}
    <h2 class="text-3xl font-bold text-neutral-900 tracking-tight uppercase">{e(sec["title"])}</h2>
  </div>'''


def date_key(d):
    p = (d or "").split("/")
    if not d:
        return "00000000"
    y = p[-1]; m = p[-2] if len(p) > 1 else "00"; dd = p[0] if len(p) > 2 else "00"
    return f"{y}{m.zfill(2)}{dd.zfill(2)}"


def book_attrs(a):
    if not a.get("book"):
        return ""
    return f' data-book="{e(fold(a["book"]))}" data-sort="{date_key(a.get("date"))}"'


def book_filter(sec, icon_name="feather"):
    chips = f'<button type="button" class="book-chip is-active" data-book-filter="">{e(sec.get("filter_all", "Totes"))}</button>' + "".join(
        f'<button type="button" class="book-chip" data-book-filter="{e(fold(t))}">{e(t)}</button>' for t in sec["book_filter"])
    return f'''<div class="flex flex-wrap items-end gap-x-6 gap-y-3 mb-8 border-b border-neutral-200 pb-4" data-reveal>
    <div class="flex items-center gap-4">{icon(icon_name, 28, "text-orange-500")}
    <h2 class="text-3xl font-bold text-neutral-900 tracking-tight uppercase">{e(sec["title"])}</h2></div>
    <div class="book-chips" role="group" aria-label="Filtra per llibre">{chips}</div>
  </div>'''


def entry_card(a, topics=None):
    attrs = ""
    more = ""
    if a.get("link_label"):
        more = f'\n    <p class="mt-3 text-sm"><a href="{e(a["url"])}" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-1 font-medium text-orange-600 hover:text-orange-700 hover:underline">{e(a["link_label"])}{icon("arrow-right", 16, "ml-1")}</a></p>'
    for l in a.get("links", []):
        more += f'\n    <p class="mt-2 text-sm"><a href="{e(l["url"])}" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-1 font-medium text-orange-600 hover:text-orange-700 hover:underline">{e(l["label"])}{icon("arrow-right", 16, "ml-1")}</a></p>'
    chips = ""
    if a.get("url"):
        title_html = f'<a {ext(a["url"])} class="outline-none focus:ring-2 focus:ring-amber-500 rounded-sm hover:underline decoration-amber-700 underline-offset-4 cursor-pointer">{rich(a["title"])}</a>'
    else:
        title_html = rich(a["title"])
    tag = (f'<div class="flex items-center gap-1.5">{icon("tag", 16, "text-amber-600")}<span class="text-amber-700 font-medium px-2 py-0.5 bg-amber-50 rounded-full">{e(a["tag"])}</span></div>'
           if a.get("tag") else "")
    gallery = ""
    if a.get("images"):
        def tile(im):
            if im.get("video"):
                return (f'<a href="/{e(im["video"])}" data-video target="_blank" rel="noopener" class="is-video">'
                        f'<img src="/{e(im["src"])}" alt="{e(im["alt"])}" loading="lazy"><span class="play" aria-hidden="true"></span></a>')
            return f'<a href="/{e(im["src"])}" target="_blank" rel="noopener"><img src="/{e(im["src"])}" alt="{e(im["alt"])}" loading="lazy"></a>'
        gallery = '\n    <div class="entry-gallery">' + "".join(tile(im) for im in a["images"]) + "</div>"
    body = ""
    if a.get("body"):
        paras = "".join(f"<p>{rich(t)}</p>" for t in a["body"])
        body = (f'\n    <details class="entry-body"><summary>{e(a.get("body_label", "Llegir el text sencer"))}</summary>'
                f'<div class="entry-body-text">{paras}</div></details>')
    book = ""
    if a.get("book"):
        book = f'<div class="flex items-center gap-1.5 font-semibold text-neutral-800">{icon("book-open", 16, "text-orange-500")}<span>{e(a["book"])}</span></div>\n      '
    date = (f'<div class="flex items-center gap-1.5">{icon("calendar", 16, "text-neutral-400")}<time>{e(a["date"])}</time></div>'
            if a.get("date") else "")
    summary = f'<p class="text-sm text-neutral-600 mt-2">{rich(a["summary"])}</p>' if a.get("summary") else ""
    shot = ""
    if a.get("image"):
        shot = (f'\n    <a {ext(a["url"])} class="block mt-4 rounded-lg overflow-hidden border border-neutral-200 hover:border-orange-500 transition-colors">'
                f'<img src="{e(a["image"])}" alt="{e(a.get("alt", a["title"]))}" width="{a["width"]}" height="{a["height"]}" loading="lazy" decoding="async" class="w-full h-auto"></a>')
    photo = ""
    if a.get("photo"):
        ph = a["photo"]
        fit = (" is-contain" if ph.get("fit") == "contain" else "") + (" is-large" if ph.get("size") == "large" else "")
        src_url = ph["src"] if ph["src"].startswith("http") else "/" + ph["src"]
        link = ext(a["url"]) if a.get("url") else f'href="{e(src_url)}"'
        img2 = ""
        if ph.get("src2"):
            fit += " is-stack"
            img2 = f'<img src="/{e(ph["src2"])}" alt="{e(ph.get("alt2", ""))}" loading="lazy" decoding="async">'
        photo = (f'\n  <a {link} class="entry-photo{fit}" tabindex="-1" aria-hidden="true">'
                 f'<img src="{e(src_url)}" alt="{e(ph["alt"])}" loading="lazy" decoding="async">{img2}</a>')
    if topics is not None:
        labels = {t["id"]: t["label"] for t in C["articles"]["topics"]}
        search = fold(" ".join([a["title"], a["summary"], a.get("tag", "")] + [labels[t] for t in topics]))
        attrs = f' data-article data-topics="{" ".join(topics)}" data-search="{e(search)}"'
        if topics:
            chips = '<div class="topic-chips">' + "".join(
                f'<button type="button" class="topic-chip" data-topic="{t}">#{e(labels[t])}</button>' for t in topics) + "</div>"
    return f'''
<article class="bg-white rounded-xl shadow-md hover:shadow-xl transition-all duration-300 overflow-hidden group border border-neutral-100{" has-photo" if photo else ""}" data-reveal{attrs}{book_attrs(a)}>{photo}
  <div class="p-6 md:p-8">
    <div class="flex flex-wrap items-center gap-4 mb-3 text-sm text-neutral-500">
      {book}{date}
      {tag}
    </div>
    <h3 class="text-2xl font-bold text-neutral-900 mb-1 group-hover:text-amber-700 transition-colors">
      {title_html}
    </h3>
    {summary}{more}{body}{shot}{gallery}
    {chips}
  </div>
</article>'''


def article_filters():
    topics = C["articles"]["topics"]
    counts = {t["id"]: 0 for t in topics}
    total = 0
    for sec in C["articles"]["sections"]:
        for it in sec["items"]:
            total += 1
            for t in topics_for(it):
                counts[t] += 1
    chips = '<button type="button" class="filter-chip is-active" data-filter="">Tots <span>' + str(total) + '</span></button>'
    chips += "".join(
        f'<button type="button" class="filter-chip" data-filter="{t["id"]}">{e(t["label"])} <span>{counts[t["id"]]}</span></button>'
        for t in topics if counts[t["id"]])
    return f'''<div class="article-filters" id="filtres" data-reveal>
  <label class="search-box">
    {icon("search", 20)}
    <input type="search" id="article-search" placeholder="Cerca: MuVIM, pobresa, Vox…" autocomplete="off" aria-label="Cerca als articles">
  </label>
  <div class="filter-chips" role="group" aria-label="Filtra per tema">{chips}</div>
  <p class="filter-status" id="filter-status" aria-live="polite"></p>
  <p class="filter-empty" id="filter-empty" hidden>Cap article coincideix amb la cerca. Prova amb una altra paraula o tria «Tots».</p>
</div>'''


MONTHS = ["gener", "febrer", "març", "abril", "maig", "juny", "juliol", "agost",
          "setembre", "octubre", "novembre", "desembre"]


def parse_ddmmyyyy(sdate):
    try:
        return datetime.datetime.strptime(sdate, "%d/%m/%Y").date()
    except (TypeError, ValueError):
        return None


def nice_date(sdate):
    d = parse_ddmmyyyy(sdate)
    if not d:
        return sdate or ""
    m = MONTHS[d.month - 1]
    de = "d'" if m[0] in "aeiou" else "de "
    return f"{d.day} {de}{m} de {d.year}"


def articles_page():
    A = C["articles"]
    labels = {t["id"]: t["label"] for t in A["topics"]}
    all_items = []
    for sec in A["sections"]:
        for it in sec["items"]:
            all_items.append((sec, it))
    all_items.sort(key=lambda x: parse_ddmmyyyy(x[1]["date"]) or datetime.date(1900, 1, 1), reverse=True)

    # 1) L'últim article de cada mitjà
    feats = []
    for sec in A["sections"]:
        if not sec["items"]:
            continue
        it = max(sec["items"], key=lambda i: parse_ddmmyyyy(i["date"]) or datetime.date(1900, 1, 1))
        tops = topics_for(it)
        tags = "".join(f'<span class="feat-topic">#{e(labels[t])}</span>' for t in tops[:2])
        feats.append(f"""
<div class="feat-card outlet-{sec["id"]}" data-reveal>
  <a href="/articles/?mitja={sec["id"]}#tots" class="feat-head" title="Tots els articles de {e(sec.get("note") or sec["title"])}">
    <span class="feat-outlet">{e(sec.get("note") or sec["title"])}</span>
    <span class="feat-kind">{e(sec["title"])}</span>
  </a>
  <a {ext(it["url"])} class="feat-body">
    <span class="feat-date"><span class="feat-last">Darrer article</span> · <time>{e(nice_date(it["date"]))}</time></span>
    <h3 class="feat-title">{rich(it["title"])}</h3>
    <p class="feat-summary">{rich(it["summary"])}</p>
    <div class="feat-foot"><div class="feat-topics">{tags}</div></div>
  </a>
</div>""")

    # 2) Llista completa, agrupada per anys
    outlet_chips = '<button type="button" class="filter-chip is-active" data-outlet="">Tots els mitjans</button>' + "".join(
        f'<button type="button" class="filter-chip outlet-chip outlet-{sec["id"]}" data-outlet="{sec["id"]}">{e(sec.get("note") or sec["title"])} <span>{len(sec["items"])}</span></button>'
        for sec in A["sections"] if sec["items"])
    counts = {t["id"]: 0 for t in A["topics"]}
    for _, it in all_items:
        for t in topics_for(it):
            counts[t] += 1
    topic_chips = '<button type="button" class="filter-chip is-active" data-filter="">Tots els temes</button>' + "".join(
        f'<button type="button" class="filter-chip" data-filter="{t["id"]}">{e(t["label"])} <span>{counts[t["id"]]}</span></button>'
        for t in A["topics"] if counts[t["id"]])

    groups = []
    current = None
    cards = []
    def flush():
        if current is not None:
            groups.append(f'<section class="year-group" data-article-section><h3 class="year-title">{current}</h3><div class="article-grid">{"".join(cards)}</div></section>')
    for sec, it in all_items:
        d = parse_ddmmyyyy(it["date"])
        year = d.year if d else "Altres"
        if year != current:
            flush()
            current = year
            cards = []
        tops = topics_for(it)
        search = fold(" ".join([it["title"], it["summary"], sec["title"]] + [labels[t] for t in tops]))
        chips = "".join(f'<button type="button" class="topic-chip" data-topic="{t}">#{e(labels[t])}</button>' for t in tops)
        photo_html = (f'<a {ext(it["url"])} class="a-photo" tabindex="-1" aria-hidden="true"><img src="{e(it["photo"] if it["photo"].startswith("http") else "/" + it["photo"])}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer"></a>'
                      if it.get("photo") else "")
        cards.append(f"""
<article class="a-card outlet-{sec["id"]}" data-article data-outlet="{sec["id"]}" data-topics="{" ".join(tops)}" data-search="{e(search)}">
  {photo_html}<div class="a-meta"><a class="a-outlet" href="/articles?mitja={sec["id"]}" data-outlet-link="{sec["id"]}">{e(sec.get("note") or sec["title"])}</a><span class="a-medium">{e(it.get("medium") or sec["title"])}</span><time>{e(nice_date(it["date"]))}</time></div>
  <h4 class="a-title"><a {ext(it["url"])}>{e(it["title"])}</a></h4>
  <p class="a-summary">{rich(it["summary"])}</p>
  {'<div class="topic-chips">' + chips + '</div>' if chips else ''}
</article>""")
    flush()

    body = f"""<div class="min-h-screen bg-neutral-50 pt-32 pb-16">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    {page_header(A["title"], A["intro"], mb="mb-12")}
    <section class="feat-section" aria-labelledby="ultims">
      <h2 id="ultims" class="section-kicker">Últims articles</h2>
      <div class="feat-grid">{"".join(feats)}</div>
    </section>
    <section aria-labelledby="tots">
      <h2 id="tots" class="section-kicker">Tots els articles</h2>
      <div class="article-filters" id="filtres">
        <label class="search-box">
          {icon("search", 20)}
          <input type="search" id="article-search" placeholder="Cerca: MuVIM, pobresa, Vox…" autocomplete="off" aria-label="Cerca als articles">
        </label>
        <div class="filter-row"><span class="filter-label">Mitjà</span><div class="filter-chips" role="group" aria-label="Filtra per mitjà">{outlet_chips}</div></div>
        <div class="filter-row"><span class="filter-label">Tema</span><div class="filter-chips" role="group" aria-label="Filtra per tema">{topic_chips}</div></div>
        <p class="filter-status" id="filter-status" aria-live="polite"></p>
        <p class="filter-empty" id="filter-empty" hidden>Cap article coincideix amb la cerca. Prova amb una altra paraula o tria «Tots».</p>
      </div>
      {"".join(groups)}
    </section>
    {connect_block()}
  </div>
</div>"""
    return page("/articles", body)


def sectioned_page(key, path, icons, empty=None, footer_html=""):
    P = C[key]
    secs = []
    for sec in P["sections"]:
        note = f'<p class="text-neutral-500 -mt-4 mb-8">{e(sec["note"])}</p>' if sec.get("note") else ""
        if sec["items"]:
            inner = "".join(entry_card(a, topics_for(a) if key == "articles" else None) for a in sec["items"])
        else:
            inner = f'<p class="text-neutral-600 text-lg bg-white rounded-xl border border-neutral-100 p-8 text-center" data-reveal>{e(empty or "")}</p>'
        secs.append(f'''
<section id="{sec["id"]}" data-article-section>
  {(book_filter(sec, icons.get(sec["id"], "feather") if key == "en_parlen" else icons.get(sec["id"], "book-open")) if sec.get("book_filter") else section_title(sec, icons.get(sec["id"], "book-open"))) if len(P["sections"]) > 1 or sec.get("book_filter") else ""}
  {note}
  <div class="flex flex-col gap-6"{(' data-book-list' + (' data-keep-order' if sec.get("keep_order") else '') + ' data-empty="' + (sec.get("filter_empty") or ("Encara no hi ha entrevistes d’aquest tema." if key == "entrevistes" else "Encara no hi ha ressenyes d’aquest llibre.")) + '"') if sec.get("book_filter") else ""}>{inner}
  </div>
</section>''')
    body = f'''<div class="min-h-screen bg-neutral-50 pt-32 pb-16">
  <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
    {page_header(P["title"], P["intro"], mb="mb-10")}
    {subnav(P["sections"]) if len(P["sections"]) > 1 else ""}
    {article_filters() if key == "articles" else ""}
    <div class="space-y-20">{"".join(secs)}
    </div>
    {footer_html}
    {connect_block()}
  </div>
</div>'''
    return page(path, body)


def research():
    P = C["investigacio"]
    items = []
    for p in P["items"]:
        ph = p.get("photo")
        if ph:
            if isinstance(ph, str):
                ph = {"src": ph}
            pic = f'<img src="/{e(ph["src"])}" alt="{e(ph.get("alt", ""))}" loading="lazy" decoding="async">'
            pcls = "r-photo is-contain" if ph.get("fit") == "contain" else "r-photo"
        else:
            pic = f'<span class="r-ph-type">{e(p["type"])}</span><span class="r-ph-year">{e(p["year"])}</span>'
            pcls = f"r-photo r-ph r-ph-{p['color']}"
        extra = f'<p class="r-editors">{e(p["editors"])}</p>' if p.get("editors") else ""
        items.append(f'''
<article class="r-card" data-reveal>
  <a {ext(p["url"])} class="{pcls}" tabindex="-1" aria-hidden="true">{pic}</a>
  <div class="r-body">
    <div class="flex flex-wrap items-center gap-3 mb-3">
      <span class="px-3 py-1 rounded-full text-sm font-medium bg-{p["color"]}-100 text-{p["color"]}-700">{e(p["type"])}</span>
      <div class="flex items-center text-neutral-500 text-sm">{icon("calendar", 16, "mr-1")}{e(p["year"])}</div>
    </div>
    <h2 class="r-title"><a {ext(p["url"])}>{e(p["title"])}</a></h2>
    <div class="flex items-start text-sm text-neutral-500">{icon("file-text", 16, "mr-2 mt-0.5 shrink-0")}<span class="italic">{e(p["venue"])}</span></div>
    {extra}
  </div>
</article>''')
    dn = P["dialnet"]
    body = f'''<div class="min-h-screen bg-neutral-50 pt-32 pb-16">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    {page_header(P["title"], P["intro"], mb="mb-12")}
    <div class="r-grid">{"".join(items)}
    </div>
    <p class="text-center text-lg text-neutral-600 mt-12">Llista completa de publicacions: <a {ext(dn["url"])} class="font-medium text-orange-600 hover:text-orange-500 underline underline-offset-4">{e(dn["text"])}</a></p>
    {connect_block()}
  </div>
</div>'''
    return page("/investigacio", body)


def redirect_page(target):
    return f'''<!doctype html>
<html lang="ca">
<head>
<meta charset="utf-8">
<title>Redirigint…</title>
<link rel="canonical" href="{BASE}{target.split('#')[0]}">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace({json.dumps(target)})</script>
</head>
<body><p>Aquesta pàgina s'ha mogut a <a href="{target}">{BASE}{target}</a>.</p></body>
</html>
'''


def not_found():
    body = '''<div class="min-h-screen bg-neutral-50 pt-32 pb-16 flex items-center">
  <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
    <h1 class="text-5xl font-bold text-neutral-900 mb-4">Pàgina no trobada</h1>
    <p class="text-xl text-neutral-600 mb-10">La pàgina que busques no existeix o ha canviat d'adreça.</p>
    <a href="/" class="inline-flex items-center px-10 py-4 bg-orange-500 hover:bg-orange-600 text-white font-medium rounded-lg transition-all duration-300 shadow-lg shadow-orange-500/30">Tornar a l'inici</a>
  </div>
</div>'''
    return page("/404", body, '<meta name="robots" content="noindex">\n')


# ---------------------------------------------------------------- escriptura

def write(rel, content):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("escrit", rel)


def main():
    # Les pàgines s'escriuen com a carpeta/index.html perquè GitHub Pages les
    # servisca amb adreces netes (/llibres, /articles/opinio...).
    write("index.html", home())
    write("llibres/index.html", books())
    write("en-parlen/index.html", sectioned_page(
        "en_parlen", "/en-parlen", {"ressenyes": "feather", "lectors": "heart"}))
    write("premis/index.html", sectioned_page("premis", "/premis", {"premis": "award"}))
    write("entrevistes/index.html", sectioned_page(
        "entrevistes", "/entrevistes", {"premsa": "file-text", "radio": "mic", "tv": "video"}))
    write("articles/index.html", articles_page())
    write("investigacio/index.html", research())
    A = C["actes"]
    contact = (f'<p class="text-center text-lg text-neutral-600 mt-16">{e(A["contact"])}'
               f'<a href="mailto:{e(SITE["email"])}" class="font-medium text-orange-600 hover:text-orange-500 underline underline-offset-4">{e(SITE["email"])}</a>.</p>')
    write("actes/index.html", sectioned_page(
        "actes", "/actes", {"presentacions": "calendar", "clubs-de-lectura": "user", "xarrades": "mic"}, A["empty"], contact))
    write("404.html", not_found())
    # Adreces antigues de la web de Hostinger: redirigeixen a les noves.
    for old, new in C["redirects"].items():
        write(old.strip("/") + "/index.html", redirect_page(new))

    today = datetime.date.today().isoformat()
    urls = list(C["pages"].keys())
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"  <url><loc>{BASE}{u}</loc><lastmod>{today}</lastmod></url>")
    sm.append("</urlset>\n")
    write("sitemap.xml", "\n".join(sm))
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")

    lines = [f"# {SITE['name']}", "", f"> {SITE['tagline']}", "",
             f"Contacte: {SITE['email']}", "", "## Pàgines", ""]
    for u in urls:
        lines.append(f"- [{C['pages'][u]['title']}]({BASE}{u}): {C['pages'][u]['description']}")
    lines += ["", "## Llibres", ""]
    for sec in C["llibres"]["sections"]:
        for b in sec["books"]:
            sub = f": {b['subtitle']}" if b.get("subtitle") else ""
            lines.append(f"- {b['title']}{sub} ({b['publisher']}, {b['year']}). {b['info_url']}")
    write("llms.txt", "\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
