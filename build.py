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
    return html


# The root is the hub since 13. 12. 2026 (novy/build_novy.py writes it); the tale itself lives at /novy/skritek/ as an article.
# (HERE / "index.html").write_text(build("skritci", "technicky", 0), encoding="utf-8")
(HERE / "technicky").mkdir(exist_ok=True)
(HERE / "technicky" / "index.html").write_text(build("technicky", "skritci", 1), encoding="utf-8")
print("index.html (pohádka), technicky/index.html (technicky)")
