#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Setzt start.html zusammen — die öffentliche Tür.

Mandy am 2.11.: „SCHWERKRAFT ist auf jeden Fall der Name."
Und am 1.11.: „meine Seite ist einfach zu cluddert … am Ende wäre
vielleicht doch eine neue Seite besser."

Das ist Schritt 1 aus ENTWURF-NEUE-SEITE.md: die Seite, die bisher
komplett fehlte, und der Grund, warum man niemandem einen Link
schicken konnte. Alles andere steht schon; es war nur nie jemandem
erklärt, der Mandy nicht kennt.

Die Prüfungen hier sind anders als auf den übrigen Seiten. Woanders
wird geprüft, ob die Rechnung stimmt. Hier wird geprüft, ob der Text
zwei Versprechen hält, die Mandy selbst gesetzt hat:

  1. „keine Dringlichkeitsthemen oder sowas Sales Person mäßiges nee
     nee. Das bin ich als Mensch nicht." (1.11.)
  2. Keine Preise — aber auch keine Nebelformel an ihrer Stelle.
     „Investition auf Anfrage" ist genau das, was dabei herauskommt,
     wenn man eine Zahl weglässt und die Lücke nicht füllt. (2.11.)

Ein Vorsatz, an den sich jemand erinnern muss, ist keine Automatik
(REGELN.md 6c). Deshalb stehen beide hier als Prüfung.
"""
import pathlib, re, sys, subprocess, json

hier = pathlib.Path(__file__).parent
wiki = hier.parent / 'wiki'
rit = hier.parent / 'rituale'


def lies(p):
    return p.read_text(encoding='utf-8')


# Das Werkzeug (Astro-Charlie) ist von Schwerkraft aus vorerst nicht zu
# sehen. Mandy am 4.12.: „für den Anfang rausnehmen sich selbst ein Bild
# von sich zu machen. Da das noch nicht richtig gut ist … erst mal nur als
# Website nutzen für mein Coaching ohne Spielwiese für andere … und zu
# einem späteren Zeitpunkt integrieren." Zum Wiedereinblenden: True.
# Dann kommen der Abschnitt „Ein Anfang, der nichts kostet", der erste
# Knopf im Kopf und die Links in Leiste, Menü und Fuß zurück.
WERKZEUG_SICHTBAR = False


def werkzeug(t):
    """Behält die Blöcke <!--WERKZEUG:an--> oder <!--WERKZEUG:aus-->."""
    weg = 'aus' if WERKZEUG_SICHTBAR else 'an'
    t = re.sub(r'<!--WERKZEUG:%s-->.*?<!--/WERKZEUG-->' % weg, '', t, flags=re.S)
    return re.sub(r'<!--/?WERKZEUG(?::an|:aus)?-->', '', t)


# Seit dem 3.12. ist Schwerkraft fünf Seiten statt einer. Mandy: „bei dem
# Burger Menu dachte ich eher dass man dann auf andere Seiten kommt …
# die Abschnitte sind nicht wirklich klar abgegrenzt und das Auge kommt
# dann nicht mit. Vor allem wenn man mal an neurodivergence denkt."
# Jede Seite hat ein Thema, eine eigene Farbe und einen eigenen Kopf.
SEITEN = [  # Datei, Körper, Name im Menü, Kurzname in der Leiste
    ('start.html', 'start-koerper.html', 'Start', 'Start'),
    ('schwerkraft-angebote.html', 'sk-angebote-koerper.html', 'Angebote', 'Angebote'),
    ('schwerkraft-arbeit.html', 'sk-arbeit-koerper.html', 'So arbeite ich', 'So arbeite ich'),
    ('schwerkraft-bindung.html', 'sk-bindung-koerper.html', 'Nähe und Bindung', 'Bindung'),
    ('schwerkraft-ich.html', 'sk-ich-koerper.html', 'Über mich', 'Über mich'),
    ('schwerkraft-kontakt.html', 'sk-kontakt-koerper.html', 'Kontakt', 'Kontakt'),
]
TITEL = {'start.html': 'Schwerkraft &middot; Coaching mit Mandy Netta',
         'schwerkraft-angebote.html': 'Angebote &middot; Schwerkraft',
         'schwerkraft-arbeit.html': 'So arbeite ich &middot; Schwerkraft',
         'schwerkraft-bindung.html': 'N&auml;he und Bindung &middot; Schwerkraft',
         'schwerkraft-ich.html': '&Uuml;ber mich &middot; Schwerkraft',
         'schwerkraft-kontakt.html': 'Kontakt &middot; Schwerkraft'}
koerper_je = {d: werkzeug(lies(hier / k)) for d, k, _, _ in SEITEN}
koerper = '\n'.join(koerper_je.values())


def ent(t):
    return (t.replace('Ü', '&Uuml;').replace('ü', '&uuml;')
             .replace('ä', '&auml;').replace('ö', '&ouml;'))


def leiste(aktiv):
    """Leiste und Menü, für jede Seite mit ihrem eigenen Punkt markiert.
    Keine Werkzeugleiste (kein ac-nav): die Links führen nur zu den
    Schwerkraft-Seiten."""
    def cur(d):
        return ' aria-current="page"' if d == aktiv else ''
    nav = ''.join(f'\n  <a href="{d}"{cur(d)}>{ent(kurz)}</a>'
                  for d, _, _, kurz in SEITEN[1:])
    men = ''.join(f'\n      <li><a href="{d}"{cur(d)}><span>{i:02d}</span>{ent(n)}</a></li>'
                  for i, (d, _, n, _) in enumerate(SEITEN))
    if WERKZEUG_SICHTBAR:
        knopf = '<a class="st-leiste-w" href="start.html#sttuer">Dein Bild ansehen</a>'
        menue_kn = '<a class="st-menue-kn" href="start.html#sttuer">Dein Bild kostenlos ansehen</a>'
    else:
        knopf = '<a class="st-leiste-w" href="schwerkraft-kontakt.html">Schreib mir</a>'
        menue_kn = '<a class="st-menue-kn" href="schwerkraft-angebote.html">Zu den Angeboten</a>'
    return f'''<a class="sk-sprung" href="#inhalt">Zum Inhalt springen</a>
<div class="ac-leiste st-leiste" id="stleiste"><div class="ac-leiste-inner">
<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true">
<circle cx="12" cy="12" r="10.5" fill="none" stroke="#A3623A" stroke-width="1"/>
<circle cx="12" cy="12" r="4" fill="#24382F" stroke="#24382F" stroke-width="1"/></svg>
<a class="ac-marke" href="start.html">Schwerkraft</a>
<nav class="st-nav" aria-label="Seiten">{nav}
</nav>
{knopf}
<button class="st-burger" id="stburger" type="button" aria-expanded="false" aria-controls="stmenue"><span class="st-burger-l" aria-hidden="true"><i></i><i></i><i></i></span><span class="st-burger-t">Men&uuml;</span></button>
</div></div>
<div class="st-menue" id="stmenue" hidden>
  <div class="st-menue-in">
    <div class="st-menue-k">Schwerkraft &middot; Seiten</div>
    <ol class="st-menue-l">{men}
    </ol>
    {menue_kn}
  </div>
</div>
<div id="inhalt"></div>
'''


def fuss():
    links = ' &middot; '.join(f'<a href="{d}">{ent(n)}</a>' for d, _, n, _ in SEITEN)
    werkzeug_satz = ('  <p class="st-fuss-z">Das Werkzeug auf dieser Seite hei&szlig;t\n'
                     '  <a href="index.html">Astro-Charlie</a> und ist frei benutzbar.</p>'
                     if WERKZEUG_SICHTBAR else '')
    return f'''<footer class="st-fuss"><div class="st-wrap">
  <div class="st-fuss-m" id="stfussmarke"></div>
  <p class="sk-fuss-l">{links}</p>
{werkzeug_satz}
</div></footer>'''

daten = lies(hier / 'start-daten.js')
app = lies(hier / 'start-app.js')

# In start-app.js steht kein Satz, und sie schreibt „dein" nicht
# selbst. Die Regeln stehen in rituale/pruefwerk.py (Aufgabe 43);
# start-app.js war die erste Anzeige, die beide schon erfüllte —
# der Riegel hält sie dabei.
sys.path.insert(0, str(rit))
import pruefwerk
startfehler = (pruefwerk.pruefe_anzeige_satzfrei(
                   app, 'start-app.js', 'start-daten.js')
               + pruefwerk.pruefe_anzeige_ohne_dein(app, 'start-app.js'))

kopf = """<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Schwerkraft &middot; Coaching mit Mandy Netta</title>
<meta name="description" content="Coaching in Berlin, bei dem das Geburtsbild als Landkarte dient und nicht als Befund. Keine Vorhersage, keine Therapie, erstes Gespr&auml;ch kostenlos.">
<link rel="stylesheet" href="schriften/schriften.css">
<style>
"""

# Seit dem 18.11. trägt die Tür denselben Look wie die Praxis: Stein,
# Moos, Kupfer. Schwerkraft ist eine Marke; Astro-Charlie ist das
# Werkzeug, das sie benutzt (Mandy am 17.11.).
stil = (lies(rit / 'basis.css') + "\n" + lies(hier.parent / 'wiki' / 'schwerkraft.css')
        + "\n" + lies(hier / 'start-stil.css'))
app_kopf = (hier.parent / 'app' / 'app-kopf.html').read_text(encoding='utf-8')
html = ''
for d, _, _, _ in SEITEN:
    seite = (kopf.replace('Schwerkraft &middot; Coaching mit Mandy Netta', TITEL[d])
             + stil + '</style>\n</head><body class="sk-' + d.split('.')[0] + '">\n'
             + leiste(d) + koerper_je[d] + '\n' + fuss()
             + "\n<script>\n" + daten + "\n" + app + "\n</script>\n</body></html>\n")
    seite = seite.replace('<head>', '<head>' + app_kopf, 1)
    (wiki / d).write_text(seite, encoding='utf-8')
    if d == 'start.html':
        html = seite
ziel = wiki / 'start.html'

fehler, hinweise = list(startfehler), []

# ── Die IDs, die das Skript füllt, gibt es auch ──────────────
ids = set(re.findall(r'\bid="([A-Za-z0-9_-]+)"', koerper + leiste('start.html') + fuss()))
gesucht = set(re.findall(r"""\b(?:setz|html)\(['"]([A-Za-z0-9_-]+)['"]""", app))
fehlt = gesucht - ids
if not WERKZEUG_SICHTBAR:  # der Abschnitt ist ausgeblendet, das Skript läuft ins Leere
    fehlt -= {'sttuertitel', 'sttuertext', 'stwege'}
if fehlt:
    fehler.append('Skript füllt IDs, die es nicht gibt: ' + ', '.join(sorted(fehlt)))
leer = ids - gesucht - {'stbestellen', 'stfuerwen', 'stmethode', 'stangebot', 'stabmachen', 'sttuer',
                        'stich', 'stnicht', 'stkontakt', 'stehrlich',
                        'stleiste', 'stburger', 'stmenue', 'stwohin', 'inhalt',
                        'skbstile', 'skbtanz', 'skbchart', 'skbschatten', 'skbarbeit', 'skbs',
                        'skberkennen', 'skbsicher', 'skbalarm', 'skblesen'}
if leer:
    hinweise.append('IDs ohne Inhalt: ' + ', '.join(sorted(leer)))

for d, k in koerper_je.items():
    auf, zu = len(re.findall(r'<div\b', k)), len(re.findall(r'</div>', k))
    if auf != zu:
        fehler.append(f'{d}: {auf} <div> gegen {zu} </div>')

# ── Alle Texte aus den Daten, als ein Block zum Prüfen ───────
# Geprüft wird der Text, nicht das Markup — deshalb steht der Inhalt in
# start-daten.js und nicht im Körper (REGELN.md 6e: eine Prüfung prüft
# die Form, die gemeint ist).
texte = re.findall(r"'((?:[^'\\]|\\.)*)'", daten)
# Die Sätze stehen über mehrere Zeichenketten verteilt ('… Deshalb ' +
# 'findest du …'). Beim Verbinden entstehen doppelte Abstände, und ein
# Satz, den man danach sucht, wird nicht gefunden. Also erst normieren,
# dann prüfen — sonst prüft man seinen eigenen Zeilenumbruch.
alles = re.sub(r'\s+', ' ', ' '.join(texte)).strip()
klein = alles.lower()

# ── 1 · Keine Verkäufersprache ───────────────────────────────
# Mandy am 1.11., wörtlich: „keine Dringlichkeitsthemen oder sowas
# Sales Person mäßiges nee nee. Das bin ich als Mensch nicht."
VERBOTEN = [
    'nur noch', 'letzte chance', 'sichere dir', 'sichere dein',
    'verpasse nicht', 'verpass nicht', 'exklusiv', 'limitiert',
    'begrenzte plätze', 'begrenzte plaetze', 'early bird', 'nur heute',
    'nur diese woche', 'jetzt zuschlagen', 'investition', 'auf anfrage',
    'warteliste', 'rabatt', 'einmalige gelegenheit', 'nicht verpassen',
    'schnell sein', 'bevor es zu spät ist', 'letzter aufruf',
    'nur für kurze zeit', 'game changer', 'lebensverändernd',
    'durchbruch', 'transformation deines lebens',
]
# Zwei Stellen sagen diese Wörter absichtlich — weil sie sie verneinen.
# Eine Verneinung ist nicht die Behauptung, und eine Prüfung, die das
# nicht unterscheidet, prüft wieder ein Textstück statt einer Aussage
# (REGELN.md 6e). Beide Sätze müssen da sein; nur dann sind sie vom
# Verbot ausgenommen, und nur sie.
VERNEINT = [
    'es gibt hier nichts, was nur diese woche gilt',
    'deshalb findest du auf dieser seite keinen countdown',
]
rest = klein
for v in VERNEINT:
    if v not in klein:
        fehler.append('der Satz, der die Dringlichkeit ausschließt, fehlt: '
                      + repr(v[:40]))
    rest = rest.replace(v, ' ')

getroffen = [w for w in VERBOTEN if w in rest]
if getroffen:
    fehler.append('Verkäufersprache im Text: ' + ', '.join(repr(w) for w in getroffen))

# ── 2 · Kein Preis, aber auch kein Nebel ─────────────────────
# Die Preise sind ausgeklammert (Mandy am 2.11.). Gefährlich ist nicht
# die fehlende Zahl, sondern was an ihre Stelle rutscht.
# Seit 30.11. gibt es Übersichten zum direkten Bestellen. Wer direkt
# bestellen kann, muss den Preis sehen — also stehen dort Preise, und
# nur dort. Das Coaching bleibt ohne Zahl.
p0 = daten.index('var S_PRODUKTE'); p1 = daten.index('var S_ANGEBOT')
produkte = daten[p0:p1]
ohne_produkte = re.sub(r'\s+', ' ', ' '.join(
    re.findall(r"'((?:[^'\\]|\\.)*)'", daten[:p0] + daten[p1:])))
preise = re.findall(r'\d+\s*(?:€|EUR|Euro)', ohne_produkte)
if preise:
    fehler.append('Preis außerhalb der Bestell-Übersichten: ' + ', '.join(preise))
n_prod = produkte.count("{n:'")
n_preis = len(re.findall(r"preis:'\d+ €'", produkte))
if n_prod < 1 or n_preis != n_prod:
    fehler.append(f'{n_prod} Bestell-Übersichten, aber {n_preis} mit Preis — jede braucht einen')
if 'endpreise' not in klein:
    fehler.append('der Hinweis, dass die Preise Endpreise sind, fehlt')
# Statt der Zahl steht ein Ablauf. Der muss drei Dinge sagen:
if 'kostet nichts' not in klein:
    fehler.append('nirgends steht, dass das erste Gespräch nichts kostet')
if 'bevor irgendetwas anfängt' not in klein:
    fehler.append('nirgends steht, dass der Preis vor dem Anfang genannt wird')
if 'nein ist eine vollständige antwort' not in klein:
    fehler.append('nirgends steht, dass man ohne Begründung nein sagen kann')

# ── 3 · Durchgehend „du" ─────────────────────────────────────
# Beim ersten Entwurf stand in „Wer ich bin" ein „Sie" mitten im
# Du-Text. Das fällt beim Lesen kaum auf und wirkt trotzdem fremd.
sie = re.findall(r'(?<![.!?]\s)(?<!^)\b(?:Sie|Ihnen|Ihre[nmrs]?|Ihr)\b', alles)
if sie:
    fehler.append(f'{len(sie)}× Höflichkeitsform in einem Du-Text: '
                  + ', '.join(sorted(set(sie))[:4]))

# ── 4 · Jedes Angebot sagt, was drin ist und wo es aufhört ───
ang = daten[daten.index('var S_ANGEBOT'):daten.index('var S_ABMACHEN')]
angebote = ang.count("art:'")
if angebote < 2:
    fehler.append(f'{angebote} Angebote — es sollen zwei sein')
if ang.count('dabei:[') != angebote:
    fehler.append('nicht jedes Angebot sagt, was dabei ist')
if ang.count("nicht:'") != angebote:
    fehler.append('nicht jedes Angebot sagt, wo es aufhört')

# ── 5 · Die Grenzen und die Krise stehen drauf ───────────────
# Dieselben Grenzen wie in der Begleitung, nur nach außen gedreht. Eine
# öffentliche Seite ohne sie wäre ein Versprechen ohne Boden.
for pflicht, was in [('keine therapie', 'keine Therapie'),
                     ('keine vorhersage', 'keine Vorhersage'),
                     ('wirksamkeitsnachweis', 'der Hinweis auf den fehlenden Nachweis'),
                     ('dein erleben recht', 'der Satz, dass das Erleben vorgeht')]:
    if pflicht not in klein:
        fehler.append('es fehlt: ' + was)
for nr in ['0800 111 0 111', '116 117', '112']:
    if nr not in alles:
        fehler.append('Krisennummer fehlt: ' + nr)

# ── 6 · Keine Mechanik ohne Erklärung ────────────────────────
# REGELN.md 2a: Ein Name ist keine Fachsprache — aber nur, wenn er auf
# derselben Karte erklärt wird. Diese Seite erklärt nichts, also kommt
# hier auch keine Mechanik vor.
MECHANIK = ['orbis', 'konjunktion', 'quadrat', 'trigon', 'sextil',
            'opposition', 'aszendent', 'rückläufig', 'ekliptik',
            'whole sign', 'transit', 'lunation', 'kazimi', 'dekanat']
mech = [w for w in MECHANIK if w in klein]
if mech:
    fehler.append('Mechanik auf der Tür, die nichts erklärt: ' + ', '.join(mech))

# ── 7 · Die Marke heißt Schwerkraft, und zwar richtig ────────
if 'Schwerkraft' not in koerper:
    fehler.append('die Marke steht nicht in der Leiste')
# Und keine Werkzeugleiste. Die fünf Links sind für Leute gemacht, die
# das Werkzeug schon benutzen; wer auf der Tür landet, kennt keinen
# davon. Nebenbei hielte eine helle, klebende Leiste über den dunklen
# Blöcken, und das sah aus wie ein Fehler.
if 'class="ac-nav"' in koerper:
    fehler.append('die Werkzeugleiste steht wieder auf der Tür — sie gehört '
                  'nicht dorthin (siehe Kommentar in start-koerper.html)')
# Kein Zusatz, der nach Handelsregister oder nach Größe klingt, die es
# nicht gibt (IHK: Geschäftsbezeichnung für Kleingewerbetreibende).
for z in ['GmbH', 'UG (', '& Co', 'Inh.', 'Institut', 'Akademie',
          'Zentrum', 'Gruppe e.V']:
    if z in alles or z in koerper:
        fehler.append('unzulässiger Firmenzusatz für ein Kleingewerbe: ' + z)
# Und der bürgerliche Name steht da, weil die Bezeichnung ihn nicht ersetzt.
if 'Mandy Netta' not in alles:
    fehler.append('der bürgerliche Name fehlt — eine Geschäftsbezeichnung '
                  'ersetzt ihn nicht')

# ── 8 · Nichts Privates ──────────────────────────────────────
# Dieselbe Sperre wie in allen bau-*.py: keine echten Geburtsdaten.
for muster, was in [(r'\b1987\b', 'Geburtsjahr'), (r'\b08:58\b', 'Geburtszeit'),
                    (r'\b2650\b', 'Einkommen'), (r'\b1180\b', 'Miete')]:
    if re.search(muster, daten) or re.search(muster, koerper):
        fehler.append('Privates in der öffentlichen Seite: ' + was)

# ── Die Rauchprobe ───────────────────────────────────────────
probe = r'''
const {chromium}=require('playwright');
(async()=>{
const f=[];
const b=await chromium.launch();
const p=await (await b.newContext({viewport:{width:390,height:844}})).newPage();
p.on('pageerror',e=>f.push('Skriptfehler: '+String(e.message).slice(0,130)));
await p.goto('file://ZIEL'); await p.waitForTimeout(600);

/* Der erste Bildschirm macht eine Aussage (ENTWURF 8.6). */
const kopf=await p.evaluate(()=>{
  const h=document.querySelector('.st-frage');
  const kn=[...document.querySelectorAll('.st-kn')];
  return {frage:h?h.textContent.trim():'',
    hoehe:h?Math.round(h.getBoundingClientRect().bottom):0,
    knoepfe:kn.length,
    knText:kn.map(k=>k.textContent.trim()),
    knOben:kn.length?Math.round(kn[0].getBoundingClientRect().bottom):0,
    wort:((document.querySelector('.st-wort')||{}).textContent||'').trim()};
});
if(!kopf.frage) f.push('der Kopf hat keine Frage');
if(kopf.frage && !kopf.frage.endsWith('?')) f.push('die Kopfzeile ist keine Frage: '+kopf.frage.slice(0,50));
if(kopf.hoehe>700) f.push('die Frage endet erst bei '+kopf.hoehe+'px — nicht auf dem ersten Bildschirm');
if(kopf.knoepfe!==2) f.push(kopf.knoepfe+' statt 2 Knoepfe im Kopf');
/* Ist das Werkzeug ausgeblendet, fuehrt von Schwerkraft kein Link
   mehr hinein (Mandy am 4.12.). */
if(!WSICHT){
  for(const s of SEITENLISTE){
    const q=await (await b.newContext()).newPage(); await q.goto('file://WURZEL/'+s);
    const rein=await q.evaluate(()=>[...document.querySelectorAll('a[href]')]
      .map(a=>a.getAttribute('href').split('#')[0])
      .filter(h=>h && !/^(start|schwerkraft-[a-z]+)\.html$/.test(h) && !/^(mailto:|https?:)/.test(h)));
    if(rein.length) f.push(s+' verlinkt noch ins Werkzeug: '+rein.slice(0,4).join(', '));
    const charlie=await q.evaluate(()=>/Astro-Charlie|Werkzeug/.test(document.body.innerText));
    if(charlie) f.push(s+' nennt noch das Werkzeug');
    await q.close();
  }
}
if(kopf.knOben>844) f.push('der erste Knopf liegt unter dem ersten Bildschirm');
if(!/Schwerkraft/.test(kopf.wort)) f.push('die Marke steht nicht im Kopf');

/* Alle Abschnitte sind gefuellt — kein leeres Geruest. Seit dem
   3.12. verteilen sie sich auf fuenf Seiten; gezaehlt wird jede
   Seite, und jeder Abschnitt muss auf einer davon stehen. */
const SEITEN=SEITENLISTE;
const ab={linsen:0,fuerwen:0,angebote:0,schritte:0,wege:0,grenzen:0,
  krise:0,ich:0,ehrlich:0,kontakt:0,mail:false,luecke:false,listen:[]};
const kopfe=[];
for(const s of SEITEN){
  const q=await (await b.newContext({viewport:{width:390,height:844}})).newPage();
  q.on('pageerror',e=>f.push(s+': Skriptfehler: '+String(e.message).slice(0,130)));
  await q.goto('file://WURZEL/'+s); await q.waitForTimeout(400);
  const x=await q.evaluate(()=>{
    const n=i=>{const e=document.getElementById(i);
      return e?e.textContent.trim().length:0;};
    return {linsen:document.querySelectorAll('.st-li').length,
      fuerwen:document.querySelectorAll('#stfw .st-fw1').length,
      angebote:document.querySelectorAll('.st-a').length,
      schritte:document.querySelectorAll('.st-schritte li').length,
      wege:document.querySelectorAll('.st-w').length,
      grenzen:document.querySelectorAll('.st-n1').length,
      krise:n('stkrise'), ich:n('stichtext'), ehrlich:n('stehr'),
      kontakt:n('stkbox'),
      mail:!!document.querySelector('.st-k-a'),
      luecke:!!document.querySelector('.st-luecke'),
      listen:[...document.querySelectorAll('.st-a-l')].map(u=>u.children.length),
      h1:document.querySelectorAll('h1').length};
  });
  for(const k of ['linsen','fuerwen','angebote','schritte','wege','grenzen','krise','ich','ehrlich','kontakt'])
    ab[k]=Math.max(ab[k],x[k]);
  ab.mail=ab.mail||x.mail; ab.luecke=ab.luecke||x.luecke; ab.listen=ab.listen.concat(x.listen);
  if(x.h1!==1) f.push(s+': '+x.h1+' Hauptueberschriften statt einer');

  /* Auf 390 Pixeln laeuft nichts ueber. */
  const ueber=await q.evaluate(()=>{
    const w=document.documentElement.clientWidth; const r=[];
    document.querySelectorAll('body *').forEach(e=>{
      /* Karten in einer Wischreihe liegen absichtlich daneben —
         die Reihe selbst scrollt und darf nicht überlaufen. */
      if(e.closest('.st-kar') && !e.classList.contains('st-kar')) return;
      if(e.closest('.sk-sprung')) return;
      const b=e.getBoundingClientRect();
      if(b.width>0 && (b.right>w+1.5||b.left<-1.5))
        r.push((e.className||e.tagName)+' '+Math.round(b.right));
    }); return r.slice(0,4);
  });
  if(ueber.length) f.push(s+' laeuft auf 390px ueber: '+ueber.join(' | '));
  if(await q.evaluate(()=>document.documentElement.scrollWidth>
     document.documentElement.clientWidth+1)) f.push(s+': die Seite scrollt waagerecht');

  /* Das Menü: öffnet sich, führt zu allen fünf Seiten, markiert die
     eigene, und ein Tipp auf den Knopf schließt es wieder. */
  const men=await q.evaluate((selbst)=>{
    const m=document.getElementById('stmenue'), k=document.getElementById('stburger');
    if(!m||!k) return {fehlt:true};
    const ziele=[...m.querySelectorAll('a')].map(a=>a.getAttribute('href').split('#')[0]);
    const aktiv=[...m.querySelectorAll('[aria-current="page"]')].map(a=>a.getAttribute('href'));
    const kSicht=k.getBoundingClientRect().width>0;
    k.click(); const auf=!m.hidden && document.body.classList.contains('st-offen');
    k.click(); const zu=m.hidden && !document.body.classList.contains('st-offen');
    return {ziele,aktiv,kSicht,auf,zu};
  }, s);
  if(men.fehlt) f.push(s+': das Menü fehlt');
  else {
    for(const z of SEITEN) if(!men.ziele.includes(z)) f.push(s+': Menü führt nicht zu '+z);
    if(men.aktiv.length!==1||men.aktiv[0]!==s) f.push(s+': Menü markiert die eigene Seite nicht');
    if(!men.kSicht) f.push(s+': der Menüknopf ist auf 390px nicht zu sehen');
    if(!men.auf) f.push(s+': das Menü geht nicht auf');
    if(!men.zu) f.push(s+': das Menü geht nicht wieder zu');
  }
  /* Jeder Abschnitt hat eine sichtbare Überschrift, die sich abhebt:
     mindestens 26px auf dem Telefon (Mandy am 3.12.: „die Überschriften
     wie ‚Der Ablauf‘ sind so unauffällig, das geht unter"). */
  const klein=await q.evaluate(()=>[...document.querySelectorAll('main .st-h2')]
    .filter(h=>h.textContent.trim() && parseFloat(getComputedStyle(h).fontSize)<26)
    .map(h=>h.textContent.trim().slice(0,30)));
  if(klein.length) f.push(s+': Überschriften zu klein: '+klein.join(', '));
  await q.close();
}
if(ab.linsen!==3) f.push(ab.linsen+' statt 3 Linsen');
if(ab.fuerwen!==3) f.push(ab.fuerwen+' statt 3 Karten in Für wen');
if(ab.angebote!==2) f.push(ab.angebote+' statt 2 Angebote');
if(ab.schritte!==4) f.push(ab.schritte+' statt 4 Schritte im Ablauf');
if(ab.wege!==WEGE) f.push(ab.wege+' statt '+WEGE+' Wege hinein');
if(ab.grenzen<4) f.push('nur '+ab.grenzen+' Grenzen — zu wenige');
if(ab.krise<200) f.push('der Krisenabschnitt ist zu kurz');
if(ab.ich<120) f.push('„Wer ich bin" ist zu kurz');
if(ab.ehrlich<200) f.push('der Ehrlichkeitsabschnitt ist zu kurz');
ab.listen.forEach((n,i)=>{ if(n<3) f.push('Angebot '+(i+1)+' nennt nur '+n+' Dinge'); });
if(!ab.mail && !ab.luecke) f.push('der Kontakt ist still leer');
if(ab.kontakt<30) f.push('der Kontaktkasten ist leer');

/* Kein Countdown, kein Zaehler — auch nicht als Deko. */
const zaehler=await p.evaluate(()=>{
  const t=document.body.innerText;
  return /\b(verbleibend|noch \d+ (Tage|Stunden|Plätze)|countdown)\b/i.test(t)
    && !/keinen Countdown/.test(t);
});
if(zaehler) f.push('etwas zaehlt auf der Seite herunter');

/* Nichts verlangt eine Eingabe. Wer hier landet, hat noch nichts. */
const eingaben=await p.evaluate(()=>
  document.querySelectorAll('input,select,textarea').length);
if(eingaben) f.push(eingaben+' Eingabefelder auf der Tuer — hier wird nichts verlangt');

console.log(JSON.stringify({fehler:f, kopf:kopf, ab:ab}));
await b.close();})();
'''

pp = hier / '.probe-start.js'
pp.write_text(probe.replace('ZIEL', str(ziel)).replace('WURZEL', str(wiki.resolve()))
              .replace('WSICHT', 'true' if WERKZEUG_SICHTBAR else 'false').replace('WEGE', '3' if WERKZEUG_SICHTBAR else '0').replace('SEITENLISTE', json.dumps([d for d, _, _, _ in SEITEN])), encoding='utf-8')
try:
    r = subprocess.run(['node', str(pp)], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        fehler.append('Rauchprobe gescheitert: ' + (r.stderr or '')[-300:])
    else:
        pr = json.loads(r.stdout.strip().splitlines()[-1])
        fehler.extend(pr['fehler'])
        if pr['ab']['luecke']:
            hinweise.append('die Mailadresse fehlt noch — die Seite zeigt an '
                            'der Stelle eine Lücke (S_KONTAKT.mail in '
                            'start-daten.js)')
except Exception as e:
    fehler.append('Rauchprobe nicht gelaufen: ' + str(e)[:200])
finally:
    pp.unlink(missing_ok=True)

# ── Der gezeichnete Text hält die Zahlenregel (Aufgabe 100) ─────
#     Die Zahl mit dem Punkt entsteht erst beim Zeichnen — kein Blick
#     in den Quelltext findet sie. Abgelesen wird der sichtbare Text
#     auf jeder Wissensstufe, und zwar an **einer** Stelle für alle
#     Bauten (`pruefwerk.seitentexte`). Die Gegenprobe steht dort mit
#     drin: Ein Riegel, der heute nichts findet, sagt nichts darüber,
#     ob er morgen noch etwas fände (REGELN.md 6e).
fehler += pruefwerk.pruefe_gezeichneten_text(ziel)

for h in hinweise:
    print('      Hinweis: ' + h)
if fehler:
    for f in fehler:
        print('      FEHLER: ' + f)
    sys.exit(1)
print(f'      start.html: {len(html)//1024} KB')
