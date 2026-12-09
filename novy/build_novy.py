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
         'family=Literata:opsz,wght@7..72,400;7..72,600&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;600'
         '&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,500&display=swap">')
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
         'Přepínač <b>Doopravdy</b> dole (klávesa <kbd>T</kbd>) otočí každou kapitolu na to, jak to funguje ve skutečnosti.</p>')


def build_skritek():
    names, spreads = [], []
    toc = "".join(f'<li><a href="#{c["id"]}" data-skok="{c["id"]}"><b>{c["kap"]}</b><span>{c["title"]}</span></a></li>' for c in chapters)
    names.append("Dům se skřítky")
    spreads.append(spread("obalka", 0, "Dům se skřítky", "/obrazky/kyano/mapa-dum.jpg",
        "Kyanotypie: uprostřed skřítek Claude u police s knihami a krabicemi, od něj vedou nitě k věcem v domě.",
        '<span class="kap">Pohádka 1 ze 3 · 8 min</span><h1 tabindex="-1">Dům se skřítky</h1>'
        '<p>Pohádka o skřítkovi, který každé ráno všechno zapomene, a o domě, který si pamatuje za něj. '
        'Popisuje osobní pracovní systém designéra a stratéga Kuby, postavený na Claude Code. Drobným písmem v závorkách je vždycky, co která věc znamená doopravdy.</p>'
        f'<ol class="obsah">{toc}<li><a href="#konec" data-skok="konec"><b>Na konec</b><span>Co je co</span></a></li></ol>{NAVOD}', " obalka"))
    for i, c in enumerate(chapters, start=1):
        img = PICK.get(c["id"]) or c["imgs"][0][0]
        alt = next((a for f, a in c["imgs"] if f == img), c["imgs"][0][1])
        name = f'{c["kap"]} · {c["title"]}'
        names.append(name)
        inner = (f'<div class="tale"><span class="kap">{c["kap"]}</span><h2 tabindex="-1">{c["title"]}</h2>{c["html"]}</div>'
                 + tech_block(c["id"], f'/technicky/#t{c["id"][1]}'))
        spreads.append(spread(c["id"], i, name, f"/obrazky/{img}", alt, inner, " ma-tech"))
    names.append("Co je co")
    spreads.append(spread("konec", len(chapters) + 1, "Co je co", "/obrazky/kyano/k3-noc.jpg",
        "Dobrou noc: dům spí a drobní skřítci ještě tiše dokončují noční práci.",
        '<span class="kap">Na konec</span><h2 tabindex="-1">Co je co</h2><p>Pět věcí, které si z pohádky odnést:</p>'
        f'<ol class="body5">{five}</ol>'
        '<p>Kopie knihovny a krabice na dům je sdílená ke čtení a každý pátek se obnoví. Jak si ji vzít k sobě, vypráví <a href="/novy/robot/">Robot na pískovišti</a>.</p>'
        '<p><a class="cta" href="https://git.kubanovak.cz">Vyzkoušej to se svým Claudem →</a></p>'
        '<p class="dalsi"><a href="/technicky/">Celá tabulka a diagramy: technický popis</a><a href="/novy/">Úvod</a></p><p class="motto-k"><q>Design makes everything possible and creativity can change the world.</q></p>'))
    body = f'{bar_html(names)}<main class="kniha">{"".join(spreads)}</main><script src="/novy/kniha.js"></script>'
    out = page("Dům se skřítky · Skřítek Claude", "Pohádka v kyanotypii o skřítkovi, který každé ráno všechno zapomene, a o domě, který si pamatuje za něj: osobní pracovní systém designéra na Claude Code. Každou kapitolu jde otočit na to, jak to funguje doopravdy.",
               "t-skritek", body, "/obrazky/kyano/mapa-dum.jpg")
    (NOVY / "skritek").mkdir(exist_ok=True)
    (NOVY / "skritek" / "index.html").write_text(out, encoding="utf-8")


# ---------- robot on the sandbox (draft, Kuba's metaphor 9. 12. 2026) ----------
ROBOT = [
    ("k1", "Kapitola 1", "Kubovo pískoviště", "r1",
     "Kubovo pískoviště: hotový hrad s věžemi, most, tunel a silnička, vedle otevřená bedna s nářadím. Robot Claude poplácává věž lopatkou.",
     ["Kuba má za domem <strong>pískoviště</strong><span class=\"co\"> (repo kuba-claude se systémem)</span>. Prázdné není. Stojí v něm hrad s věžemi, most, tunel a silnička, a vedle otevřená bedna s lopatkami, hráběmi a formičkami.",
      "Staví v něm každý den s <strong>robotem Claudem</strong><span class=\"co\"> (Claude Code)</span>. Robot je rychlý a šikovný, ale sám od sebe neví, kde co je. Pískoviště mu to řekne: kudy vede silnička, která formička je na věže a co se minule sesypalo.",
      "Hrad sám nic neumí. Bedna sama taky ne. Dohromady je to místo, kde se dobře staví: formičky sedí na hrad, silnička vede k mostu a robot ví, kam sáhnout."],
     ("Celé repo, ne jednotlivé kusy",
      ["<code>kuba-claude</code> je jedno repo: pravidla (<code>CLAUDE.md</code>), paměť (<code>memory/</code>), know-how se zdrojem a jistotou (<code>knowledge/</code>), postupy, skilly (<code>.claude/skills/</code>), skripty a hooky.",
       "Síla je ve spojení: skill odkazuje na know-how, pravidla říkají, kdy který skill, hooky hlídají, že Claude čte a zapisuje. Skill se dá vzít i samotný. Nejvíc ale umí spolu s knihovnou a pravidly."])),
    ("k2", "Kapitola 2", "Postav si vlastní", "r2",
     "Dvě zahrady za plotem. Robot nese kbelík přes plot a v prázdném pískovišti souseda se objevuje kopie celého hradu.",
     ["Přes plot se nakloní soused. „To je pěkný hrad. Taky bych chtěl takové pískoviště.“",
      "„Tak si postav vlastní,“ řekne Kuba. „Klidně začni mým. Naklonuj si ho k sobě na zahradu celé, jak zrovna stojí. Nebo začni od písku a půjč si jen lopatky a formičky.“",
      "Soused chce všechno. Robot mu přenese <strong>kopii</strong><span class=\"co\"> (očištěná kopie repa na GitHubu)</span>: hrad, most, silničku i bednu s nářadím. Jen Kubovy soukromé krabice zůstanou doma<span class=\"co\"> (klienti, osobní věci a peníze v kopii nejsou)</span>."],
     ("Očištěná kopie",
      ["Kopie se jmenuje <code>kuba-claude_shared</code>. Staví ji skript z originálu a vynechá soukromé věci, klienty a cokoli citlivého.",
       "Na <a href=\"https://git.kubanovak.cz\">git.kubanovak.cz</a> je text, který vložíš svému Claudovi. Ten si kopii přečte, projde s tebou bezpečnost, ukáže, co se ti hodí, a teprve s tvým ano něco nastaví. Klonovat celé nemusíš."])),
    ("k3", "Kapitola 3", "Přestav si ho", "r3",
     "Robot boří jednu věž hradu lopatkou a vedle roste nová. Kolečko veze nové hračky, stará rozbitá hračka leží v koši.",
     ["Teď je to sousedovo pískoviště. Může si ho <strong>jakkoliv přestavět</strong><span class=\"co\"> (je to tvoje repo)</span>.",
      "Hraje si a boří. Věž, která se nehodí, shodí a postaví jinou. Nosí si svoje hračky a vyhazuje ty staré<span class=\"co\"> (smaž skilly, které nepotřebuješ, přidej vlastní)</span>.",
      "Sousedův robot se zatím učí, jak se staví u souseda. Ne u Kuby<span class=\"co\"> (paměť a pravidla se přepíšou na tebe)</span>."],
     ("Tvoje repo, tvoje pravidla",
      ["Kopie je výchozí bod, ne návod k doslovnému opsání. <code>CLAUDE.md</code> přepiš na sebe, <code>memory/</code> se vyplní o tobě, skilly a postupy si nech jen ty, které děláš.",
       "Claude ti s přestavbou pomůže: zeptá se, co děláš, a navrhne, co nechat, co smazat a co přidat."])),
    ("k4", "Kapitola 4", "Šáhni si pro novinky", "r4",
     "Robot stojí na stoličce, kouká přes plot do Kubova pískoviště a bere si kopii nového jeřábku. Původní jeřábek zůstává na místě.",
     ["Kuba staví dál. Skoro každý týden přibude v jeho pískovišti něco nového: jeřábek, lepší formička, nová cestička.",
      "Soused může <strong>kdykoliv kouknout přes plot</strong><span class=\"co\"> (kopie se obnovuje každý pátek)</span>, jak Kubovo pískoviště zrovna vypadá a co má za nové hračky. Okoukává stavby a půjčuje si lopatky a hračky. Co se mu líbí, si přenese k sobě. Co ne, nechá být.",
      "Kubův jeřábek přitom zůstane u Kuby. Soused si bere kopii a jeho vlastní stavba se nesesype<span class=\"co\"> (novinky se přidají, tvoje změny zůstanou)</span>."],
     ("Novinky bez přepsání",
      ["Sdílená kopie se obnovuje každý pátek, a mimo pátek, když přibude něco, co za to stojí. Co je nového, stojí v jejím přehledu změn.",
       "Stačí svému Claudovi říct, ať se podívá, co je nového v Kubově kopii. Vybere s tebou, co si vzít, a tvoje úpravy nepřepíše."])),
    ("k5", "Kapitola 5", "Mně nic nerozbiješ", "r5",
     "Večer z výšky: ulice s několika pískovišti, v každém jiná stavba, vlevo původní pískoviště s hradem. Všechna spojuje jedna růžová linka.",
     ["„A co když ti něco rozbiju?“ ptá se soused.",
      "„Neboj,“ řekne Kuba. „Mně nic neukradneš, ani nerozbiješ. Bouráš svoje. Moje zůstane, jak je.“",
      "Večer je na ulici pískovišť víc. V jednom přístav, v dalším závodní dráha, ve třetím pyramida. Každé vypadá jinak a každý robot staví po svém.",
      "Některá začala Kubovým hradem. Jiná jen jeho lopatkou."],
     ("Originál zůstává",
      ["Kopie je ke čtení: co změníš, zůstane u tebe. Kubův originál nezměníš, měníš jen svou kopii.",
       "Soukromé věci v kopii nejsou vůbec, takže je ani nejde odnést. Kdo si postaví vlastní, může se kdykoli vrátit pro další novinky."])),
]


def build_robot():
    names, spreads = ["Robot na pískovišti"], []
    toc = "".join(f'<li><a href="#{k}" data-skok="{k}"><b>{kap}</b><span>{t}</span></a></li>' for k, kap, t, *_ in ROBOT)
    spreads.append(spread("obalka", 0, "Robot na pískovišti", "/novy/obrazky/robot/r2-1bit.png",
        "Dvě zahrady za plotem a robot, který přenáší kopii celého pískoviště k sousedovi.",
        '<span class="stitek">Rozpracované: text a ilustrace k debatě</span>'
        '<span class="kap">Pohádka 3 ze 3 · 3 min</span><h1 tabindex="-1">Robot na pískovišti</h1>'
        '<p>Pohádka o sdílené kopii Kubova systému. Postav si vlastní pískoviště: vezmi si Kubovo celé, nebo okoukej jeho stavby a půjč si lopatky a hračky. Přestav si ho po svém a vracej se pro novinky.</p>'
        f'<ol class="obsah">{toc}<li><a href="#konec" data-skok="konec"><b>Na konec</b><span>Vyzkoušej to</span></a></li></ol>{NAVOD}'))
    for i, (k, kap, title, img, alt, paras, (ttitle, tparas)) in enumerate(ROBOT, start=1):
        names.append(f"{kap} · {title}")
        inner = (f'<div class="tale"><span class="kap">{kap}</span><h2 tabindex="-1">{title}</h2>' + "".join(f"<p>{p}</p>" for p in paras) + "</div>"
                 f'<div class="tech"><span class="kap">Doopravdy</span><h2 tabindex="-1">{ttitle}</h2>' + "".join(f"<p>{p}</p>" for p in tparas) + "</div>")
        spreads.append(spread(k, i, f"{kap} · {title}", f"/novy/obrazky/robot/{img}-1bit.png", alt, inner, " ma-tech"))
    names.append("Vyzkoušej to")
    spreads.append(spread("konec", len(ROBOT) + 1, "Vyzkoušej to", "/novy/obrazky/robot/r1-1bit.png",
        "Kubovo pískoviště s hradem a bednou nářadí.",
        '<span class="kap">Na konec</span><h2 tabindex="-1">Tvoje pískoviště</h2>'
        '<p>Na git.kubanovak.cz je text, který vložíš svému Claudovi. Projde s tebou bezpečnost, ukáže, co se ti z Kubova pískoviště hodí, a nastaví jen to, co odsouhlasíš.</p>'
        '<p><a class="cta" href="https://git.kubanovak.cz">git.kubanovak.cz →</a></p>'
        '<p class="dalsi"><a href="/novy/skritek/">Jak to funguje uvnitř: Dům se skřítky</a><a href="/novy/">Úvod</a></p><p class="motto-k"><q>Design makes everything possible and creativity can change the world.</q></p>'))
    body = f'{bar_html(names)}<main class="kniha">{"".join(spreads)}</main><script src="/novy/kniha.js"></script>'
    out = page("Robot na pískovišti · Skřítek Claude", "Pohádka v 1bit pixelu o sdílené kopii osobního systému na Claude Code: postav si vlastní pískoviště, půjč si, co se hodí, a vracej se pro novinky.",
               "t-robot", body, "/novy/obrazky/robot/r2-1bit.png")
    (NOVY / "robot").mkdir(exist_ok=True)
    (NOVY / "robot" / "index.html").write_text(out, encoding="utf-8")


def build_delfin():
    body = (BAR + '<main class="roz"><section class="uvod"><div class="delfin-obr">'
            '<img class="velky" src="/novy/obrazky/delfin/d1.jpg" alt="Gyotaku: otisk delfína tuší, k němu červeně orazítkované ústí řeky, městečko s majákem a papírové lodičky s dopisy, které plují po řece." width="1200" height="800">'
            '<img src="/novy/obrazky/delfin/gyotaku.jpg" alt="Gyotaku: otisk delfína tuší na ručním papíře, kolem červené vlnky, kompas a městečko." width="1200" height="800" loading="lazy">'
            '<img src="/novy/obrazky/delfin/d2.jpg" alt="Gyotaku: delfín ve skoku, pod ním červeně orazítkované věci, které roztřídil: mušle, láhev se vzkazem, bedýnka, lano." width="1200" height="800" loading="lazy">'
            '</div><div><span class="stitek">Připravujeme</span><h1>Delfín u ústí řeky</h1>'
            '<p>Pohádka 2 ze 3. Delfín Claude žije v moři kousek od městečka, tam kde do něj ústí řeka. Řeka mu každý den přinese, co lidé ve městě poslali: dopisy, poznámky, nápady. Delfín to roztřídí, zapamatuje si příliv a odliv a večer všechno uloží.</p>'
            '<p>Bude o tom, jak do systému každý den teče práce a co se s ní stane. Text ještě píšeme.</p>'
            '<p>Ilustrace zkoušíme jako gyotaku: otisk ryby natřené tuší, jak si úlovky zapisovali japonští rybáři, a k tomu červená razítka.</p>'
            '<p class="dalsi"><a href="/novy/">← Úvod</a><a href="/novy/skritek/">Číst Dům se skřítky</a></p></div></section></main>' + FOOT)
    out = page("Delfín u ústí řeky · připravujeme", "Druhá ze tří pohádek o osobním systému na Claude Code: delfín u ústí řeky a práce, která do domu každý den teče. Připravujeme, směr ilustrací gyotaku.",
               "t-delfin", body, "/novy/obrazky/delfin/d1.jpg")
    (NOVY / "delfin").mkdir(exist_ok=True)
    (NOVY / "delfin" / "index.html").write_text(out, encoding="utf-8")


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
    ("/novy/delfin/", "o-delfin", "/novy/obrazky/kusy/postava-delfin.webp", "", "Delfín · brzy"),
    ("/novy/robot/", "o-robot", "/novy/obrazky/kusy/postava-robot.png", "", "Robot · náhled"),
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
    dl = ('<div class="karta pohadka"><a href="/novy/skritek/"><b>Jako pohádka&nbsp;→</b><small>Tři postavy, každá nakreslená jinak. Dům se skřítky na 8 minut, další dvě chystám.</small></a>'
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


build_skritek(); build_robot(); build_delfin(); build_hub(); build_varianty()
print("novy/: index, skritek, robot, delfin, varianty")
