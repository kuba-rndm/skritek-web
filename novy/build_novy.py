#!/usr/bin/env python3
"""Builds the preview of the new skritek.kubanovak.cz in /novy/ (next to the live page, which stays untouched).

  novy/index.html          hub: intro with an illustration and three paragraphs, three story tiles
  novy/skritek/index.html  the elf tale as full-screen chapters; text and "doopravdy" side come from zdroj/dum.html
  novy/robot/index.html    robot on the sandbox: draft text (sharing and the whole), 1-bit + one pink metro line
  novy/delfin/index.html   dolphin: direction preview (gyotaku), story in preparation
  novy/varianty/index.html three ways to bring in the technical version, the built one and two sketches

Run: python3 novy/build_novy.py (from the repo root or anywhere). Pages are noindex until Kuba switches them live."""
import html as H
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOVY = ROOT / "novy"
src = (ROOT / "zdroj" / "dum.html").read_text(encoding="utf-8")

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
<meta property="og:title" content="{H.escape(title)}"><meta property="og:description" content="{H.escape(desc)}"><meta property="og:image" content="https://skritek.kubanovak.cz{thumb}">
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
assert len(chapters) == 7, len(chapters)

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
PICK = {"s7": "kyano/k2-kronikar.jpg"}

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
    side = " vpravo" if i % 2 else ""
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
    """pages: dicts with id, nazev, img, alt, html, tech (optional), cls (optional)."""
    spreads = []
    for i, pg in enumerate(pages):
        inner = f'<div class="tale">{pg["html"]}</div>' + (pg.get("tech") or "")
        spreads.append(spread(pg["id"], i, pg["nazev"], pg["img"], pg["alt"], inner, (" ma-tech" if pg.get("tech") else "") + pg.get("cls", "")))
    body = f'{bar_html([pg["nazev"] for pg in pages])}<main class="kniha">{"".join(spreads)}</main><script src="/novy/kniha.js"></script>'
    out = page(title, desc, theme, body, thumb)
    (NOVY / folder).mkdir(exist_ok=True)
    (NOVY / folder / "index.html").write_text(out, encoding="utf-8")


MOTTO = '<p class="motto-k"><q>Design makes everything possible and creativity can change the world.</q></p>'
K = "/obrazky/kyano/"
KS = "/obrazky/kyano/symboly/"
KN = "/novy/obrazky/kyano/"
# pictures per chapter, used in order for its pages (cyanotype only)
ELF_IMGS = {
    "s1": [(K + "p1-dum.jpg", None), (KN + "kyano-police.jpg", "Police v pracovně: knihy, krabice s cedulkami a krabice s nářadím, kyanotypie."),
           (KN + "kyano-veci.jpg", "Skřítek uprostřed, kolem papírové věci domu spojené nitěmi, kyanotypie."), (KS + "s-lednice.jpg", "Lednice polepená papírky.")],
    "s2": [(K + "p2-rano.jpg", None), (KN + "s-kukacka.jpg", "Hodiny s kukačkou.")],
    "s3": [(K + "k1-dilna.jpg", None), (KS + "s-dilna.jpg", "Skřítek u rozbalené krabice s nářadím a knížkami."), (KN + "kyano-police.jpg", "Police s knihami a krabicemi.")],
    "s4": [(K + "k3-piskoviste.jpg", None), (KS + "s-lupa.jpg", "Skřítka s lupou."), (KN + "kyano-piskoviste-sirka.jpg", "Pískoviště na zahradě, kyanotypie.")],
    "s5": [(K + "k4-prestavbar.jpg", None), (KS + "s-hodiny.jpg", "Přesýpací hodiny.")],
    "s6": [(K + "k3-hodiny.jpg", None), (KS + "s-stolek.jpg", "Stolek s kartičkami a větrníkem."), (KN + "s-schranka.jpg", "Schránka a dopis.")],
    "s7": [(K + "k2-uklizec.jpg", None), (K + "k2-kronikar.jpg", None), (K + "k3-noc.jpg", None)],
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
                 html='<span class="kap">Pohádka 1 ze 3 · 8 min</span><h1 tabindex="-1">Dům se skřítky</h1>'
                      '<p>O skřítkovi, který každé ráno všechno zapomene, a o domě, který si pamatuje za něj. Drobným písmem v závorkách je vždycky, co která věc znamená doopravdy.</p>'
                      f'<ol class="obsah">{"".join(toc)}</ol>{NAVOD}')
    items = re.findall(r"<li>.*?</li>", five, re.S)
    end0 = dict(id="co-je-co", nazev="Co je co", img=K + "k3-noc.jpg", alt="Dobrou noc: dům spí a drobní skřítci ještě tiše dokončují noční práci.",
                html='<span class="kap">Na konec</span><h2 tabindex="-1">Co je co</h2>' f'<ol class="body5">{"".join(items[:3])}</ol>')
    end = dict(id="konec", nazev="Co je co (2)", img=KS + "s-koste.jpg", alt="Skřítek zametá koštětem.",
               html='<span class="kap">Na konec · Co je co</span>'
                    f'<ol class="body5" start="4">{"".join(items[3:])}</ol>'
                    '<p><a class="cta" href="https://git.kubanovak.cz">Vyzkoušej to se svým Claudem →</a></p>'
                    '<p class="dalsi"><a href="/technicky/">Technický popis s diagramy</a><a href="/novy/">Úvod</a></p>')
    book([cover] + pages + [end0, end], "skritek", "Dům se skřítky · Skřítek Claude",
         "Pohádka v kyanotypii o skřítkovi, který každé ráno všechno zapomene, a o domě, který si pamatuje za něj: osobní pracovní systém designéra na Claude Code. Každou kapitolu jde otočit na to, jak to funguje doopravdy.",
         "t-skritek", K + "mapa-dum.jpg")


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
      f"Robot přenese, co si soused vybere. Kubovy soukromé krabice zůstanou doma{co('klienti a osobní věci v kopii nejsou')}."],
     ("Očištěná kopie", ["Kopie <code>kuba-claude_shared</code> je bez soukromých věcí. Na <a href=\"https://git.kubanovak.cz\">git.kubanovak.cz</a> je text pro tvého Clauda: projde ji s tebou a vezme jen to, co odsouhlasíš."])),
    ("k3", "Tvůj hrad", "r3", "Robot boří jednu věž a vedle roste nová. Kolečko veze nové hračky, stará hračka leží v koši.",
     ["Teď je to sousedovo pískoviště. Hraje si a boří. Věž, která se nehodí, shodí a postaví jinou.",
      f"Nosí si svoje hračky a vyhazuje ty staré{co('smaže, co nepotřebuje, přidá vlastní skilly')}.",
      "Za týden už to není Kubův hrad, ale sousedův."],
     ("Tvoje pravidla", ["<code>CLAUDE.md</code> a paměť se přepíšou na tebe. Claude se zeptá, co děláš, a navrhne, co nechat a co přidat."])),
    ("k4", "Okoukej přes plot", "r4", "Robot na stoličce kouká přes plot a bere si kopii nového jeřábku. Původní jeřábek zůstává na místě.",
     [f"Kuba staví dál. Skoro každý týden přibude něco nového{co('kopie se obnovuje každý pátek')}.",
      "Soused může kdykoli kouknout přes plot, okoukat stavby a půjčit si novou hračku. Kubova hračka přitom zůstane u Kuby.",
      "„A když ti něco rozbiju?“ „Neboj,“ řekne Kuba. „Mně nic neukradneš, ani nerozbiješ.“"],
     ("Novinky bez přepsání", ["Řekni svému Claudovi, ať se podívá, co je nového v Kubově kopii. Vybere s tebou, co si vzít, a tvoje úpravy nepřepíše."])),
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
                           '<p class="dalsi"><a href="/novy/skritek/">Dům se skřítky</a><a href="/novy/">Úvod</a></p>'))
    book(pages, "robot", "Robot na pískovišti · Skřítek Claude",
         "Krátká pohádka v 1bit pixelu o sdílené kopii osobního systému na Claude Code: postav si vlastní pískoviště, půjč si, co se hodí, a okoukej novinky.",
         "t-robot", R + "r2-1bit.png")


# ---------- dolphin at the river mouth: the knowledge base and skills ----------
D = "/novy/obrazky/delfin/"
DELFIN = [
    ("k1", "Delfín u ústí", "d1", "Otisk delfína tuší, k němu červeně orazítkované ústí řeky, městečko s majákem a papírové lodičky s dopisy.",
     ["Kousek od městečka, tam kde se řeka vlévá do moře, žije <strong>delfín Claude</strong>" + co("Claude Code") + ".",
      "Řeka mu každý den přinese lodičky s otázkami z města: jak pojmenovat cukrárnu, jak napsat dopis, jak nakreslit ceduli.",
      "Delfín je chytrý, jenže s každým přílivem zapomene, co věděl. Všechno důležité proto leží dole na dně."],
     ("Paměť v souborech", ["Každý rozhovor začíná od nuly. Co má Claude vědět, žije v textových souborech v repu, které si na začátku přečte."])),
    ("k2", "Potopená knihovna", "d3", "Delfín se noří k potopené lodi, v podpalubí truhličky s cedulkami.",
     ["Na dně leží stará loď a v ní přes sto truhliček" + co("knowledge/, poznámky s know-how") + ". Na každé visí cedulka, co v ní je" + co("rozcestník README") + ".",
      "Delfín nikdy neotvírá všechny. Přečte cedulky a vezme jen ty dvě tři, které dnes potřebuje.",
      "Na víčku má každá truhlička mušli: bílá říká „ověřené“, šedá „jen tušíme“" + co("zdroj a jistota u každé poznámky") + "."],
     ("Knihovna know-how", ["Ve složce <code>knowledge/</code> je jedna poznámka na jedno téma, se zdrojem a jistotou (vysoká, střední, nízká). Tvrzení v ní mají štítek důkaz, praxe nebo hypotéza. Každá složka má README, takže Claude čte jen to, co úkol potřebuje."])),
    ("k3", "Triky v lahvích", "d4", "Delfín šťouchá do řady lahví se vzkazy.",
     ["Kolem lodi plavou láhve se vzkazy. V každé je jeden <strong>trik</strong>" + co("skill: návod na jednu práci") + ": jak vymyslet jméno, jak napsat nabídku, jak zkontrolovat smlouvu.",
      "Vzkaz neříká jen co dělat. Říká taky, které truhličky otevřít a jaké nářadí si vzít" + co("skill odkazuje na know-how a nástroje") + ".",
      "Když přijde lodička s cedulí pro cukrárnu, delfín sáhne po láhvi Jména."],
     ("Skilly", ["Skill je složka se souborem <code>SKILL.md</code>, šablonami a skripty. Claude si ho otevře, když na něj úkol sedí, a skill mu řekne, které poznámky z knihovny číst."])),
    ("k4", "Mapa útesů", "d5", "Delfín plave kolem útesů označených červenými křížky, u nich rozbité lodičky.",
     ["U ústí jsou útesy. Kde se kdy nějaká lodička rozbila, je na mapě červený křížek" + co("seznam pastí") + ".",
      "Než delfín vyrazí, podívá se na mapu. Na stejném útesu se nerozbije dvakrát.",
      "A když najde nový, nakreslí křížek hned. Zítra by si nevzpomněl."],
     ("Pasti", ["<code>knowledge/pasti.md</code> je povinné čtení: co se pokazilo a pravidlo, jak tomu příště zabránit. Co se pokazí dvakrát, dostane řádek."])),
    ("k5", "Nový trik", "d6", "Večer: delfín u mola, na molu člověk s lucernou, mezi nimi plave nová láhev.",
     ["Večer připlave delfín k molu, kde stojí Kuba s lucernou.",
      "„Dnes se osvědčilo, jak se ptát na jméno,“ řekne delfín. „Mám to dát do nové láhve?“",
      "„Dej,“ řekne Kuba. Láhev pluje ke druhým a zítra ji delfín najde, i když si nic nepamatuje" + co("nové know-how po Kubově schválení") + "."],
     ("Systém se učí", ["Večerní úloha projde den. Nové know-how navrhne Kubovi ke schválení na kartičce. Když Kuba něco opravil, upraví rovnou návod, aby se to neopakovalo."])),
]


def build_delfin():
    pages = [dict(id="obalka", nazev="Delfín u ústí řeky", img=D + "gyotaku.jpg", alt="Gyotaku: otisk delfína tuší, kolem červené vlnky, kompas a městečko.",
                  html='<span class="kap">Pohádka 2 ze 3 · 3 min</span><h1 tabindex="-1">Delfín u ústí řeky</h1>'
                       '<p>O potopené knihovně a trikách v lahvích: jak Claude ví, co ví, a jak se učí nové věci.</p>'
                       '<ol class="obsah">' + "".join(f'<li><a href="#{k}" data-skok="{k}"><b>Kapitola {n}</b><span>{t}</span></a></li>' for n, (k, t, *_) in enumerate(DELFIN, 1)) + '</ol>' + NAVOD)]
    for n, (k, t, img, alt, paras, (tt, tp)) in enumerate(DELFIN, 1):
        pages.append(dict(id=k, nazev=f"Kapitola {n} · {t}", img=f"{D}{img}.jpg", alt=alt,
                          html=f'<span class="kap">Kapitola {n}</span><h2 tabindex="-1">{t}</h2>' + "".join(f"<p>{x}</p>" for x in paras),
                          tech=f'<div class="tech"><span class="kap">Doopravdy</span><h2 tabindex="-1">{tt}</h2>' + "".join(f"<p>{x}</p>" for x in tp) + "</div>"))
    pages.append(dict(id="konec", nazev="Na konec", img=D + "d2.jpg", alt="Delfín ve skoku, pod ním orazítkované věci, které roztřídil.",
                      html='<span class="kap">Na konec</span><h2 tabindex="-1">Co si odnést</h2>'
                           '<ol class="body5"><li>Claude si nic nepamatuje, pamatují si soubory.</li><li>Know-how je v knihovně s cedulkami, zdrojem a jistotou.</li>'
                           '<li>Skill je návod na jednu práci a ví, kterou knihu otevřít.</li><li>Co se pokazilo, je na mapě, aby se to nestalo znovu.</li><li>Co se osvědčí, večer navrhne jako nový trik a Kuba ho schválí.</li></ol>'
                           '<p class="dalsi"><a href="/novy/skritek/">Dům se skřítky</a><a href="/technicky/">Technický popis</a><a href="/novy/">Úvod</a></p>'))
    book(pages, "delfin", "Delfín u ústí řeky · Skřítek Claude",
         "Krátká pohádka v gyotaku o knihovně know-how a skillech osobního systému na Claude Code: potopená knihovna, triky v lahvích a mapa útesů.",
         "t-delfin", D + "d1.jpg")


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
.lead{margin:0;font-size:clamp(16px,1.35vw,19px);line-height:1.45;font-weight:500;color:var(--pale);max-width:30em}
.scena{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:0 clamp(16px,3vw,48px);padding:clamp(20px,4vh,44px) 0 clamp(24px,4.5vh,48px)}
.strana{display:grid;gap:clamp(10px,2.4vh,26px)}
.vec{display:flex;align-items:center;gap:16px}
.strana.l .vec{flex-direction:row-reverse;text-align:right}
.vec img{flex:none;width:auto;height:clamp(58px,11vh,104px);max-width:110px;object-fit:contain}
.vec b{display:block;font-size:16px;font-weight:700;letter-spacing:-.01em;color:#fff}
.vec span{display:block;font-size:14.5px;line-height:1.45;color:var(--pale);margin-top:2px}
.skritek{display:block;height:clamp(200px,42vh,400px);width:auto}
.vic{padding-top:clamp(14px,2.4vh,24px)}
.vic h2{margin:0 0 10px;font-size:13px;font-weight:500;color:var(--ink3);letter-spacing:0}
/* bento like git.kubanovak.cz: beige cards, 22px radius, gradient icon squares; the tale card shows the three characters, each in its own art direction */
.bento{display:grid;grid-template-columns:minmax(0,2.2fr) repeat(3,minmax(0,1fr));gap:16px;align-items:start}
.karta{background:#f1ece2;border-radius:22px;padding:16px 18px;display:flex;flex-direction:column;gap:10px;color:#1d1d1f;transition:background .2s}
a.karta:hover{background:#ebe4d6}.hub a.karta:hover{color:#1d1d1f}
.karta b{display:block;font-size:16px;font-weight:600;letter-spacing:-.01em;line-height:1.25}
.karta small{display:block;font-size:13.5px;line-height:1.42;color:#6e6e73;margin-top:3px}
.ic{width:34px;height:34px;border-radius:10px;display:grid;place-items:center;color:#fff;flex:none}
.ic svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.c6{background:linear-gradient(160deg,#4a4a4f,#1d1d1f)}.c7{background:linear-gradient(160deg,#7cc4ff,#2753d8)}.c9{background:linear-gradient(160deg,#ffd76a,#f6a400)}
.pohadka{gap:12px}
.pas{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border-radius:14px;overflow:hidden;aspect-ratio:3.4/1}
.pas .okno{border-radius:0;margin:0;aspect-ratio:auto;height:100%}
.jmena{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin-top:6px}
.postava{display:block;text-align:center;font-size:12px;font-weight:500;color:#6e6e73}
.hub a.postava:hover{color:#1d1d1f}
.okno{position:relative;display:block;aspect-ratio:3/2;border-radius:14px;overflow:hidden;margin-bottom:6px}
.okno img{width:100%;height:100%;object-fit:cover;display:block}
.o-skritek{background:#173f7d}
.o-delfin{background:#efe9dc}
.o-robot{background:#f4efe4}.o-robot img{image-rendering:pixelated;object-position:70% 25%}
.o-robot::after{content:"";position:absolute;left:12%;right:12%;bottom:9%;height:2px;background:#ec1e79}
.o-robot::before{content:"";position:absolute;right:calc(12% - 4px);bottom:calc(9% - 4px);width:6px;height:6px;border-radius:50%;background:#fff;box-shadow:0 0 0 2px #ec1e79;z-index:1}
.hpata{margin-top:clamp(18px,3vh,28px);padding:14px 0 24px;border-top:1px solid var(--line);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px 24px;font-size:12.5px;color:var(--ink3)}
.hub .hpata a{color:var(--ink3)}
.vec span{text-wrap:pretty}.vec>div{max-width:21em}
@media(min-width:900px) and (max-height:760px){.skritek{height:36vh}.vec img{height:9vh}.scena{padding:14px 0 20px}.hlava{padding-top:24px}}
@media(max-width:1099px){.hlava{grid-template-columns:1fr;gap:14px}.vec span{font-size:14px}.bento{grid-template-columns:repeat(3,minmax(0,1fr))}.pohadka{grid-column:1/-1;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.7fr);align-items:center;gap:20px}}

@media(max-width:899px){.scena{grid-template-columns:1fr 1fr;gap:18px 28px;padding-top:12px}.skritek-box{grid-column:1/-1;grid-row:1;justify-self:center}.skritek{height:clamp(170px,30vh,260px)}
 .strana{gap:18px}.strana.l .vec{flex-direction:row;text-align:left}.vec img{width:72px;height:64px;max-width:none}}
@media(max-width:599px){.scena{grid-template-columns:1fr}.strana{gap:14px}.skritek{height:170px}.vec{gap:14px}.vec img{width:58px;height:52px}.bento{grid-template-columns:1fr;gap:12px}.karta{flex-direction:row;align-items:flex-start;gap:14px}.pohadka.karta{display:flex;flex-direction:column;gap:12px}}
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
POSTAVY = [  # href, window class, picture, alt, label
    ("/novy/skritek/", "o-skritek", "/obrazky/kyano/symboly/s-zongler.jpg", "", "Skřítek"),
    ("/novy/delfin/", "o-delfin", "/novy/obrazky/kusy/postava-delfin.webp", "", "Delfín"),
    ("/novy/robot/", "o-robot", "/novy/obrazky/kusy/postava-robot.png", "", "Robot"),
]


def build_hub():
    def vec(side):
        return "".join(f'<div class="vec"><img src="/novy/obrazky/kusy/{i}.webp" alt="" loading="eager"><div><b>{t}</b><span>{d}</span></div></div>'
                       for sd, i, t, d in HUB_VECI if sd == side)
    okna = "".join(f'<span class="okno {c}"><img src="{i}" alt="" loading="lazy"></span>' for h, c, i, a, t in POSTAVY)
    jmena = "".join(f'<a class="postava" href="{h}">{t}</a>' for h, c, i, a, t in POSTAVY)
    postavy = (f'<div class="pas" role="img" aria-label="Tři postavy vedle sebe: skřítek v kyanotypii, delfín jako otisk tuší, robot v 1bit pixelu.">{okna}</div>'
               f'<div class="jmena">{jmena}</div>')
    karty = "".join(f'<a class="karta" href="{h}"><span class="ic {c}" aria-hidden="true">{ICONS[ic]}</span><span><b>{t}&nbsp;→</b><small>{d}</small></span></a>' for h, c, ic, t, d in HUB_DL)
    dl = ('<div class="karta pohadka"><a href="/novy/skritek/"><b>Jako pohádka&nbsp;→</b><small>Tři postavy, každá nakreslená jinak. Skřítek je podrobný, delfín a robot krátcí.</small></a>'
          f'<div>{postavy}</div></div>' + karty)
    body = ('<div class="modra"><div class="wrap"><header class="hlava"><h1>Skřítek, který mi pomáhá s prací.<span class="kolo" aria-hidden="true"></span></h1>'
            '<p class="lead">Je to Claude Code s pamětí v obyčejných složkách. Každé ráno si přečte pravidla a rozdělanou práci a pokračuje, kde jsme skončili.</p></header>'
            f'<section class="scena" aria-label="S čím skřítek pomáhá"><div class="strana l">{vec("l")}</div>'
            '<div class="skritek-box"><img class="skritek" src="/novy/obrazky/kusy/skritek-kniha.webp" alt="Papírový skřítek Claude s čepicí přes oči čte knihu."></div>'
            f'<div class="strana r">{vec("r")}</div></section></div></div>'
            f'<div class="wrap"><section class="vic"><h2 id="vic-h">Zajímá tě víc?</h2><nav class="bento" aria-labelledby="vic-h">{dl}</nav></section>'
            '<footer class="hpata"><a href="https://kubanovak.cz">kubanovak.cz</a>'
            '<span><a href="https://www.linkedin.com/in/kubanovak">LinkedIn</a> / <a href="https://www.instagram.com/kubanovak">Instagram</a> / <a href="mailto:me@kubanovak.cz">Mail</a></span>'
            '<span>Design makes everything possible and creativity can change the world.</span></footer></div>')
    out = page("Skřítek, který mi pomáhá s prací · Claude Code s pamětí v obyčejných složkách",
               "Skřítek Claude: Claude Code, který si každé ráno přečte paměť, návody a pravidla z obyčejných složek. Šest věcí, se kterými pomáhá, a kam dál: pro tvou AI, technický popis, pohádka, GitHub.",
               "hub", body, "/novy/obrazky/kusy/skritek-kniha.webp")
    out = out.replace('<link rel="stylesheet" href="/novy/kniha.css">', '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&display=swap">' + HUB_CSS)
    (NOVY / "index.html").write_text(out, encoding="utf-8")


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


build_skritek(); build_robot(); build_delfin(); build_hub(); build_varianty(); build_typo()
print("novy/: index, skritek, robot, delfin, varianty")
