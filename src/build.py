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
ASSET_VERSION = datetime.date.today().strftime("%Y%m%d")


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

NAV = [("/", "Presentació"), ("/llibres", "Llibres"), ("/articles/opinio", "Opinió"),
       ("/articles/ressenyes", "Ressenyes"), ("/publicacions", "Publicacions")]
FOOT_NAV = [("/", "Presentació"), ("/articles", "Articles"), ("/publicacions", "Publicacions"),
            ("/llibres", "Llibres")]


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
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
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
    f = h["featured"]
    first, last = SITE["name"].split(" ", 1)
    about = "".join(f'''
<div class="bg-neutral-50 rounded-xl p-8 shadow-sm border-l-4 border-neutral-200 hover:border-orange-500 hover:shadow-lg transition-all duration-500 group" data-reveal>
  <div class="flex flex-col sm:flex-row items-start gap-6">
    <div class="p-4 bg-white rounded-full text-neutral-500 shadow-sm shrink-0 group-hover:bg-orange-500 group-hover:text-white transition-all duration-500">{icon(a["icon"], 28)}</div>
    <div>
      <h3 class="text-2xl font-medium text-neutral-900 mb-3 group-hover:text-orange-600 transition-colors">{e(a["title"])}</h3>
      <p class="text-neutral-600 leading-relaxed font-light text-lg">{e(a["text"])}</p>
    </div>
  </div>
</div>''' for a in h["about"])
    areas = "".join(f'''
<div data-reveal>
  <a href="{e(a["href"])}" class="block p-8 bg-neutral-800 rounded-lg shadow-lg hover:shadow-orange-900/20 transition-all duration-300 transform hover:scale-105 group border border-neutral-700 hover:border-orange-500/50">
    <div class="w-14 h-14 bg-neutral-900 border border-neutral-700 rounded-lg flex items-center justify-center mb-6 group-hover:bg-orange-500 group-hover:border-orange-500 transition-colors duration-500">{icon(a["icon"], 28, "text-orange-500 group-hover:text-white transition-colors duration-500")}</div>
    <h3 class="text-2xl font-medium text-white mb-3 group-hover:text-orange-400 transition-colors">{e(a["title"])}</h3>
    <p class="text-neutral-400 font-light">{e(a["text"])}</p>
    <div class="mt-6 flex items-center text-orange-500 font-medium text-sm group-hover:text-orange-400">EXPLORAR {icon("arrow-right", 24, "ml-2 w-4 h-4 transform group-hover:translate-x-2 transition-transform")}</div>
  </a>
</div>''' for a in h["areas"])
    body = f'''
<section class="relative min-h-screen flex items-center justify-center overflow-hidden pt-20">
  <div class="absolute inset-0 z-0">
    <div class="absolute inset-0 bg-gradient-to-br from-neutral-900/95 via-neutral-800/90 to-orange-950/40 z-10"></div>
    <img src="/{h["hero_image"]}" alt="{e(SITE["name"])}" class="w-full h-full object-cover grayscale opacity-60" fetchpriority="high">
    <div class="absolute bottom-0 left-0 w-full h-1 bg-gradient-to-r from-transparent via-orange-500 to-transparent opacity-80 z-20"></div>
  </div>
  <div class="relative z-20 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
    <div data-reveal>
      <h1 class="text-5xl md:text-7xl font-bold text-white mb-6 leading-tight tracking-tight">{first} <span class="text-orange-500">{last}</span></h1>
      <p class="text-xl md:text-2xl text-neutral-300 mb-8 max-w-3xl mx-auto font-light">{e(h["subtitle"])}</p>
      <div class="flex flex-wrap justify-center gap-4 mb-10">{social_row(dark=True)}</div>
      <div class="flex justify-center">
        <a href="/llibres" class="inline-flex items-center px-10 py-4 bg-orange-500 hover:bg-orange-600 text-white font-medium rounded-lg transition-all duration-300 transform hover:scale-105 shadow-lg shadow-orange-500/30">Descobrir Llibres {icon("arrow-right", 20, "ml-2")}</a>
      </div>
    </div>
  </div>
</section>

<section class="py-20 bg-neutral-100 relative overflow-hidden">
  <div class="absolute top-0 right-0 w-1/2 h-full bg-gradient-to-l from-orange-500/5 to-transparent skew-x-12"></div>
  <div class="max-w-7xl mx-auto px-6 lg:px-8 relative z-10">
    <div class="bg-white rounded-2xl shadow-xl overflow-hidden border border-neutral-200" data-reveal>
      <div class="flex flex-col md:flex-row">
        <div class="md:w-2/5 relative min-h-[400px]">
          <img src="/{f["image"]}" alt="{e(f["image_alt"])}" class="absolute inset-0 w-full h-full object-cover" loading="lazy">
          <div class="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent md:bg-gradient-to-r"></div>
          <div class="absolute top-6 left-6 bg-orange-500 text-white px-4 py-1 rounded-full text-sm font-bold shadow-lg">{e(f["badge"])}</div>
        </div>
        <div class="md:w-3/5 p-10 md:p-14 flex flex-col justify-center">
          <h2 class="text-sm font-bold text-orange-600 uppercase tracking-widest mb-2">{e(f["kicker"])}</h2>
          <h3 class="text-4xl font-bold text-neutral-900 mb-2">{e(f["title"])}</h3>
          <p class="text-xl text-neutral-500 italic mb-6">{e(f["subtitle"])}</p>
          <p class="text-neutral-600 text-lg leading-relaxed mb-8">{e(f["text"])}</p>
          <div class="flex flex-col sm:flex-row gap-4 mt-auto">
            <a {ext(f["buy_url"])} class="inline-flex items-center justify-center px-8 py-3 bg-neutral-900 hover:bg-neutral-800 text-white font-medium rounded-lg transition-all duration-300 shadow-lg group">{icon("shopping-cart", 18, "mr-2 group-hover:scale-110 transition-transform")}Comprar Ara</a>
            <a href="/llibres" class="inline-flex items-center justify-center px-8 py-3 bg-white border-2 border-neutral-200 text-neutral-700 font-medium rounded-lg hover:border-orange-500 hover:text-orange-600 transition-all duration-300">Veure Tots els Llibres {icon("arrow-right", 18, "ml-2")}</a>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="py-24 bg-white relative overflow-hidden">
  <div class="max-w-4xl mx-auto px-6 lg:px-8 relative z-10">
    <div class="text-center mb-16" data-reveal>
      <h2 class="text-4xl md:text-5xl font-light text-neutral-900 mb-6 tracking-tight">Sobre <span class="font-medium text-orange-600">l'Autor</span></h2>
      <div class="w-24 h-1 bg-gradient-to-r from-orange-300 to-orange-500 mx-auto rounded-full"></div>
    </div>
    <div class="flex flex-col gap-6">{about}
    </div>
  </div>
</section>

<section class="py-20 bg-neutral-900 border-t border-orange-900/30">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    <h2 class="text-4xl font-light text-white mb-12 text-center tracking-tight">Àrees d'<span class="text-orange-500 font-medium">Activitat</span></h2>
    <div class="grid grid-cols-1 md:grid-cols-3 gap-8">{areas}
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
            if b.get("editions"):
                tags += f'<span class="px-3 py-1 bg-neutral-100 text-neutral-600 text-xs font-medium rounded-full border border-neutral-200 uppercase tracking-tighter">{e(b["editions"])}</span>'
            if b.get("award"):
                tags += f'<span class="px-3 py-1 bg-orange-100 text-orange-700 text-xs font-bold rounded-full border border-orange-300 uppercase tracking-wider flex items-center gap-1.5 shadow-sm">{icon("award", 14, "text-orange-600")}{e(b["award"])}</span>'
            sub = f'<p class="text-xl text-neutral-500 italic font-light">{e(b["subtitle"])}</p>' if b.get("subtitle") else ""
            cards.append(f'''
<div class="flex flex-col {row} gap-8 items-stretch bg-white rounded-2xl shadow-sm border border-neutral-200 hover:shadow-xl transition-all duration-500 overflow-hidden group" data-reveal>
  <div class="w-full md:w-1/3 relative bg-neutral-50 flex items-center justify-center p-8 min-h-[400px]">
    <div class="relative w-48 md:w-56 shadow-2xl transform transition-transform duration-500 group-hover:scale-105">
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
    <p class="text-neutral-600 mb-10 leading-relaxed font-light text-lg">{e(b["description"])}</p>
    <div class="flex flex-col sm:flex-row gap-4 mt-auto">
      <a {ext(b["buy_url"])} class="inline-flex items-center justify-center px-8 py-3.5 bg-neutral-900 hover:bg-neutral-800 text-white font-medium rounded-lg transition-all duration-300 transform hover:translate-y-[-2px] shadow-lg group/btn">{icon("shopping-cart", 18, "mr-2.5 group-hover/btn:scale-110 transition-transform")}Comprar Llibre</a>
      <a {ext(b["info_url"])} class="inline-flex items-center justify-center px-8 py-3.5 bg-white hover:bg-neutral-50 text-neutral-900 font-medium rounded-lg border border-neutral-300 hover:border-neutral-900 transition-all duration-300 transform hover:translate-y-[-2px]">Més Informació {icon("external-link", 16, "ml-2.5 opacity-50")}</a>
    </div>
  </div>
</div>''')
        secs.append(f'''
<section>
  <div class="flex items-center gap-4 mb-10 border-b border-neutral-200 pb-4" data-reveal>
    {icon("book-open", 32, "text-orange-500")}
    <h2 class="text-4xl font-bold text-neutral-900 tracking-tight uppercase">{e(sec["title"])}</h2>
  </div>
  <div class="space-y-16">{"".join(cards)}
  </div>
</section>''')
    body = f'''<div class="min-h-screen bg-neutral-50 pt-32 pb-16">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    {page_header(L["title"], L["intro"], tracking=" tracking-tight")}
    <div class="space-y-24">{"".join(secs)}
    </div>
    {connect_block()}
  </div>
</div>'''
    return page("/llibres", body)


def article_list(key, path):
    A = C[key]
    items = "".join(f'''
<article class="bg-white rounded-xl shadow-md hover:shadow-xl transition-all duration-300 overflow-hidden group border border-neutral-100" data-reveal>
  <div class="p-6 md:p-8">
    <div class="flex flex-wrap items-center gap-4 mb-3 text-sm text-neutral-500">
      <div class="flex items-center gap-1.5">{icon("calendar", 16, "text-neutral-400")}<time>{e(a["date"])}</time></div>
      <div class="flex items-center gap-1.5">{icon("tag", 16, "text-amber-600")}<span class="text-amber-700 font-medium px-2 py-0.5 bg-amber-50 rounded-full">{e(a["tag"])}</span></div>
    </div>
    <h3 class="text-2xl font-bold text-neutral-900 mb-1 group-hover:text-amber-700 transition-colors">
      <a {ext(a["url"])} class="outline-none focus:ring-2 focus:ring-amber-500 rounded-sm hover:underline decoration-amber-700 underline-offset-4 cursor-pointer">{e(a["title"])}</a>
    </h3>
    <p class="text-sm text-neutral-600 mt-2">{e(a["summary"])}</p>
  </div>
</article>''' for a in A["items"])
    mb = "mb-20" if key == "opinio" else "mb-12"
    body = f'''<div class="min-h-screen bg-neutral-50 pt-32 pb-16">
  <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
    {page_header(A["title"], A["intro"])}
    <div class="{mb}">
      <div class="flex flex-col gap-6">{items}
      </div>
    </div>
    {connect_block()}
  </div>
</div>'''
    return page(path, body)


def publications():
    P = C["publicacions"]
    items = []
    for p in P["items"]:
        link = ""
        if p.get("url") and p["url"] != "#":
            link = f'<a {ext(p["url"])} class="inline-flex items-center px-6 py-3 bg-amber-700 hover:bg-amber-800 text-white font-medium rounded-lg transition-all duration-300 transform hover:scale-105 shadow-md hover:shadow-lg whitespace-nowrap">Vore més {icon("external-link", 18, "ml-2")}</a>'
        items.append(f'''
<div class="bg-white rounded-xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:scale-[1.02] overflow-hidden group" data-reveal>
  <div class="p-6 md:p-8">
    <div class="flex flex-col md:flex-row md:items-start md:justify-between gap-4 mb-4">
      <div class="flex-grow">
        <div class="flex flex-wrap items-center gap-3 mb-3">
          <span class="px-3 py-1 rounded-full text-sm font-medium bg-{p["color"]}-100 text-{p["color"]}-700">{e(p["type"])}</span>
          <div class="flex items-center text-neutral-500 text-sm">{icon("calendar", 16, "mr-1")}{e(p["year"])}</div>
        </div>
        <h2 class="text-2xl font-bold text-neutral-900 mb-2 group-hover:text-amber-700 transition-colors">{e(p["title"])}</h2>
        <p class="text-neutral-600 mb-3">{e(p["summary"])}</p>
        <div class="flex items-center text-sm text-neutral-500">{icon("file-text", 16, "mr-2")}<span class="italic">{e(p["venue"])}</span></div>
      </div>
      {link}
    </div>
  </div>
</div>''')
    note = f'<p class="text-center text-neutral-600 mt-12">{e(P["note"])}</p>' if P.get("note") else ""
    body = f'''<div class="min-h-screen bg-neutral-50 pt-32 pb-16">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    {page_header(P["title"], P["intro"], mb="mb-12")}
    <div class="space-y-6">{"".join(items)}
    </div>
    {note}
    {connect_block()}
  </div>
</div>'''
    return page("/publicacions", body)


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
    opinio = article_list("opinio", "/articles/opinio")
    write("articles/opinio/index.html", opinio)
    # /articles mostra el mateix que /articles/opinio (com a la web original),
    # amb l'adreça canònica apuntant a /articles/opinio.
    write("articles/index.html", opinio)
    write("articles/ressenyes/index.html", article_list("ressenyes", "/articles/ressenyes"))
    write("publicacions/index.html", publications())
    write("404.html", not_found())

    today = datetime.date.today().isoformat()
    urls = ["/", "/llibres", "/articles/opinio", "/articles/ressenyes", "/publicacions"]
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
