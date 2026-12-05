# vicentflor.com

Web estàtica de Vicent Flor, publicada amb GitHub Pages a https://vicentflor.com.
Substitueix la web anterior feta amb Hostinger Horizons.

## Com està feta

Les pàgines HTML es generen amb un script de Python, sense dependències:

```
python3 src/build.py
```

- `src/content.json`: tots els textos i dades (llibres, ressenyes, entrevistes, premis, articles, investigació, actes, xarxes socials i títols de cada pàgina).
- `src/icons.json`: icones SVG.
- `src/build.py`: genera `index.html`, `/llibres/`, `/en-parlen/`, `/articles/`, `/investigacio/`, `/actes/`, `404.html`, `sitemap.xml`, `robots.txt`, `llms.txt` i les redireccions de les adreces antigues (`/publicacions`, `/articles/opinio`, `/articles/ressenyes`).

Per a afegir un article, una ressenya o un acte: afegir una entrada a la llista corresponent de `src/content.json`, executar l'script i pujar també els HTML generats.

Format d'una entrada (articles, en parlen, actes):

```json
{"date": "04/03/2026", "tag": "Diari La Veu", "title": "Títol", "url": "https://...", "summary": "Resum breu."}
```

## Recursos

- `assets/styles.css`: CSS de Tailwind de la web original (no s'edita).
- `assets/site.css`: estils propis i classes noves.
- `assets/main.js`: menú mòbil, capçalera en fer scroll i animacions.
- `assets/img/`: portades i imatges (WebP).
- `CNAME`: domini personalitzat de GitHub Pages.

## Articles automàtics

Cada divendres, l'automatització `.github/workflows/actualitza-articles.yml` executa
`src/update_articles.py`, que llig els articles nous de Vicent Flor a Diari La Veu
(canal RSS de l'autor), La Veu dels Llibres i elDiario.es, els afegeix a la secció
corresponent de `/articles` i publica la web. També es pot llançar a mà des de la
pestanya Actions › Actualitza articles › Run workflow.

## Temes i cercador d'articles

Cada article rep temes automàticament segons les paraules clau definides a
`src/content.json > articles > topics` (expressions regulars sobre el títol i el resum).
Per a fixar-los a mà en un article concret, afegir-hi `"topics": ["cultura-museus", ...]`.
La pàgina /articles permet filtrar per tema i cercar per paraules (sense accents);
els filtres es poden compartir amb l'adreça, p. ex. `/articles?tema=cultura-museus&q=muvim`.

## Allotjament i còpies

Repositori: `raul1998cr/vicentflor` (GitHub Pages, branca `main`, arrel; domini al fitxer `CNAME`).
Cada divendres es fa una còpia de seguretat completa del repositori (bundle + zip).
