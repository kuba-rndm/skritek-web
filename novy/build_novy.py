#!/usr/bin/env python3
"""Builds the preview of the new skritek.kubanovak.cz in /novy/ (next to the live page, which stays untouched).

  novy/index.html          hub, type version: the tales as one sentence with characters on their words (old hub in novy/a/)
  novy/skritek/index.html  the elf tale as full-screen chapters; text and "doopravdy" side come from zdroj/dum.html
  novy/robot/index.html    robot on the sandbox: draft text (sharing and the whole), 1-bit + one pink metro line
  novy/delfin/index.html   dolphin tale, nautical chart illustrations (13. 12.)
  novy/varianty/index.html three ways to bring in the technical version, the built one and two sketches

Run: python3 novy/build_novy.py (from the repo root or anywhere). Pages are noindex until Kuba switches them live."""
import html as H
import re
from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parent.parent
NOVY = ROOT / "novy"
_new = ROOT / "zdroj" / "dum-novy.html"  # preview source (12. 12. 2026 text); falls back to the live source
src = (_new if _new.exists() else ROOT / "zdroj" / "dum.html").read_text(encoding="utf-8")

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Lora:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Inter:wght@400;500;600;700'
         '&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;600&display=swap">')
BAR = ('<header class="bar"><a href="https://kubanovak.cz">kubanovak.cz</a>'
       '<a href="https://git.kubanovak.cz">Vyzkoušej to se svým Claudem →</a></header>')
FOOT = ('<footer class="pata"><span><a href="https://git.kubanovak.cz">git.kubanovak.cz</a> · <a href="https://git.kubanovak.cz/zpetna-vazba/">Zpětná vazba</a></span>'
        '<span><a href="https://www.linkedin.com/in/kubanovak">LinkedIn</a> / <a href="https://www.instagram.com/kubanovak">Instagram</a> / <a href="mailto:me@kubanovak.cz">Mail</a></span>'
        '<q class="motto">Design makes everything possible and creativity can change the world.</q><a href="https://kubanovak.cz">kubanovak.cz</a></footer>')


def page(title, desc, body_class, body, thumb):
    return f"""<!DOCTYPE html>
<html lang="cs"><head><meta charset="utf-8">
<title>{H.escape(title)}</title>
<meta name="description" content="{H.escape(desc)}">
<meta name="robots" content="noindex">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta property="og:title" content="{H.escape(title)}"><meta property="og:description" content="{H.escape(desc)}"><meta property="og:image" content="https://skritek.kubanovak.cz{thumb}"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://skritek.kubanovak.cz{thumb}">
{FONTS}
<link rel="stylesheet" href="/novy/kniha.css">
</head><body class="{body_class}">
{body}
</body></html>
"""


# ---------- elf tale from the shared source ----------
def main_of(view):
    return re.search(rf'<main id="{view}" data-view[^>]*>(.*?)</main>', src, re.S).group(1)


tale = main_of("skritci")
tech = main_of("technicky")
tale = re.sub(r'<section class="band-map".*?</section>', "", tale, flags=re.S)
tale_body, _, tale_end = tale.partition("<h2>Co je co</h2>")
chapters = []
for m in re.finditer(r'<h2 id="(s\d)"><span class="kap">(.*?)</span>(.*?)</h2>(.*?)(?=<h2 id="s\d"|$)', tale_body, re.S):
    sid, kap, title, rest = m.groups()
    imgs = re.findall(r'<img src="obrazky/([^"]+)" alt="([^"]*)"', rest)
    paras = re.sub(r"<figure>.*?</figure>", "", rest, flags=re.S).strip()
    chapters.append(dict(id=sid, kap=kap, title=title, imgs=imgs, html=paras))
assert len(chapters) == 6, len(chapters)

techs = {}
for sec in re.findall(r'<section class="tk">.*?</section>', tech, re.S):
    m = re.search(r'<h2 id="t(\d)"><span class="kap">(.*?)</span>(.*?)</h2>', sec)
    if not m:
        continue
    n, kap, title = m.groups()
    mob = re.search(r'<ol class="mob"[^>]*>(.*?)</ol>', sec, re.S)
    txt = re.search(r'<div class="tk-text">(.*?)</div>\s*</section>', sec, re.S)
    techs["s" + n] = dict(title=title, steps=mob.group(1) if mob else "", text=txt.group(1).strip() if txt else "")

# picture per chapter: first one, except the evening (the chronicler carries the chapter)
PICK = {"s6": "kyano/k2-kronikar.jpg"}

five = re.search(r"<ol>(.*?)</ol>", tale_end, re.S).group(1)


def tech_block(sid, full_href):
    t = techs.get(sid)
    if not t:
        return ""
    return (f'<div class="tech"><span class="kap">Doopravdy</span><h2 tabindex="-1">{t["title"]}</h2>'
            f'<ol class="kroky">{t["steps"]}</ol>{t["text"]}'
            f'<p class="vic"><a href="{full_href}">Celý technický popis s diagramem →</a></p></div>')


def bar_html(pages, home="/novy/", has_tech=True):
    dots = "".join(f'<button type="button" aria-label="{H.escape(p)}"></button>' for p in pages)
    switch = ('<div class="prepinac" role="group" aria-label="Způsob čtení">'
              '<button type="button" data-rezim="pohadka" aria-pressed="true">Pohádka</button>'
              '<button type="button" data-rezim="doopravdy" aria-pressed="false" title="Klávesa T">Doopravdy</button></div>') if has_tech else ""
    return (f'<nav class="lista" aria-label="Listování"><a class="lista-domu" href="{home}">← Úvod</a>'
            f'<span class="lista-nazev" aria-live="polite"></span><div class="tecky">{dots}</div>{switch}'
            '<button type="button" class="lista-zpet" aria-label="Předchozí stránka">←</button>'
            '<button type="button" class="lista-dal" aria-label="Další stránka">→</button></nav>')


def spread(pid, i, name, img, alt, inner, cls=""):
    side = ""  # text always on the same side (Kuba 12. 12.)
    lazy = ' loading="lazy"' if i > 1 else ""
    return (f'<section class="list{side}{cls}" id="{pid}" data-nazev="{H.escape(name)}" aria-label="{H.escape(name)}">'
            f'<div class="strana-obr"><img src="{img}" alt="{H.escape(alt)}" width="1200" height="800"{lazy}></div>'
            f'<div class="strana-text"><div class="text-in">{inner}</div></div></section>')


NAVOD = ('<p class="navod">Listuj kolečkem, šipkami <kbd>←</kbd> <kbd>→</kbd> nebo klikem na obrázek. '
         '<b>Doopravdy</b> (klávesa <kbd>T</kbd>) ukáže, jak to funguje ve skutečnosti.</p>')


def words(html):
    return len(re.sub(r"<[^>]+>", " ", html).split())


def paginate(paras, budget):
    """Split a chapter's paragraphs into pages of at most `budget` words (never splits a paragraph)."""
    pages, cur, n = [], [], 0
    for para in paras:
        w = words(para)
        if cur and n + w > budget:
            pages.append(cur); cur, n = [], 0
        cur.append(para); n += w
    if cur:
        pages.append(cur)
    # avoid a tiny last page: pull one paragraph back
    if len(pages) > 1 and sum(words(x) for x in pages[-1]) < budget * 0.3:
        pages[-2].extend(pages.pop())
    return pages


def tech_short(sid, full_href):
    t = techs.get(sid)
    if not t:
        return ""
    first = re.search(r"<p>.*?</p>", t["text"], re.S)
    return (f'<div class="tech"><span class="kap">Doopravdy</span><h2 tabindex="-1">{t["title"]}</h2>'
            f'<ol class="kroky">{t["steps"]}</ol>'
            f'<p class="vic"><a href="{full_href}">Celý technický popis s diagramem →</a></p></div>')


def book(pages, folder, title, desc, theme, thumb):
    """Tale as one plain article (Kuba 13. 12.: no page turning). pages: dicts with id, nazev, img, alt, html, tech (optional).
    A continuation page (id with "-") joins its chapter without a picture; "Doopravdy" folds once under each chapter."""
    out_s, used = [], set()
    for i, pg in enumerate(pages):
        cont = "-" in pg["id"] and pg["id"] not in ("co-je-co",)
        fig = ""
        if not cont and pg.get("img") and pg["img"] not in used:
            used.add(pg["img"])
            sym = " sym" if "/symboly/" in pg["img"] or "s-kukacka" in pg["img"] else ""
            lazy = ' loading="lazy"' if i > 1 else ""
            fig = f'<figure class="{sym.strip()}"><img src="{pg["img"]}" alt="{H.escape(pg["alt"])}"{lazy}></figure>'
        html = pg["html"].replace(NAVOD, "")
        if cont:
            html = re.sub(r'^<span class="kap">.*?</span>', "", html)
        tech = pg.get("tech") or ""
        nxt = pages[i + 1] if i + 1 < len(pages) else None
        show_tech = tech and not (nxt and (nxt.get("tech") or "") == tech)
        dop = (f'<details class="dop"><summary>Doopravdy: {re.search(r"<h2[^>]*>(.*?)</h2>", tech).group(1)}</summary>{tech}</details>' if show_tech else "")
        out_s.append(f'<section id="{pg["id"]}">{fig}{html}{dop}</section>')
    bar = ('<header class="lista"><a href="/">← Úvod</a><a href="https://git.kubanovak.cz">Vyzkoušej to se svým Claudem →</a></header>')
    body = f'{bar}<main class="clanek">{"".join(out_s)}</main>{FOOT}'
    out = page(title, desc, theme, body, thumb).replace('/novy/kniha.css', '/novy/clanek.css').replace('<meta name="robots" content="noindex">\n', "")
    (NOVY / folder).mkdir(exist_ok=True)
    (NOVY / folder / "index.html").write_text(out, encoding="utf-8")

MOTTO = '<p class="motto-k"><q>Design makes everything possible and creativity can change the world.</q></p>'
K = "/obrazky/kyano/"
KS = "/obrazky/kyano/symboly/"
KN = "/novy/obrazky/kyano/"
# pictures per chapter, used in order for its pages (cyanotype only)
ELF_IMGS = {
    "s1": [(K + "p1-dum.jpg", None), (KN + "kyano-police.jpg", "Police v pracovně: knihy, krabice s cedulkami a krabice s nářadím, kyanotypie."),
           (KN + "kyano-veci.jpg", "Skřítek uprostřed, kolem papírové věci domu spojené nitěmi, kyanotypie."), (KS + "s-lednice.jpg", "Lednice polepená papírky."), (KS + "s-zongler.jpg", "Skřítek žongluje s krabicemi.")],
    "s2": [(K + "p2-rano.jpg", None), (KN + "s-kukacka.jpg", "Hodiny s kukačkou.")],
    "s3": [(K + "k1-dilna.jpg", None), (KS + "s-dilna.jpg", "Skřítek u rozbalené krabice s nářadím a knížkami."), (KN + "kyano-police.jpg", "Police s knihami a krabicemi."), (KN + "kyano-piskoviste-sirka.jpg", "Zahrada s pískovištěm, kyanotypie.")],
    "s4": [(K + "k3-piskoviste.jpg", None), (KS + "s-lupa.jpg", "Skřítka s lupou."), (K + "k4-prestavbar.jpg", None), (KS + "s-hodiny.jpg", "Přesýpací hodiny.")],
    "s5": [(K + "k3-hodiny.jpg", None), (KS + "s-stolek.jpg", "Stolek s kartičkami a větrníkem."), (KN + "s-schranka.jpg", "Schránka a dopis.")],
    "s6": [(K + "k2-uklizec.jpg", None), (K + "k2-kronikar.jpg", None), (K + "k3-noc.jpg", None)],
}
ELF_BUDGET = 80


def build_skritek():
    pages, toc = [], []
    for c in chapters:
        paras = re.findall(r"<p>.*?</p>", c["html"], re.S)
        chunks = paginate(paras, ELF_BUDGET)
        pool = ELF_IMGS[c["id"]]
        toc.append(f'<li><a href="#{c["id"]}" data-skok="{c["id"]}"><b>{c["kap"]}</b><span>{c["title"]}</span></a></li>')
        for k, ch in enumerate(chunks):
            img, alt = pool[k % len(pool)]
            if alt is None:
                alt = next((a for f, a in c["imgs"] if img.endswith(f)), c["imgs"][0][1])
            head = (f'<span class="kap">{c["kap"]}</span><h2 tabindex="-1">{c["title"]}</h2>' if k == 0
                    else f'<span class="kap">{c["kap"]} · {c["title"]}</span>')
            pages.append(dict(id=c["id"] if k == 0 else f'{c["id"]}-{k + 1}', nazev=f'{c["kap"]} · {c["title"]}' + (f" ({k + 1})" if k else ""),
                              img=img, alt=alt, html=head + "".join(ch), tech=tech_short(c["id"], f'/technicky/#t{c["id"][1]}')))
    cover = dict(id="obalka", nazev="Dům se skřítky", img=K + "mapa-dum.jpg", cls=" obalka",
                 alt="Kyanotypie: uprostřed skřítek Claude u police s knihami a krabicemi, od něj vedou nitě k věcem v domě.",
                 html='<span class="kap">Pohádka 1 ze 3 · 6 min</span><h1 tabindex="-1">Dům se skřítky</h1>'
                      '<p>O skřítkovi, který každé ráno všechno zapomene, a o domě, který si pamatuje za něj. Drobným písmem v závorkách je vždycky, co která věc znamená doopravdy.</p>'
                      f'<ol class="obsah">{"".join(toc)}</ol>{NAVOD}')
    items = re.findall(r"<li>.*?</li>", five, re.S)
    end0 = dict(id="co-je-co", nazev="Co je co", img=K + "k3-noc.jpg", alt="Dobrou noc: dům spí a drobní skřítci ještě tiše dokončují noční práci.",
                html='<span class="kap">Na konec</span><h2 tabindex="-1">Co je co</h2>' f'<ol class="body5">{"".join(items[:3])}</ol>')
    end = dict(id="konec", nazev="Co je co (2)", img=KS + "s-koste.jpg", alt="Skřítek zametá koštětem.",
               html='<span class="kap">Na konec · Co je co</span>'
                    f'<ol class="body5" start="4">{"".join(items[3:])}</ol>'
                    '<p><a class="cta" href="https://git.kubanovak.cz">Vyzkoušej to se svým Claudem →</a></p>'
                    '<p class="dalsi"><a href="/technicky/">Technický popis s diagramy</a><a href="/">Úvod</a></p>')
    book([cover] + pages + [end0, end], "skritek", "Dům se skřítky · Skřítek Claude",
         "Pohádka v kyanotypii o skřítkovi, který každé ráno všechno zapomene, a o domě, který si pamatuje za něj: osobní pracovní systém designéra na Claude Code. Každou kapitolu jde otočit na to, jak to funguje doopravdy.",
         "t-skritek", "/novy/obrazky/og-skritek.jpg")


def co(t):
    return f'<span class="co"> ({t})</span>'


# ---------- robot on the sandbox: sharing and building your own castle ----------
R = "/novy/obrazky/robot/"
ROBOT = [
    ("k1", "Kubovo pískoviště", "r1", "Kubovo pískoviště: hrad s věžemi, most a silnička, vedle otevřená bedna s nářadím. Robot Claude poplácává věž lopatkou.",
     [f"Kuba má za domem <strong>pískoviště</strong>{co('repo kuba-claude')}. Stojí v něm hrad s věžemi, most a silnička, vedle bedna s lopatkami a formičkami.",
      f"Staví v něm s <strong>robotem Claudem</strong>{co('Claude Code')}. Robot sám neví, kde co je. Pískoviště mu to řekne: která formička je na věže a co se minule sesypalo.",
      "Robot s pískovištěm postaví víc, než by postavil sám."],
     ("Nejsilnější pohromadě", ["Pravidla, paměť, know-how, skilly a skripty v jednom repu. Skill se dá vzít i samotný, nejvíc ale umí s knihovnou a pravidly kolem."])),
    ("k2", "Postav si vlastní", "r2", "Dvě zahrady za plotem. Robot nese kbelík přes plot k sousedovi.",
     ["Přes plot se nakloní soused. „Taky bych chtěl takové pískoviště.“",
      "„Tak si postav vlastní,“ řekne Kuba. „Klidně začni mým. Naklonuj si ho k sobě na zahradu celé. Nebo začni od písku a půjč si jen lopatky a formičky.“",
      f"Robot se nejdřív zeptá, co soused rád staví a jak velké má pískoviště{co('jedna otázka: co děláš, jak AI používáš, jaký máš tarif')}. Pak přenese, co si soused vybere. Kubovy soukromé krabice zůstanou doma{co('klienti a osobní věci v kopii nejsou')}.",
      f"„A co když mám jiného robota?“ Kuba mu podá jednu kartičku s nákresem. Tu přečte každý robot{co('lehká cesta: jeden text pro ChatGPT a Gemini')}."],
     ("Očištěná kopie", ["Kopie <code>kuba-claude_shared</code> je bez soukromých věcí. Na <a href=\"https://git.kubanovak.cz\">git.kubanovak.cz</a> je text pro tvého Clauda: nejdřív se zeptá, kdo jsi, pak ji s tebou projde a vezme jen to, co odsouhlasíš. Pro ChatGPT a Gemini je tam přepínač na lehkou cestu, jeden text, který nic neotevírá."])),
    ("k3", "Tvůj hrad", "r3", "Robot boří jednu věž a vedle roste nová. Kolečko veze nové hračky, stará hračka leží v koši.",
     ["Teď je to sousedovo pískoviště. Hraje si a boří. Věž, která se nehodí, shodí a postaví jinou.",
      f"Nosí si svoje hračky a vyhazuje ty staré{co('smaže, co nepotřebuje, přidá vlastní skilly')}.",
      "Za týden už to není Kubův hrad, ale sousedův."],
     ("Tvoje pravidla", ["<code>CLAUDE.md</code> a paměť se přepíšou na tebe. Claude navrhne, co nechat a co přidat, a tvůj profil zapíše do <code>memory/</code>. Proto drž svou kopii jako soukromou."])),
    ("k4", "Okoukej přes plot", "r4", "Robot na stoličce kouká přes plot a bere si kopii nového jeřábku. Původní jeřábek zůstává na místě.",
     [f"Kuba staví dál. Skoro každý týden přibude něco nového{co('kopie se obnovuje každý pátek')}.",
      "Soused může kdykoli kouknout přes plot, okoukat stavby a půjčit si novou hračku. Kubova hračka přitom zůstane u Kuby.",
      "„A když ti něco rozbiju?“ „Neboj,“ řekne Kuba. „Mně nic neukradneš, ani nerozbiješ.“",
      f"„A když postavím lepší lopatku?“ „Podej mi ji přes plot,“ směje se Kuba. „Když se mi bude hodit, dám ji do bedny a připíšu, že je od tebe{co('příspěvek do složky prispevky/')}.“"],
     ("Novinky a výměna", ["Řekni svému Claudovi, ať se podívá, co je nového v Kubově kopii. Vybere s tebou, co si vzít, a tvoje úpravy nepřepíše.",
                            "Co ti funguje líp, pošli jako issue nebo pull request do <code>prispevky/</code>; co Kuba převezme, bude v dalším exportu s odkazem na tebe. Používat a upravovat to můžeš pro sebe, tým i při placené práci, jen to neprodávej dál."])),
]


def build_robot():
    pages = [dict(id="obalka", nazev="Robot na pískovišti", img=R + "r2-1bit.png", alt="Dvě zahrady za plotem a robot, který nese kopii pískoviště k sousedovi.",
                  html='<span class="kap">Pohádka 3 ze 3 · 2 min</span><h1 tabindex="-1">Robot na pískovišti</h1>'
                       '<p>O sdílení a o stavbě vlastního hradu. Vezmi si Kubovo pískoviště celé, nebo jen lopatku, a postav si svoje.</p>'
                       '<ol class="obsah">' + "".join(f'<li><a href="#{k}" data-skok="{k}"><b>Kapitola {n}</b><span>{t}</span></a></li>' for n, (k, t, *_) in enumerate(ROBOT, 1)) + '</ol>' + NAVOD)]
    for n, (k, t, img, alt, paras, (tt, tp)) in enumerate(ROBOT, 1):
        pages.append(dict(id=k, nazev=f"Kapitola {n} · {t}", img=f"{R}{img}-1bit.png", alt=alt,
                          html=f'<span class="kap">Kapitola {n}</span><h2 tabindex="-1">{t}</h2>' + "".join(f"<p>{x}</p>" for x in paras),
                          tech=f'<div class="tech"><span class="kap">Doopravdy</span><h2 tabindex="-1">{tt}</h2>' + "".join(f"<p>{x}</p>" for x in tp) + "</div>"))
    pages.append(dict(id="konec", nazev="Tvoje pískoviště", img=R + "r5-1bit.png", alt="Večer z výšky: ulice s pískovišti, v každém jiná stavba, spojuje je jedna růžová linka.",
                      html='<span class="kap">Na konec</span><h2 tabindex="-1">Tvoje pískoviště</h2>'
                           '<p>Večer je na ulici pískovišť víc a každé vypadá jinak. Některá začala Kubovým hradem, jiná jen jeho lopatkou.</p>'
                           '<p><a class="cta" href="https://git.kubanovak.cz">git.kubanovak.cz →</a></p>'
                           '<p class="dalsi"><a href="/novy/skritek/">Dům se skřítky</a><a href="/">Úvod</a></p>'))
    book(pages, "robot", "Robot na pískovišti · Skřítek Claude",
         "Krátká pohádka v 1bit pixelu o sdílené kopii osobního systému na Claude Code: postav si vlastní pískoviště, půjč si, co se hodí, a okoukej novinky.",
         "t-robot", "/novy/obrazky/og-robot.jpg")


# ---------- dolphin at the river mouth: the knowledge base and skills ----------
D = "/novy/obrazky/delfin/"
DELFIN = [
    ("k1", "Delfín u ústí", "m-k1", "Námořní mapa: delfín v ústí řeky zdraví papírové lodičky s dopisy z městečka, pod hladinou leží potopená loď.",
     ["Kousek od městečka, tam kde se řeka vlévá do moře, žije <strong>delfín Claude</strong>" + co("Claude Code") + ".",
      "Řeka mu každý den přinese lodičky s otázkami z města: jak pojmenovat cukrárnu, jak napsat dopis, jak nakreslit ceduli.",
      "Delfín je chytrý, jenže s každým přílivem zapomene, co věděl. Všechno důležité proto leží dole na dně."],
     ("Paměť v souborech", ["Každý rozhovor začíná od nuly. Co má Claude vědět, žije v textových souborech v repu, které si na začátku přečte."])),
    ("k2", "Potopená knihovna", "m-k2", "Řez potopenou lodí: chodby s tabulemi, v nich truhličky s cedulkami a mušlemi, delfín se noří a malá rybka plave napřed.",
     ["Na dně leží stará loď a v ní přes sto truhliček" + co("knowledge/, poznámky s know-how") + ". Na každé visí cedulka, co v ní je" + co("rozcestník README") + ".",
      "Delfín nikdy neotvírá všechny. Loď má chodby a nad každou visí tabule, čí je" + co("obory: design, texty, maily, projekty…") + ". Zaplave jen do té, kterou dnes potřebuje, přečte cedulky a vezme dvě tři truhličky.",
      "Když jich je potřeba víc, pošle napřed malou rybku" + co("subagent, skill brief-z-podkladu") + ". Ta je projde a donese mu jen lísteček s tím, co pro dnešek platí.",
      "Na víčku má každá truhlička mušli: bílá říká „ověřené“, šedá „jen tušíme“" + co("zdroj a jistota u každé poznámky") + "."],
     ("Knihovna know-how", ["Ve složce <code>knowledge/</code> je jedna poznámka na jedno téma, se zdrojem a jistotou (vysoká, střední, nízká). Tvrzení v ní mají štítek důkaz, praxe nebo hypotéza.",
                           "Povinně se čte jen jádro <code>CLAUDE.md</code> a tabulka vzorců. Zbytek je za stránkami oborů v <code>obory/</code>: Claude otevře jen obor, do kterého úkol patří. Když je podkladů hodně, skill <code>brief-z-podkladu</code> je dá přečíst subagentovi a vrátí krátký brief s pravidly doslova."])),
    ("k3", "Triky v lahvích", "m-k3", "Delfín šťouchá do řady lahví se vzkazy, tečkované čáry je spojují s truhličkami na dně.",
     ["Kolem lodi plavou láhve se vzkazy. V každé je jeden <strong>trik</strong>" + co("skill: návod na jednu práci") + ": jak vymyslet jméno, jak napsat nabídku, jak zkontrolovat smlouvu.",
      "Vzkaz neříká jen co dělat. Říká taky, které truhličky otevřít a jaké nářadí si vzít" + co("skill odkazuje na know-how a nástroje") + ".",
      "Když přijde lodička s cedulí pro cukrárnu, delfín sáhne po láhvi Jména."],
     ("Skilly", ["Skill je složka se souborem <code>SKILL.md</code>, šablonami a skripty. Claude si ho otevře, když na něj úkol sedí, a skill mu řekne, které poznámky z knihovny číst."])),
    ("k4", "Mapa útesů", "m-k4", "Mapa pobřeží: útesy s červenými křížky a rozbitými lodičkami, delfín plave po tečkované bezpečné trase.",
     ["U ústí jsou útesy. Kde se kdy nějaká lodička rozbila, je na mapě červený křížek" + co("seznam pastí") + ".",
      "Než delfín vyrazí, podívá se na mapu. Na stejném útesu se nerozbije dvakrát.",
      "A když najde nový, nakreslí křížek hned. Zítra by si nevzpomněl."],
     ("Pasti", ["<code>knowledge/pasti/</code> jsou rozdělené po oborech (vizuál a značka, texty a nabídky, čísla a skilly, systém). Čtou se jen před prací v tom oboru: co se pokazilo a jak tomu příště zabránit."])),
    ("k5", "Nový trik", "m-k5", "Večer u mola: Kuba s lucernou, delfín ve vodě a mezi nimi nová láhev se vzkazem.",
     ["Večer připlave delfín k molu, kde stojí Kuba s lucernou.",
      "„Dnes se osvědčilo, jak se ptát na jméno,“ řekne delfín. „Mám to dát do nové láhve?“",
      "„Dej,“ řekne Kuba. Láhev pluje ke druhým a zítra ji delfín najde, i když si nic nepamatuje" + co("nové know-how po Kubově schválení") + ".",
      "Když Kuba něco vytkne poprvé, delfín si na dno položí jen mušličku" + co("signál v kalibraci") + ". Láhev s pravidlem z toho udělá až napodruhé. A láhve, které nikdo dlouho neotevřel, pomalu klesnou hlouběji" + co("životní cyklus pravidel") + "."],
     ("Systém se učí", ["Večerní úloha projde den a nové know-how navrhne Kubovi ke schválení na kartičce.",
                         "Výtka se nejdřív zapíše jen jako signál do <code>memory/kalibrace-signaly.md</code>. Pravidlo vzniká až při druhém výskytu, jednou větou na jednom místě, a starší verzi nahradí. Dvakrát týdně se pravidla posoudí podle toho, co stojí jejich porušení a jak často pomohla; nepoužívaná jdou níž (<code>workflows/zivotni-cyklus-pravidel.md</code>)."])),
]


def build_delfin():
    pages = [dict(id="obalka", nazev="Delfín u ústí řeky", img=D + "m-obalka.jpg", alt="Stará námořní mapa ústí řeky: městečko s majákem, papírové lodičky a delfín ve skoku.",
                  html='<span class="kap">Pohádka 2 ze 3 · 3 min</span><h1 tabindex="-1">Delfín u ústí řeky</h1>'
                       '<p>O potopené knihovně a trikách v lahvích: jak Claude ví, co ví, a jak se učí nové věci.</p>'
                       '<ol class="obsah">' + "".join(f'<li><a href="#{k}" data-skok="{k}"><b>Kapitola {n}</b><span>{t}</span></a></li>' for n, (k, t, *_) in enumerate(DELFIN, 1)) + '</ol>' + NAVOD)]
    for n, (k, t, img, alt, paras, (tt, tp)) in enumerate(DELFIN, 1):
        pages.append(dict(id=k, nazev=f"Kapitola {n} · {t}", img=f"{D}{img}.jpg", alt=alt,
                          html=f'<span class="kap">Kapitola {n}</span><h2 tabindex="-1">{t}</h2>' + "".join(f"<p>{x}</p>" for x in paras),
                          tech=f'<div class="tech"><span class="kap">Doopravdy</span><h2 tabindex="-1">{tt}</h2>' + "".join(f"<p>{x}</p>" for x in tp) + "</div>"))
    pages.append(dict(id="konec", nazev="Na konec", img=D + "m-konec.jpg", alt="Delfín ve skoku nad mělčinou, na ní truhlička, láhev, mapa s křížkem, lodička a lucerna.",
                      html='<span class="kap">Na konec</span><h2 tabindex="-1">Co si odnést</h2>'
                           '<ol class="body5"><li>Claude si nic nepamatuje, pamatují si soubory.</li><li>Know-how je v knihovně s cedulkami, zdrojem a jistotou, rozdělené po oborech.</li>'
                           '<li>Skill je návod na jednu práci a ví, kterou knihu otevřít.</li><li>Co se pokazilo, je na mapě, aby se to nestalo znovu.</li><li>Co se osvědčí, večer navrhne jako nový trik a Kuba ho schválí. Pravidlo vzniká až napodruhé.</li></ol>'
                           '<p class="dalsi"><a href="/novy/skritek/">Dům se skřítky</a><a href="/technicky/">Technický popis</a><a href="/">Úvod</a></p>'))
    book(pages, "delfin", "Delfín u ústí řeky · Skřítek Claude",
         "Krátká pohádka v ilustracích staré námořní mapy o knihovně know-how a skillech osobního systému na Claude Code: potopená knihovna, triky v lahvích a mapa útesů.",
         "t-delfin", "/novy/obrazky/og-delfin.jpg")


# Hub: everything above the links sits on cyanotype blue. Pieces are separate transparent sprites
# (novy/obrazky/kusy/*.webp, cut from zdroj/arch-*.png), so any one can be swapped or regenerated alone.
HUB_CSS = """<style>
.hub{--ink:#111;--ink2:#555;--ink3:#6b6b6b;--line:#e6e6e6;--blue:#173f7d;--pale:#c9d6ec;font-family:Inter,-apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif;color:var(--ink);background:#fff;margin:0}
.hub a{color:var(--ink);text-decoration:none}.hub a:hover{color:var(--ink2)}
.hub :focus-visible{outline:2px solid #f6c431;outline-offset:3px}
.modra{background:var(--blue);color:#fff}
.wrap{max-width:1280px;margin:0 auto;padding-inline:max(4.5vw,18px);box-sizing:border-box}
.hlava{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:24px 56px;align-items:end;padding-top:clamp(28px,5.5vh,56px)}
.hub h1{margin:0;font-size:clamp(34px,min(4.2vw,7vh),56px);line-height:.95;font-weight:700;letter-spacing:-.045em;text-wrap:balance;color:#fff}
.kolo{display:inline-block;width:.34em;height:.34em;margin-left:.16em;vertical-align:.55em;border-radius:50%;background:conic-gradient(#f6c431,#ff8a3d,#e5402f,#ff7eb6,#8b5cf6,#2753d8,#7cc4ff,#1a9a5c,#f6c431)}
.lead{margin:0;font-size:clamp(18px,1.35vw,19px);line-height:1.45;font-weight:500;color:var(--pale);max-width:30em}
.scena{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:0 clamp(16px,3vw,48px);padding:clamp(20px,4vh,44px) 0 clamp(24px,4.5vh,48px)}
.strana{display:grid;gap:clamp(10px,2.4vh,26px)}
.vec{display:flex;align-items:center;gap:16px}
.strana.l .vec{flex-direction:row-reverse;text-align:right}
.vec img{flex:none;width:auto;height:clamp(58px,11vh,104px);max-width:110px;object-fit:contain}
.vec b{display:block;font-size:15px;font-weight:700;letter-spacing:-.01em;color:#fff}
.vec span{display:block;font-size:15px;line-height:1.45;color:var(--pale);margin-top:2px}
.skritek{display:block;height:clamp(200px,42vh,400px);width:auto}
.vic{padding-top:clamp(14px,2.4vh,24px)}
.vic h2{margin:0 0 10px;font-size:13px;font-weight:500;color:var(--ink3);letter-spacing:0}
/* bottom on blue: tale cards with their character standing on top, the other links as one list card */
.modra-dole{padding-bottom:4px}
.vic h2{color:var(--pale)}
.bento{display:grid;grid-template-columns:repeat(3,minmax(0,1fr)) minmax(0,1.3fr);gap:14px;align-items:end;margin-top:clamp(40px,5vh,56px)}
.karta{background:rgba(255,255,255,.08);border-radius:22px;padding:16px 18px;color:#fff;transition:background .2s}
.hub a.karta,.hub a.radek{color:#fff}.hub a.karta:hover,.hub a.radek:hover{background:rgba(255,255,255,.14);color:#fff}
.karta b,.radek b{display:block;font-size:15px;font-weight:600;letter-spacing:-.01em;line-height:1.25}
.karta small,.radek small{display:block;font-size:13px;line-height:1.42;color:var(--pale);margin-top:3px}
.pohadka{position:relative;display:block}
.stage{position:absolute;left:18px;right:18px;bottom:calc(100% - 12px);height:clamp(84px,11vh,120px);display:flex;align-items:flex-end;pointer-events:none}
.figura{display:block;height:100%;width:auto;flex:none}
.f-delfin{height:62%;transform:translateY(-40%)}.f-robot{height:96%;image-rendering:pixelated}
.seznam{padding:6px;display:grid}
.radek{display:flex;align-items:center;gap:12px;padding:7px 10px;border-radius:14px;transition:background .2s}
.ic{width:34px;height:34px;border-radius:10px;display:grid;place-items:center;color:#fff;flex:none}
.ic svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.c6{background:linear-gradient(160deg,#4a4a4f,#1d1d1f)}.c7{background:linear-gradient(160deg,#7cc4ff,#2753d8)}.c9{background:linear-gradient(160deg,#ffd76a,#f6a400)}
.hpata{border-top-color:rgba(255,255,255,.18);color:var(--pale)}.hub .hpata a{color:var(--pale)}
.dolu{display:none}.hub .dolu{color:#fff;font-size:15px;font-weight:600;text-decoration:underline;text-underline-offset:4px;text-decoration-color:rgba(255,255,255,.4)}
.vec span{text-wrap:pretty}.vec>div{max-width:21em}
.hpata{margin-top:clamp(18px,3vh,28px);padding:14px 0 24px;border-top:1px solid rgba(255,255,255,.18);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px 24px;font-size:13px;color:var(--pale)}
@media(min-width:900px) and (max-height:820px){.skritek{height:36vh}.vec img{height:9vh}.scena{padding:14px 0 20px}.hlava{padding-top:24px}.bento{margin-top:36px}}
@media(max-width:1099px){.hlava{grid-template-columns:1fr;gap:14px}.bento{grid-template-columns:repeat(3,minmax(0,1fr));margin-top:clamp(84px,12vh,120px)}.seznam{grid-column:1/-1;grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(min-width:900px) and (max-width:1099px) and (max-height:820px){.skritek{height:29vh}.vec img{height:7.5vh}.hpata{margin-top:14px}}
@media(max-width:899px){.scena{grid-template-columns:1fr 1fr;gap:18px 28px;padding-top:12px}.skritek-box{grid-column:1/-1;grid-row:1;justify-self:center}.skritek{height:clamp(170px,30vh,260px)}
 .strana{gap:18px}.strana.l .vec{flex-direction:row;text-align:left}.vec img{width:72px;height:64px;max-width:none}}
@media(max-width:599px){.hub .dolu{display:inline-block;margin-top:4px}.scena{grid-template-columns:1fr}.strana{gap:14px}.skritek{height:170px}.vec{gap:14px}.vec img{width:58px;height:52px}
 .bento{gap:10px;margin-top:92px}.pohadka{padding:12px}.stage{left:12px;right:12px;height:78px}.seznam{grid-template-columns:1fr}}
</style>"""

HUB_VECI = [  # side, picture, title, line
    ("l", "lednice", "Pamatuje si za mě", "Pravidla, projekty a co se minule pokazilo, zapsané v souborech."),
    ("l", "navody", "Má návody na opakovanou práci", "Značka, texty, nabídky, kontrola smluv. Na každou má svůj skill."),
    ("l", "lupa", "Kontroluje se", "Než mi něco ukáže, projde to čerstvý kritik, který u práce nebyl."),
    ("r", "stolek", "Ven nic bez mého ano", "Maily, klienti a zveřejnění čekají na kartičce ke schválení."),
    ("r", "hodiny", "Pracuje i sám", "Ráno připraví plán dne, večer projde, co se udělalo."),
    ("r", "trezor", "Nic neztratí", "Všechno ukládá do gitu, i s historií."),
]
ICONS = {
    "ai": '<svg viewBox="0 0 24 24"><path d="M4 5h16v11H9l-5 4z"/><path d="M8 10h8M8 13h5"/></svg>',
    "dia": '<svg viewBox="0 0 24 24"><rect x="3" y="4" width="7" height="6" rx="1.5"/><rect x="14" y="4" width="7" height="6" rx="1.5"/><rect x="8.5" y="15" width="7" height="6" rx="1.5"/><path d="M6.5 10v2.5H12V15M17.5 10v2.5H12"/></svg>',
    "gh": '<svg viewBox="0 0 24 24"><path d="M9 19c-4 1.3-4-2-6-2.5M15 21v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12 12 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/></svg>',
}
HUB_DL = [  # href, icon class, icon, title, line
    ("https://git.kubanovak.cz", "c9", "ai", "Nech to prozkoumat svou AI", "Vlož svému Claudovi jeden text. Projde to s tebou a vezme si, co se ti hodí."),
    ("/technicky/", "c7", "dia", "Jak to funguje", "Popis a diagramy, bez pohádky. 6 minut."),
    ("https://github.com/kuba-rndm/kuba-claude_shared", "c6", "gh", "Přímo na GitHubu", "Očištěná kopie repa, obnovuje se každý pátek."),
]
POSTAVY = [  # href, picture (transparent), title, line, css class
    ("/novy/skritek/", "/novy/obrazky/kusy/skritek-lupa.webp", "Skřítek", "Co systém umí. 6 min", "f-skritek"),
    ("/novy/delfin/", "/novy/obrazky/kusy/postava-delfin-cervena.webp", "Delfín", "Knihovna a triky. 3 min", "f-delfin"),
    ("/novy/robot/", "/novy/obrazky/kusy/postava-robot-alfa.png", "Robot", "Vlastní pískoviště. 2 min", "f-robot"),
]


def build_hub():
    def vec(side):
        return "".join(f'<div class="vec"><img src="/novy/obrazky/kusy/{i}.webp" alt="" loading="eager"><div><b>{t}</b><span>{d}</span></div></div>'
                       for sd, i, t, d in HUB_VECI if sd == side)
    pohadky = "".join(f'<a class="karta pohadka" href="{h}"><span class="stage"><img class="figura {c}" src="{i}" alt="" loading="lazy"></span><b>{t}&nbsp;→</b><small>{d}</small></a>'
                      for h, i, t, d, c in POSTAVY)
    seznam = "".join(f'<a class="radek" href="{h}"><span class="ic {c}" aria-hidden="true">{ICONS[ic]}</span><b>{t}&nbsp;→</b></a>' for h, c, ic, t, d in HUB_DL)
    dl = pohadky + f'<div class="karta seznam">{seznam}</div>' 
    body = ('<div class="modra"><div class="wrap"><header class="hlava"><h1>Skřítek, který mi pomáhá s prací.<span class="kolo" aria-hidden="true"></span></h1>'
            '<p class="lead">Je to Claude Code s pamětí v obyčejných složkách. Každé ráno si přečte pravidla a rozdělanou práci a pokračuje, kde jsme skončili.</p><a class="dolu" href="#vic">Pohádky a odkazy ↓</a></header>'
            f'<section class="scena" aria-label="S čím skřítek pomáhá"><div class="strana l">{vec("l")}</div>'
            '<div class="skritek-box"><img class="skritek" src="/novy/obrazky/kusy/skritek-kniha.webp" alt="Papírový skřítek Claude s čepicí přes oči čte knihu."></div>'
            f'<div class="strana r">{vec("r")}</div></section></div></div>'
            f'<div class="modra modra-dole"><div class="wrap"><section class="vic" id="vic"><h2 id="vic-h">Zajímá tě víc?</h2><nav class="bento" aria-labelledby="vic-h">{dl}</nav></section>'
            '<footer class="hpata"><a href="https://kubanovak.cz">kubanovak.cz</a>'
            '<span><a href="https://www.linkedin.com/in/kubanovak">LinkedIn</a> / <a href="https://www.instagram.com/kubanovak">Instagram</a> / <a href="mailto:me@kubanovak.cz">Mail</a></span>'
            '<span>Design makes everything possible and creativity can change the world.</span></footer></div></div>')
    out = page("Skřítek, který mi pomáhá s prací · Claude Code s pamětí v obyčejných složkách",
               "Skřítek Claude: Claude Code, který si každé ráno přečte paměť, návody a pravidla z obyčejných složek. Šest věcí, se kterými pomáhá, a kam dál: pro tvou AI, technický popis, pohádka, GitHub.",
               "hub", body, "/novy/obrazky/kusy/skritek-kniha.webp")
    out = out.replace('<link rel="stylesheet" href="/novy/kniha.css">', '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&display=swap">' + HUB_CSS)
    (NOVY / "a").mkdir(exist_ok=True)  # previous hub (version A) kept for comparison
    (NOVY / "a" / "index.html").write_text(out, encoding="utf-8")


# ---------- hub, type version (Kuba 10. 12.: "varianta 4, věta, typograficky, postavy kolem poletují"; board H5 improved 13. 12.) ----------
# One sentence carries the tales: each character stands on its word, focus and reading time under it.
# The six things the elf helps with stay as a row (H5 dropped their text). Blue by default; ?bila shows the white board-5 look.
TYPO_CSS = """<style>
/* Board "6 copy" of the design file (Kuba 13. 12.): the sentence on blue, a metro loop with stations around the page, the elf running along it,
   the house picture beside the title, and the two bottom blocks side by side ("takhle, ty spodní bloky vedle sebe"). */
.ht{margin:0;background:#173f7d;color:#fff;font-family:Inter,-apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased;overflow-x:clip}
.ht a{color:#fff;text-decoration:none}.ht a:hover{color:#cfe0ff}
.ht :focus-visible{outline:2px solid #f6c431;outline-offset:4px;border-radius:4px}
.ht .scr{position:relative;min-height:max(100svh,640px);display:flex;flex-direction:column;overflow:hidden}
.ht .ringmap{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.ht .route{animation:dash 6s linear infinite}
.ht .st{position:absolute;z-index:1;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;gap:4px;color:#e9eef7;font-size:12px;font-weight:500}
.ht .st img{width:46px;height:46px;object-fit:contain;filter:drop-shadow(0 0 6px #173f7d) drop-shadow(0 0 6px #173f7d);animation:hop 5s ease-in-out infinite}
.ht .st:nth-child(2n) img{animation-delay:-2s}.ht .st:nth-child(3n) img{animation-delay:-3.5s}
.ht .st span{position:absolute;top:100%;margin-top:6px;white-space:nowrap}
.ht .runner{position:absolute;left:0;top:0;z-index:2;width:24px;height:32px;filter:drop-shadow(0 0 5px #173f7d);transition:opacity .4s;will-change:transform}
.ht .runner.pryc{opacity:0}.ht .runner.stoji img{animation:hop .5s ease-in-out infinite}
.ht .runner img{display:block;width:100%;height:100%;object-fit:contain}
.ht .kuba{position:absolute;z-index:3;left:4.17%;top:7.78%;height:clamp(58px,6.6vw,74px);transform:translate(-36%,-74%)}.ht .kuba img{display:block;height:100%;width:auto;filter:drop-shadow(0 0 6px #173f7d) drop-shadow(0 0 10px #173f7d)}.ht .kuba .kafe{display:none;position:relative;height:100%}.ht .scr.pauza .kuba .pc{display:none}.ht .scr.pauza .kuba .kafe{display:block}.ht .scr.pauza .kuba{transform:translate(-30%,-70%)}.ht .kuba .kafe i{position:absolute;left:23%;top:32%;width:3px;height:15px;border-radius:3px;background:rgba(244,247,252,.95);filter:blur(.8px);box-shadow:0 0 4px rgba(244,247,252,.6);opacity:0;animation:para 2.6s ease-out infinite}.ht .kuba .kafe i:nth-of-type(2){left:26%;animation-delay:.9s}.ht .kuba .kafe i:nth-of-type(3){left:21%;animation-delay:1.7s}@keyframes para{0%{opacity:0;transform:translateY(0) scaleY(.6)}25%{opacity:1}100%{opacity:0;transform:translate(4px,-20px) scaleY(1.4)}}.ht .kuba img,.ht .kuba .kafe{transition:opacity .25s}.ht .kuba .pauza{position:absolute;left:50%;top:50%;width:clamp(56px,5.4vw,66px);height:clamp(56px,5.4vw,66px);transform:translate(-50%,-50%) scale(.8);border-radius:50%;border:0;padding:0;background:url(/novy/obrazky/kusy/tlacitko-pauza.webp) center/contain no-repeat;filter:drop-shadow(0 6px 10px rgba(5,18,48,.45));cursor:pointer;opacity:0;transition:opacity .25s,transform .35s cubic-bezier(.16,1,.3,1)}.ht .scr.pauza .kuba .pauza{background-image:url(/novy/obrazky/kusy/tlacitko-play.webp)}.ht .kuba:hover .pauza,.ht .kuba .pauza:focus-visible{opacity:1;transform:translate(-50%,-50%) scale(1)}.ht .kuba .pauza:active{transform:translate(-50%,-50%) scale(.94)}.ht .kuba .pauza:focus-visible{outline:2px solid #e9eef7;outline-offset:3px}.ht .kuba:hover .pc,.ht .kuba:hover .kafe,.ht .kuba:focus-within .pc,.ht .kuba:focus-within .kafe{opacity:.12}
.ht .prompt{position:absolute;z-index:4;left:calc(4.17% + 4px);top:calc(7.78% + 30px);padding:7px 11px;border-radius:8px;background:#0e2550;border:1px solid rgba(233,238,247,.22);box-shadow:0 8px 22px rgba(5,18,48,.45);font:500 13px/1.3 ui-monospace,SFMono-Regular,Menlo,monospace;color:#e9eef7;white-space:nowrap;opacity:0;transform:translateY(-4px);transition:opacity .25s,transform .25s;pointer-events:none}.ht .prompt.on{opacity:1;transform:none}.ht .prompt i{font-style:normal;color:#9be564;margin-right:7px}.ht .prompt b{font-weight:500}.ht .prompt b:after{content:'';display:inline-block;width:7px;height:14px;margin-left:2px;vertical-align:-2px;background:#e9eef7;animation:blik 1s steps(1) infinite}@keyframes blik{50%{opacity:0}}
.ht .in{position:relative;flex:1;width:100%;max-width:1296px;margin:0 auto;padding:clamp(100px,14vh,128px) 88px clamp(100px,14vh,128px);box-sizing:border-box;display:flex;flex-direction:column;justify-content:center;gap:clamp(56px,9vh,96px)}
.ht .hlava{display:flex;flex-wrap:wrap;align-items:center;gap:32px 48px}
.ht .hlava>div{flex:1 1 520px;min-width:0}
.ht .h{display:flex;align-items:flex-start;gap:14px}
.ht h1{margin:0;font-size:clamp(40px,min(4.45vw,8.1vh),64px);line-height:1;font-weight:700;letter-spacing:-.045em;text-wrap:balance}
.ht .kolo{flex:none;width:clamp(16px,1.7vw,24px);aspect-ratio:1;border-radius:50%;margin-top:clamp(6px,.7vw,10px);background:conic-gradient(#f6c431,#ff8a3d,#e5402f,#ff7eb6,#8b5cf6,#2753d8,#7cc4ff,#1a9a5c,#f6c431)}.ht h1 .kolo{display:inline-block;width:.3em;height:.3em;margin:0 0 0 .14em;vertical-align:.62em}
.ht .lead{margin:20px 0 0;font-size:19px;line-height:1.5;font-weight:500;color:#cfd9ec;max-width:34em}
.ht .repo{position:relative;display:inline-flex;align-items:center;margin-top:22px;height:36px;max-width:100%;border-radius:9px;background:rgba(10,30,70,.45);border:1px solid rgba(233,238,247,.2);box-shadow:inset 0 1px 0 rgba(255,255,255,.04)}.ht .repo button,.ht .repo a{font:inherit;color:inherit;background:none;border:0;cursor:pointer;display:flex;align-items:center;height:100%}.ht .repo .url{padding:0 12px;font:500 13.5px/1 ui-monospace,SFMono-Regular,Menlo,monospace;color:#cfd9ec;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}.ht .repo .url:hover{color:#fff}.ht .repo .ico{width:34px;justify-content:center;color:#cfd9ec;border-left:1px solid rgba(233,238,247,.16)}.ht .repo .ico:hover,.ht .repo .ico:focus-visible{color:#fff;background:rgba(255,255,255,.06)}.ht .repo .ico:last-of-type{border-radius:0 8px 8px 0}.ht .repo .ok{position:absolute;left:100%;margin-left:10px;font-size:13px;color:#9be564;white-space:nowrap;opacity:0;transition:opacity .2s}.ht .repo .ok.on{opacity:1}
.ht .dum{flex:none;height:clamp(200px,34vh,300px);width:auto;max-width:100%;display:block;margin-right:clamp(0px,3vw,48px)}
.ht .dole{display:flex;flex-wrap:wrap;align-items:flex-start;justify-content:flex-start;gap:24px clamp(64px,7vw,112px)}
@media(min-width:1181px){.ht .dole{flex-wrap:nowrap}.ht .veta,.ht .dal{white-space:nowrap}}
.ht .veta{margin:0;font-size:clamp(20px,1.6vw,23px);line-height:1.5;font-weight:600;letter-spacing:-.015em}
.ht .dal{margin:0;font-size:clamp(20px,1.6vw,23px);line-height:1.5;font-weight:400;letter-spacing:-.015em;color:#e9eef7}
.ht .veta a,.ht .dal a{border-bottom:2px solid #fff;line-height:1.1}
/* characters stand on their words; the lines below the first leave room for them */
.ht .veta .r{display:block}
/* Kuba 13. 12.: the characters climb out of their word on hover (like kubanovak.cz, but only the figure, no background).
   The figure box ends at the top of the word and clips, so the figure seems to rise out of it. */
.ht .veta .w{position:relative;display:inline-block}
.ht .veta{position:relative;isolation:isolate}.ht .veta .fig{z-index:-1;--full:clamp(84px,12vh,112px);--show:calc(var(--full) * .56);--top:0px;position:absolute;left:50%;bottom:calc(100% - 3px);height:var(--show);transform:translateX(-50%);overflow:hidden;pointer-events:none;padding:0 24px}
.ht .veta .fig img{display:block;width:auto;height:var(--full);transform:translateY(var(--show));transition:transform .5s cubic-bezier(.2,1.35,.4,1)}
.ht .veta .f-delfin{--full:clamp(96px,14vh,128px);--show:calc(var(--full) * .32);--top:calc(var(--full) * .23)}
.ht .veta .f-robot{--full:clamp(76px,11vh,100px);--show:calc(var(--full) * .56)}.ht .veta .f-robot img{image-rendering:pixelated}
.ht .veta .tt{position:absolute;left:50%;top:calc(100% + 10px);z-index:3;transform:translate(-50%,-4px);padding:5px 9px;border-radius:7px;background:#0e2550;border:1px solid rgba(233,238,247,.22);box-shadow:0 8px 22px rgba(5,18,48,.45);font:500 12px/1.3 ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:0;color:#e9eef7;white-space:nowrap;opacity:0;pointer-events:none;transition:opacity .2s,transform .2s}.ht .veta .tt i{font-style:normal;color:#9be564;margin-right:6px}.ht .veta .tt em{font-style:normal;color:rgba(233,238,247,.55);margin-left:10px}.ht .veta .w:hover .tt,.ht .veta .w:focus-visible .tt{opacity:1;transform:translate(-50%,0)}
.ht .veta .w:hover .fig img,.ht .veta .w:focus-visible .fig img{transform:translateY(calc(-1 * var(--top)))}
@media(hover:none){.ht .veta .fig,.ht .veta .tt{display:none}}
@keyframes hop{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}.ht .veta a.d,.ht .dal a.j{border-color:#7cc4ff}.ht .dal a.ai{border-color:#f6a400}
@keyframes dash{to{stroke-dashoffset:-40}}

@media(prefers-reduced-motion:reduce){.ht .route,.ht .runner,.ht .st img,.ht .kuba .kafe i{animation:none}.ht .veta .fig img{transition:none}}
@media(max-width:1180px){.ht .in{padding-inline:96px;padding-top:max(132px,15vh)}.ht .dum{height:clamp(180px,30vh,240px)}.ht .hlava>div{flex-basis:400px}.ht .hlava{flex-wrap:nowrap;gap:32px}}
@media(max-width:860px){.ht .hlava{flex-wrap:wrap}.ht .dum{height:260px;margin:0 auto}}
@media(max-width:860px){.ht .ringmap,.ht .st,.ht .runner,.ht .kuba,.ht .prompt{display:none}.ht .scr{min-height:0}.ht .in{padding:36px 22px 44px;gap:40px}
 .ht h1{font-size:40px}.ht .lead{font-size:18px}.ht .veta .r{display:inline}.ht .dal br{display:none}.ht .repo{display:flex}.ht .repo .ok{left:auto;right:0;top:100%;margin:6px 0 0}.ht .veta{font-size:20px}.ht .dal{font-size:20px}}
</style>"""

SONAR = ('<svg viewBox="0 0 120 120" width="118" height="118" aria-hidden="true">'
         '<g stroke="var(--son)" stroke-width="1" opacity=".4"><line x1="60" y1="6" x2="60" y2="20"/><line x1="60" y1="100" x2="60" y2="114"/>'
         '<line x1="6" y1="60" x2="20" y2="60"/><line x1="100" y1="60" x2="114" y2="60"/></g>'
         '<circle cx="60" cy="60" r="38" fill="none" stroke="var(--son)" stroke-width="1" stroke-dasharray="2 4" opacity=".5"/>'
         + ''.join(f'<circle class="ring" cx="60" cy="60" r="22" fill="none" stroke="var(--son)" stroke-width="1.6" style="animation-delay:{d}s"/>' for d in (0, 1.2, 2.4)) +
         '<circle cx="60" cy="60" r="4.5" fill="var(--son)"/>'
         '<g class="echo"><circle cx="92" cy="34" r="3" fill="var(--acc)"/><circle cx="92" cy="34" r="7" fill="none" stroke="var(--acc)" stroke-width="1"/></g></svg>')


RUNNERS_V = hashlib.sha1((Path(__file__).parent / 'runners.js').read_bytes()).hexdigest()[:8]  # cache-bust the hub script


def build_hub_typo():
    # stations of the metro loop: picture, label, left %, top % (on a 1440 x 900 board the loop runs at y 70, 450 and 830)
    # the cut-out pieces without rounds (Kuba 13. 12.: "použij ty ikony, cos dělal nově")
    stations = [("/novy/obrazky/kusy/lednice.webp", "Paměť", 23, 7.78), ("/novy/obrazky/kusy/navody.webp", "Návody", 50, 7.78),
                ("/novy/obrazky/kusy/skritek.webp", "Práce", 77, 7.78), ("/novy/obrazky/kusy/lupa.webp", "Kontrola", 96, 50),
                ("/novy/obrazky/kusy/stolek.webp", "Schválení", 77, 92.2), ("/novy/obrazky/kusy/hodiny.webp", "Hodiny", 23, 92.2),
                ("/novy/obrazky/kusy/trezor.webp", "Záloha", 4, 50)]
    st = "".join(f'<div class="st" aria-hidden="true" style="left:{l}%;top:{t}%"><img src="{i}" alt=""><span>{n}</span></div>' for i, n, l, t in stations)
    ring = ('<svg class="ringmap" aria-hidden="true" viewBox="0 0 1440 900" preserveAspectRatio="none"><g fill="none" stroke-width="3" stroke-linecap="round" stroke-dasharray="14 10" vector-effect="non-scaling-stroke">'
            '<path class="route" d="M 330 70 H 1110" stroke="#ff7eb6"/><path class="route" d="M 1110 70 H 1330 Q 1380 70 1380 120 V 450" stroke="#7cc4ff"/>'
            '<path class="route" d="M 1380 450 V 780 Q 1380 830 1330 830 H 1110" stroke="#9be564"/><path class="route" d="M 1110 830 H 330" stroke="#ff8a3d"/>'
            '<path class="route" d="M 330 830 H 110 Q 60 830 60 780 V 450" stroke="#f6c431"/><path class="route" d="M 60 450 V 120 Q 60 70 110 70 H 330" stroke="#e9eef7" opacity=".7"/></g></svg>')
    body = (f'<div class="scr">{ring}{st}<div class="kuba"><img class="pc" src="/novy/obrazky/kusy/kuba-pocitac.webp" alt="" aria-hidden="true"><span class="kafe" aria-hidden="true"><img src="/novy/obrazky/kusy/kuba-kafe.webp" alt="" loading="lazy"><i></i><i></i><i></i></span><button class="pauza" type="button" aria-pressed="false" aria-label="Zastavit skřítky"></button></div><div class="prompt" aria-hidden="true"><i>›</i><b></b></div>'
            '<main class="in"><div class="hlava"><div><div class="h"><h1>Skřítek, který mi pomáhá s&nbsp;<span style="white-space:nowrap">prací.<span class="kolo" aria-hidden="true"></span></span></h1></div>'
            '<p class="lead">Claude je chytrý skřítek, který Kubovi pomáhá. Má ale nejhorší paměť na světě. Aby se jim líp pracovalo, píšou spolu knihovnu znalostí, schopností a odvedené práce.</p><div class="repo"><button type="button" class="url" data-copy="https://github.com/kuba-rndm/kuba-claude_shared" title="Zkopírovat odkaz">github.com/kuba-rndm/kuba-claude_shared</button><button type="button" class="ico" data-copy="https://github.com/kuba-rndm/kuba-claude_shared" aria-label="Zkopírovat odkaz na repo"><svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><rect x="5" y="5" width="8.5" height="8.5" rx="1.8" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M10.5 3.2V3a1.5 1.5 0 0 0-1.5-1.5H3.5A1.5 1.5 0 0 0 2 3v5.5A1.5 1.5 0 0 0 3.5 10h.2" fill="none" stroke="currentColor" stroke-width="1.4"/></svg></button><a class="ico" href="https://github.com/kuba-rndm/kuba-claude_shared" target="_blank" rel="noopener" aria-label="Otevřít repo na GitHubu"><svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><path d="M9 2.5h4.5V7M13.3 2.7 7.5 8.5M12 9.5v3a1 1 0 0 1-1 1H3.5a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1h3" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg></a><span class="ok" role="status" aria-live="polite"></span></div></div>'
            '<img class="dum" src="/novy/obrazky/regal-kuba-skritek.webp" alt="Papírový Kuba v bílém tričku s hrnkem, vedle něj skřítek Claude v kabátě z papírků a regál s knihami a krabicemi"></div>'
            '<div class="dole"><p class="veta"><span class="r">Přečti si to jako pohádku o <span style="white-space:nowrap"><a class="w" href="/novy/skritek/"><span class="fig" aria-hidden="true"><img src="/novy/obrazky/kusy/skritek-lupa.webp" alt=""></span><span class="tt" aria-hidden="true"><i>›</i>co umí Kubův git obecně<em>6 min čtení</em></span>skřítkovi</a>,</span></span> '
            '<span class="r"><a class="w d" href="/novy/delfin/"><span class="fig f-delfin" aria-hidden="true"><img src="/novy/obrazky/kusy/postava-delfin-mapa.webp" alt=""></span><span class="tt" aria-hidden="true"><i>›</i>jak probíhá práce a kreativní skilly<em>3 min čtení</em></span>delfínovi</a> nebo <a class="w" href="/novy/robot/"><span class="fig f-robot" aria-hidden="true"><img src="/novy/obrazky/kusy/postava-robot-alfa.png" alt=""></span><span class="tt" aria-hidden="true"><i>›</i>jak s knowledge base pracovat a jak si postavit vlastní<em>2 min čtení</em></span>robotovi</a> na pískovišti.</span></p>'
            '<p class="dal">Nech to prozkoumat <a class="ai" href="https://git.kubanovak.cz">svou AI</a>, přečti si, <a class="j" href="/technicky/">jak to funguje</a>, <br>'
            'nebo jdi rovnou na <a href="https://github.com/kuba-rndm/kuba-claude_shared">GitHub</a>.</p></div></main></div><script>document.querySelectorAll(".repo [data-copy]").forEach(function(b){b.addEventListener("click",function(){var o=b.closest(".repo").querySelector(".ok");(navigator.clipboard?navigator.clipboard.writeText(b.dataset.copy):Promise.reject()).then(function(){o.textContent="Zkopírováno"},function(){o.textContent="Zkopíruj ručně"}).then(function(){o.classList.add("on");setTimeout(function(){o.classList.remove("on")},1600)})})})</script><script src="/novy/runners.js?v=' + RUNNERS_V + '" defer></script>')
    out = page("Skřítek, který mi pomáhá s prací · Claude Code s pamětí v obyčejných složkách",
               "Skřítek Claude: Claude Code, který si každé ráno přečte paměť, návody a pravidla z obyčejných složek. Tři pohádky a kam dál: pro tvou AI, technický popis, GitHub.",
               "ht", body, "/og.jpg")
    out = out.replace('<link rel="stylesheet" href="/novy/kniha.css">', TYPO_CSS).replace('<meta name="robots" content="noindex">\n', "")
    out = out.replace("<head>", '<head><link rel="canonical" href="https://skritek.kubanovak.cz/">', 1)
    (ROOT / "index.html").write_text(out, encoding="utf-8")  # live root (Kuba 13. 12.: "dej to live")
    (NOVY / "index.html").write_text('<!DOCTYPE html><html lang="cs"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=/"><link rel="canonical" href="https://skritek.kubanovak.cz/"><title>Skřítek Claude</title></head><body><a href="/">skritek.kubanovak.cz</a></body></html>\n', encoding="utf-8")

def build_varianty():
    c = chapters[1]
    first = re.findall(r"<p>(.*?)</p>", c["html"], re.S)
    t = techs[c["id"]]
    tech_p = re.findall(r"<p>(.*?)</p>", t["text"], re.S)[0]
    gloss = re.findall(r'<strong>(.*?)</strong><span class="co"> \((.*?)\)</span>', c["html"])
    plain = re.sub(r'<span class="co">.*?</span>', "", first[1])
    body = (BAR + '<main class="roz var"><h1 style="font:600 40px/1.1 var(--serif);margin:10px 0 8px">Technická verze: tři cesty</h1>'
            '<p style="max-width:40em;color:var(--ink2)">Pracovní stránka pro Kubu. Postavená je varianta A, ostatní jsou skici na stejné kapitole (Kapitola 1, Ráno cinkne zvoneček).</p>'
            '<div class="var-g">'
            '<article><h2>A · Otoč stránku: Doopravdy <em>postaveno, můj tip</em></h2>'
            f'<div class="mock"><div class="mk-l"><img src="/obrazky/kyano/p2-rano.jpg" alt=""></div><div class="mk-r"><div class="mk-sw"><span>Pohádka</span><span class="on">Doopravdy</span></div><b>{t["title"]}</b><p>{tech_p[:260]}…</p></div></div>'
            '<p>Přepínač v liště (klávesa T) otočí textovou stránku každé kapitoly na technický popis téže kapitoly; obrázek zůstane. Volba platí pro celé čtení. Proč: technika je u příběhu, který ji vysvětluje, a nikdo nemusí volit předem.</p>'
            '<p><a href="/novy/skritek/?rezim=doopravdy#s2">Vyzkoušet na kapitole →</a></p></article>'
            '<article><h2>B · Čtvrtá dlaždice: Bez pohádky</h2>'
            '<div class="mock mk-tiles"><div><i style="background:#173f7d"></i>Skřítek</div><div><i style="background:#ece5d6"></i>Delfín</div><div><i style="background:#f4efe4;box-shadow:inset 0 -3px 0 #ec1e79"></i>Robot</div><div class="t"><i style="background:#fff;box-shadow:inset 0 0 0 1px #ccc"></i>Bez pohádky<br><small>diagramy, 6 min</small></div></div>'
            '<p>Technický popis jako samostatná cesta vedle tří pohádek (dnešní /technicky/). Proč ne jako hlavní: odděluje čtenáře na dva tábory a technika ztratí obraz, který ji vysvětluje. Na rozcestníku je teď jako řádek pod dlaždicemi.</p></article>'
            '<article><h2>C · Poznámky na okraji</h2>'
            f'<div class="mock mk-okraj"><div class="mk-tx"><p>{plain}</p></div><ol>' + "".join(f"<li><b>{a}</b> {b}</li>" for a, b in gloss[:2]) + '</ol></div>'
            '<p>Text pohádky bez závorek, vysvětlivky jako číslované poznámky na okraji (na telefonu pod odstavcem). Proč ne: na půlce obrazovky vedle obrázku není pro okraj místo a pohádka by se četla jako učebnice.</p></article>'
            '</div><p class="dalsi"><a href="/novy/">← Úvod</a></p></main>'
            '<style>.var-g{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:28px}.var article{background:var(--strana);box-shadow:0 0 0 1px var(--line);border-radius:6px;padding:18px}'
            '.var h2{font:600 19px/1.25 var(--sans);margin:0 0 14px}.var h2 em{display:block;width:fit-content;margin-top:6px;font:500 12px var(--sans);font-style:normal;background:#191917;color:#fff;padding:3px 7px;border-radius:3px}'
            '.var article>p{font:400 15px/1.55 var(--sans);color:var(--ink2)}.mock{border-radius:4px;overflow:hidden;box-shadow:0 0 0 1px var(--line);font:400 11px/1.45 var(--sans);height:220px;margin-bottom:14px;background:#fbfaf6;color:#13213b}'
            '.mock:not(.mk-tiles):not(.mk-okraj){display:grid;grid-template-columns:1fr 1fr}.mk-l{background:#173f7d;display:grid;place-items:center;padding:8px}.mk-r{padding:12px;overflow:hidden}.mk-r b{display:block;font-size:13px;margin:8px 0 6px}.mk-r p{margin:0}'
            '.mk-sw{display:inline-flex;background:#e6e8ee;border-radius:99px;padding:2px}.mk-sw span{padding:3px 8px;border-radius:99px;color:#4a5670}.mk-sw .on{background:#fff;color:#13213b}'
            '.mk-tiles{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:10px}.mk-tiles div{font:500 12px/1.3 var(--sans);display:flex;flex-direction:column;gap:5px}.mk-tiles i{display:block;flex:1;border-radius:3px}.mk-tiles small{color:#666;font-weight:400}'
            '.mk-okraj{display:grid;grid-template-columns:1.6fr 1fr;gap:10px;padding:12px;font-family:Literata,serif;font-size:12px}.mk-okraj ol{margin:0;padding-left:16px;font:400 10.5px/1.4 var(--sans);color:#4a5670;border-left:1px solid #dfe3ea}.mk-okraj b{color:#13213b}'
            '@media(max-width:899px){.var-g{grid-template-columns:1fr}}</style>' + FOOT)
    out = page("Technická verze: tři cesty · pracovní", "Pracovní stránka: tři způsoby, jak zapojit technickou verzi do pohádek.", "t-rozcestnik", body, "/obrazky/kyano/p2-rano.jpg")
    (NOVY / "varianty").mkdir(exist_ok=True)
    (NOVY / "varianty" / "index.html").write_text(out, encoding="utf-8")


def build_typo():
    c = chapters[1]
    txt = c["html"]
    pairs = [
        ("A · Alegreya", "Alegreya", "Alegreya", "Alegreya Sans", "Kaligrafický, ale klidný knižní serif s měkkými tvary. Dobře čte s háčky a čárkami a pohádce dá teplo bez dětské hravosti."),
        ("B · Fraunces + Source Serif 4", "Fraunces", "Source Serif 4", "IBM Plex Sans", "Měkký Fraunces v nadpisu, střízlivý Source Serif v textu. Víc současné, papírové."),
        ("C · Lora + Inter (vybráno, postaveno ve všech třech)", "Lora", "Lora", "Inter", "Lora je kulatá a čitelná na obrazovce, vysvětlivky v Inter navazují na rozcestník. Nejbezpečnější, ale nejméně charakteru."),
    ]
    cols = "".join(f'<article><h2 style="font:600 15px/1.3 Inter,sans-serif;margin:0 0 6px">{t}</h2><p style="font:400 13.5px/1.45 Inter,sans-serif;color:#555;margin:0 0 16px">{d}</p>'
                   f'<div class="ukazka" style="--h:\'{h}\';--b:\'{b}\';--g:\'{g}\'"><span class="kap">{c["kap"]}</span><h3>{c["title"]}</h3>{txt}</div></article>' for t, h, b, g, d in pairs)
    body = ('<main style="max-width:1280px;margin:0 auto;padding:40px max(4vw,18px);font-family:Inter,sans-serif;color:#111">'
            '<h1 style="font:700 40px/1 Inter,sans-serif;letter-spacing:-.04em;margin:0 0 8px">Písmo pohádek: tři dvojice</h1>'
            '<p style="color:#555;margin:0 0 28px">Pracovní stránka. Stejná kapitola ve třech dvojicích písem. Kuba vybral C: Lora v textu všech tří pohádek, vysvětlivky v Inter, robot má nadpisy v IBM Plex Mono.</p>'
            f'<div class="typo-g">{cols}</div><p style="margin-top:28px"><a href="/novy/skritek/">Skřítek</a> · <a href="/novy/delfin/">Delfín</a> · <a href="/novy/robot/">Robot</a></p></main>'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@400;600&family=Fraunces:opsz,wght,SOFT@9..144,400..600,100&family=Source+Serif+4:opsz,wght@8..60,400&family=Lora:wght@400;600&family=Inter:wght@400;500;700&display=swap">'
            '<style>.typo-g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px}.ukazka{background:#fbfaf6;border:1px solid #e6e6e6;border-radius:10px;padding:22px}'
            '.ukazka h3{font:600 30px/1.1 var(--h),serif;margin:4px 0 14px;font-variation-settings:"SOFT" 100}.ukazka p{font:400 18px/1.55 var(--b),serif;margin:0 0 .8em}'
            '.ukazka .co{font:400 .8em/1.4 var(--g),sans-serif;color:#666}.ukazka .kap{font:500 12px Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#777}'
            '@media(max-width:899px){.typo-g{grid-template-columns:1fr}}</style>')
    out = page("Písmo pohádek: tři dvojice · pracovní", "Pracovní stránka: tři dvojice písem na jedné kapitole.", "t-rozcestnik", body, "/obrazky/kyano/p2-rano.jpg")
    (NOVY / "typo").mkdir(exist_ok=True)
    (NOVY / "typo" / "index.html").write_text(out, encoding="utf-8")


build_skritek(); build_robot(); build_delfin(); build_hub_typo()  # old hub A, varianty and typo pages are not published (Kuba 10. 12.)
print("novy/: index, skritek, robot, delfin, varianty")
