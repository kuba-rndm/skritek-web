#!/usr/bin/env python3
"""Builds the two public pages from zdroj/dum.html (one source, both views):
technicky/index.html = the technical description (the root is the hub from novy/build_novy.py).
Run after every edit of zdroj/dum.html, then commit all three."""
import re
from pathlib import Path

HERE = Path(__file__).parent
src = (HERE / "zdroj" / "dum.html").read_text(encoding="utf-8")


def main_block(html, view):
    m = re.search(rf'<main id="{view}" data-view[^>]*>.*?</main>\n', html, re.S)
    assert m, view
    return m


def build(keep, drop, depth):
    html = src
    html = html.replace(main_block(html, drop).group(0), "")
    html = html.replace(f'<main id="{keep}" data-view hidden>', f'<main id="{keep}" data-view>')
    up = "../" * depth
    tale, tech = "/", "/technicky/"

    cur = ' aria-current="page"'
    nav_tale = '<a href="/novy/skritek/" id="nav-skritci"' + (cur if keep == "skritci" else "") + ">"
    nav_tech = '<a href="/technicky/" id="nav-technicky"' + (cur if keep == "technicky" else "") + ">"
    html = html.replace('<a href="#technicky" id="nav-technicky">', nav_tech)
    html = html.replace('<a href="#skritci" id="nav-skritci">', nav_tale)
    # tale first in the switcher
    html = re.sub(r'(<a href="/technicky/" id="nav-technicky"[^>]*>.*?</a>)(<a href="/" id="nav-skritci"[^>]*>.*?</a>)', r"\2\1", html, flags=re.S)
    html = html.replace('href="#technicky"', f'href="{tech}"').replace('href="#skritci"', f'href="{tale}"')
    html = html.replace('="obrazky/', f'="{up}obrazky/').replace("url(obrazky/", f"url({up}obrazky/")
    # the old hash switcher: show() goes, old links with #technicky / #skritci redirect
    html = re.sub(r'  const views = \["technicky", "skritci"\];.*?  show\(\);\n',
                  '  const go = () => { const h = location.hash.slice(1);\n'
                  '    if (h === "technicky" && location.pathname === "/") location.replace("/technicky/");\n'
                  '    if (h === "skritci" && location.pathname !== "/") location.replace("/"); };\n'
                  '  go(); addEventListener("hashchange", go);\n',
                  html, count=1, flags=re.S)
    if keep == "technicky":
        html = html.replace("<title>Skřítek Claude a jeho kamarádi", "<title>Dům se skřítky, technicky")
        html = tech_page(html)
    return html


def tech_page(html):
    og = ('<meta property="og:title" content="Skřítek technicky: Claude Code s pamětí v obyčejných složkách">'
          '<meta property="og:description" content="Jak funguje Kubova knihovna pro Clauda: paměť, návody, pravidla, kontrola a záloha. Totéž jako pohádky na skritek.kubanovak.cz.">'
          '<meta property="og:image" content="https://skritek.kubanovak.cz/og-technicky.jpg"><meta property="og:type" content="article">'
          '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://skritek.kubanovak.cz/og-technicky.jpg">')
    if 'og:image' not in html:
        html = html.replace('</title>', '</title>' + og, 1)
    """The technical page on its own (Kuba 13. 12.): no switch to the tale, no legend of the old map,
    diagrams that fit the width, and what the shared copy gives today."""
    html = re.sub(r'<nav class="prep" aria-label="Způsob čtení">.*?</nav>', "", html, count=1, flags=re.S)
    html = html.replace("Technicky, nebo jako pohádka: stejné kapitoly, vyber si.",
                        'Tady technicky. Totéž si můžeš přečíst i jako <a href="/">pohádky</a>, nebo přímo na <a href="https://github.com/kuba-rndm/kuba-claude_shared">GitHubu</a>.')
    html = re.sub(r'<div class="u-tabs" role="tablist">.*?</div>', "", html, count=1, flags=re.S)
    html = re.sub(r'<ol class="legenda" data-p="leg" hidden>.*?</ol>', "", html, count=1, flags=re.S)
    html = html.replace('<p style="margin-top:40px"><a href="/">Totéž jako pohádka →</a></p>',
                        '<p style="margin-top:40px"><a href="/novy/skritek/">Totéž jako pohádka →</a> · <a href="/">Rozcestník</a></p>')
    extra = ('<dt>Bez Clauda</dt><dd>Pro ChatGPT, Gemini nebo málo limitů je v repu <code>LEHKA-CESTA.md</code>: jeden text, který AI nemusí nic otevírat; '
             'na <a href="https://git.kubanovak.cz">git.kubanovak.cz</a> ho najdeš pod přepínačem „ChatGPT, Gemini“.</dd>'
             '<dt>Licence</dt><dd>Používat a upravovat pro sebe, svůj tým a přátele, klidně i při placené práci. Nepřeprodávat. Tři převzaté skilly mají Apache-2.0.</dd>'
             '<dt>Výměna</dt><dd>Co ti funguje líp, pošli jako issue nebo pull request do složky <code>prispevky/</code>; co Kuba převezme, bude v dalším exportu s odkazem na tebe. '
             'Zpětná vazba bez GitHubu: <a href="https://git.kubanovak.cz/zpetna-vazba/">mini dotazník</a>.</dd></dl>')
    html = html.replace('<code>JAK-TO-FUNGUJE.md</code>.</dd></dl>', '<code>JAK-TO-FUNGUJE.md</code>.</dd>' + extra, 1)
    css = ('<style>/* 13. 12.: no switch, the overview diagram full width with the chapter list under it, diagrams scale to the column */\n'
           '.dia-wrap svg{width:100%;height:auto;display:block}.dia{min-width:0}\n'
           '.uvod{grid-template-columns:minmax(0,1fr)}.u-side{position:static}.u-side .toc{columns:2;column-gap:48px}.u-side .toc li{break-inside:avoid}.zoom-s{display:none}\n'
           '@media (max-width:700px){.u-side .toc{columns:1}}\n'
           '.lead a{color:inherit;text-decoration:underline;text-underline-offset:3px}\n</style>')
    return html.replace("</head>", css + "</head>", 1)


# The root is the hub since 13. 12. 2026 (novy/build_novy.py writes it); the tale itself lives at /novy/skritek/ as an article.
# (HERE / "index.html").write_text(build("skritci", "technicky", 0), encoding="utf-8")
(HERE / "technicky").mkdir(exist_ok=True)
(HERE / "technicky" / "index.html").write_text(build("technicky", "skritci", 1), encoding="utf-8")
print("index.html (pohádka), technicky/index.html (technicky)")
