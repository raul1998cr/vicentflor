#!/usr/bin/env python3
"""Busca articles nous de Vicent Flor als mitjans on publica i els afegeix a
src/content.json, a la secció de la pàgina /articles que correspon a cada mitjà.

Ús:  python3 src/update_articles.py        (després: python3 src/build.py)

Fonts (definides a src/content.json > articles > sections > source):
  - diarilaveu:  canal RSS de l'autor a Diari La Veu (articles d'opinió)
  - laveudelsllibres: ressenyes (#elsmeusllibres). Diari La Veu les publica amb un altre
                     perfil d'autor ("vicent-flor-director-de-la-institucio-alfons-el-ma"):
                     se'n llegeix el canal RSS, i també els enllaços a La Veu dels Llibres
                     de la pàgina d'autor principal
  - eldiario:    pàgina d'autor a elDiario.es (Comunitat Valenciana)

Per a cada article nou es llegeix la pàgina i se n'agafa el títol, la data i la
descripció (meta description). No necessita dependències ni claus.
"""
import datetime
import html
import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "src", "content.json")
UA = "Mozilla/5.0 (compatible; vicentflor.com-actualitzador/1.0; +https://vicentflor.com)"

# Fins on es mira enrere (per a completar la llista amb tot el que hi ha publicat).
BACKFILL_SINCE = datetime.date(2000, 1, 1)

DIARILAVEU_AUTHORS = {
    "opinio": "vicent-flor",
    "ressenyes": "vicent-flor-director-de-la-institucio-alfons-el-ma",
}


def fetch(url, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ca,es;q=0.8"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.geturl(), r.read().decode("utf-8", "replace")
        except Exception as ex:  # noqa: BLE001
            last = ex
            if getattr(ex, "code", None) in (403, 404, 410):
                break
            time.sleep(2 + 3 * i)
    raise RuntimeError(f"No s'ha pogut llegir {url}: {last}")


def meta(page, *names):
    for n in names:
        for pat in (rf'<meta[^>]+(?:property|name)=["\']{re.escape(n)}["\'][^>]*content=["\']([^"\']*)["\']',
                    rf'<meta[^>]+content=["\']([^"\']*)["\'][^>]*(?:property|name)=["\']{re.escape(n)}["\']'):
            m = re.search(pat, page, re.I)
            if m and m.group(1).strip():
                return html.unescape(html.unescape(m.group(1))).strip()
    return ""


def clean_title(t):
    t = html.unescape(t or "")
    t = re.sub(r"\s*[|\-–]\s*(Diari La Veu|La Veu dels Llibres|elDiario\.es|eldiario\.es).*$", "", t, flags=re.I)
    return t.strip()


def shorten(s, n=260):
    s = re.sub(r"\s+", " ", s or "").strip()
    if len(s) <= n:
        return s
    cut = s[:n].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        return datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).date()
    except ValueError:
        pass
    try:
        return parsedate_to_datetime(s).date()
    except (TypeError, ValueError):
        return None


def tkey(title):
    """Clau per a comparar títols: sense cometes, apòstrofs ni puntuació."""
    t = (title or "").lower().replace("’", "'").replace("`", "'")
    t = re.sub(r"[«»“”\"'‘’.,:;!?¿¡()…–—-]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def norm(url):
    """Clau per a detectar duplicats: el slug de l'article, sense l'id numèric.
    La Veu publica el mateix article a laveudelsllibres.cat/noticia/<id>/<slug>
    i a diarilaveu.cat/laveudelsllibres/.../<slug>-<id>/."""
    url = url.split("#")[0].split("?")[0].rstrip("/").lower()
    slug = url.rsplit("/", 1)[-1]
    slug = re.sub(r"-\d+$", "", re.sub(r"\.html?$", "", slug))
    return slug if len(slug) > 15 else re.sub(r"^https?://(www\.)?", "", url)


def first_paragraph(page):
    """Primer paràgraf de text de l'article (quan la pàgina no porta resum)."""
    m = re.search(r"<h1[\s>]", page, re.I)
    body = page[m.start():] if m else page
    for p in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S | re.I):
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", p))).strip()
        if len(t) >= 120 and "cookie" not in t.lower():
            return t
    return ""


def article_details(url, fallback_title="", fallback_date=None, fallback_desc=""):
    final, page = fetch(url)
    title = clean_title(meta(page, "og:title", "twitter:title") or fallback_title)
    if not title:
        m = re.search(r"<title>(.*?)</title>", page, re.S | re.I)
        title = clean_title(html.unescape(m.group(1))) if m else url
    d = parse_date(meta(page, "article:published_time", "date", "DC.date.issued")) or fallback_date
    if not d:
        m = re.search(r'"datePublished"\s*:\s*"([^"]+)"', page)
        d = parse_date(m.group(1)) if m else None
    desc = meta(page, "og:description", "description", "twitter:description") or fallback_desc
    if not desc or tkey(desc) == tkey(title):
        desc = first_paragraph(page) or fallback_desc
    authors = " ".join([meta(page, "author", "article:author", "cXenseParse:author")] +
                       re.findall(r'"author"\s*:\s*(?:\[\s*)?\{[^}]*"name"\s*:\s*"([^"]+)"', page))
    return {"url": final if final.startswith("http") else url, "title": title, "date": d, "summary": shorten(desc),
            "author_ok": "vicent flor" in authors.lower() if authors.strip() else None}


# ------------------------------------------------------------------ fonts

def diarilaveu_feed(slug, since):
    """Canal RSS d'un perfil d'autor de Diari La Veu (paginat amb ?paged=N; alguns
    perfils tornen sempre tots els articles, i aleshores es para quan no n'hi ha de nous)."""
    out = []
    seen = set()
    for page_no in range(1, 15):
        url = f"https://www.diarilaveu.cat/author/{slug}/feed/" + (f"?paged={page_no}" if page_no > 1 else "")
        try:
            _, xml = fetch(url)
        except RuntimeError as ex:
            if page_no == 1:
                raise
            print("  (fi del canal)", ex)
            break
        root = ET.fromstring(xml.encode("utf-8"))
        items = root.findall("./channel/item")
        if not items:
            break
        oldest = None
        fresh = 0
        for it in items:
            link = (it.findtext("link") or "").strip()
            if not link or link in seen:
                continue
            seen.add(link)
            fresh += 1
            d = parse_date(it.findtext("pubDate"))
            oldest = d if oldest is None or (d and d < oldest) else oldest
            desc = re.sub(r"<[^>]+>", " ", html.unescape(it.findtext("description") or ""))
            desc = re.sub(r"\s*The post .*$", "", desc).strip()
            out.append({"url": link, "title": html.unescape(it.findtext("title") or "").strip(),
                        "date": d, "summary": shorten(desc), "_fetch": False})
        if not fresh or (oldest and oldest < since):
            break
    return out


def source_diarilaveu(since):
    """Articles d'opinió: canal RSS del perfil d'autor principal."""
    return diarilaveu_feed(DIARILAVEU_AUTHORS["opinio"], since)


def source_laveudelsllibres(since):
    """Ressenyes: canal RSS del perfil de ressenyes i enllaços a La Veu dels Llibres
    que surten a la pàgina d'autor principal de Diari La Veu."""
    out = diarilaveu_feed(DIARILAVEU_AUTHORS["ressenyes"], since)
    for c in out:
        # El canal dona enllaços /societat/... que no existeixen (404): les ressenyes són a
        # /laveudelsllibres/infollibres/... amb el mateix nom i número.
        c["url"] = re.sub(r"diarilaveu\.cat/societat/", "diarilaveu.cat/laveudelsllibres/infollibres/", c["url"])
        c["_fetch"] = True  # el canal no porta resum: s'agafa de la pàgina de l'article
        c["_keep_on_error"] = True  # si la pàgina falla, s'afegeix igualment amb les dades del canal
    _, page = fetch("https://www.diarilaveu.cat/author/vicent-flor/")
    links = []
    for m in re.finditer(r'href=["\'](https?://(?:www\.)?(?:laveudelsllibres\.cat|diarilaveu\.cat/laveudelsllibres)/[^"\']+)["\']', page):
        u = html.unescape(m.group(1))
        if u not in links and not re.search(r"/(categoria|category|tag|author|autor)/", u):
            links.append(u)
    return out + [{"url": u, "_fetch": True} for u in links]


def source_eldiario(since):
    _, page = fetch("https://www.eldiario.es/autores/vicent_flor/")
    links = []
    for m in re.finditer(r'href=["\']((?:https?://www\.eldiario\.es)?/comunitat-valenciana/[^"\']+_\d+_\d+\.html)["\']', page):
        u = m.group(1)
        if u.startswith("/"):
            u = "https://www.eldiario.es" + u
        if u not in links:
            links.append(u)
    return [{"url": u, "_fetch": True, "_need_author": True} for u in links]


SOURCES = {"diarilaveu": source_diarilaveu, "laveudelsllibres": source_laveudelsllibres, "eldiario": source_eldiario}


# ------------------------------------------------------------------ fotos i sèries

PHOTO_SOURCES = {"eldiario", "laveudelsllibres"}


def enrich(sections):
    """Afegeix la foto (og:image) als articles d'elDiario.es i La Veu dels Llibres
    que no en tenen i, a elDiario.es, mou cada article a la secció de la seua sèrie
    (#capaltard o #colpcultural) segons el que diu la pàgina de l'article."""
    by_series = {s["series"]: s for s in sections if s.get("series")}
    for sec in sections:
        if sec.get("source") not in PHOTO_SOURCES:
            continue
        for it in list(sec["items"]):
            need_photo = not it.get("photo")
            need_series = bool(by_series) and sec.get("series") and not it.get("series")
            if not (need_photo or need_series):
                continue
            try:
                _, page = fetch(it["url"])
            except Exception as ex:  # noqa: BLE001
                print("  ERROR foto", it["url"], ex)
                continue
            if need_photo:
                img = meta(page, "og:image", "twitter:image")
                if img:
                    it["photo"] = html.unescape(img)
            if need_series:
                low = page.lower()
                found = [k for k in by_series if k in low]
                if len(found) != 1 and "colpcultural" in by_series:
                    # Sense marca a la pàgina: les de cultura van a #colpcultural.
                    found = ["colpcultural" if re.search(r"/cultura/|eldiario-de-la-cultura", it["url"]) else "capaltard"]
                    found = [f for f in found if f in by_series]
                if len(found) == 1:
                    it["series"] = found[0]
                    dest = by_series[found[0]]
                    if dest is not sec:
                        sec["items"].remove(it)
                        dest["items"].append(it)
                        print("  ~ ", it["title"], "->", dest["id"])
            time.sleep(1)
    for sec in sections:
        sec["items"].sort(key=sort_key, reverse=True)


# ------------------------------------------------------------------ principal

def to_ddmmyyyy(d):
    return d.strftime("%d/%m/%Y") if isinstance(d, datetime.date) else (d or "")


def sort_key(item):
    try:
        return datetime.datetime.strptime(item["date"], "%d/%m/%Y").date()
    except (KeyError, ValueError):
        return datetime.date(1900, 1, 1)


def main():
    with open(CONTENT, encoding="utf-8") as f:
        data = json.load(f)
    sections = data["articles"]["sections"]
    known = {}
    for u in data["articles"].get("exclude", []):  # articles que Vicent ha demanat llevar
        known[norm(u)] = {"url": u}
    for t in data["articles"].get("exclude_titles", []):  # també per títol (pot tornar amb una altra URL)
        known[tkey(t)] = {"title": t}
    for sec in sections:
        for it in sec["items"]:
            known[norm(it["url"])] = it
            known[tkey(it["title"])] = it

    added = 0
    errors = 0
    for sec in sections:
        src = sec.get("source")
        if src not in SOURCES:
            continue
        existing_dates = [sort_key(i) for i in sec["items"] if sort_key(i).year > 1900]
        since = BACKFILL_SINCE if not existing_dates else min(BACKFILL_SINCE, min(existing_dates))
        print(f"== {sec['title']} ({src})")
        try:
            candidates = SOURCES[src](since)
        except Exception as ex:  # noqa: BLE001
            print("  ERROR llegint la font:", ex)
            errors += 1
            continue
        for c in candidates:
            if norm(c["url"]) in known or (c.get("title") and tkey(c["title"]) in known):
                continue
            keep = c.pop("_keep_on_error", False)
            try:
                need_author = c.pop("_need_author", False)
                if c.pop("_fetch", False) or not c.get("summary") or not c.get("date"):
                    c = article_details(c["url"], c.get("title", ""), c.get("date"), c.get("summary", ""))
                if not need_author:
                    c["author_ok"] = None  # l'autoria ja la garanteix la font (canal de l'autor)
                elif c.get("author_ok") is not True:
                    c["author_ok"] = False
            except Exception as ex:  # noqa: BLE001
                print("  ERROR llegint", c["url"], ex)
                errors += 1
                if not (keep and c.get("title") and c.get("date")):
                    continue
            if norm(c["url"]) in known or tkey(c["title"]) in known:
                continue
            if c.get("author_ok") is False:
                print("  - descartat (no és de Vicent Flor):", c["title"])
                continue
            if c.get("date") and c["date"] < since:
                continue
            item = {"date": to_ddmmyyyy(c.get("date")), "tag": sec["tag"], "title": c["title"],
                    "url": c["url"], "summary": c.get("summary", "")}
            sec["items"].append(item)
            known[norm(item["url"])] = item
            known[tkey(item["title"])] = item
            added += 1
            print("  + ", item["date"], item["title"])
            time.sleep(1)
        sec["items"].sort(key=sort_key, reverse=True)

    enrich(sections)

    with open(CONTENT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"Articles nous: {added}. Errors: {errors}.")
    # Si totes les fonts fallen, que l'automatització ho marque com a error.
    if errors and not added and errors >= len([s for s in sections if s.get("source") in SOURCES]):
        sys.exit(1)


if __name__ == "__main__":
    main()
