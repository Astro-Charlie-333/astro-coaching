#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Setzt begleitung.html zusammen — die Arbeitsseite für eine Begleitung.

Mandy am 29.10.: „Ich brauche eine komplette Coaching Seite. Wie ich das
aufziehe als Coachin. … Von Anfang bis Ende der Coaching Zeit."

Was es schon gab, war die Übersicht über einen Menschen (dossier.html).
Was fehlte, war der Verlauf. Diese Seite ist der Verlauf.

Die Prüfungen hier sind strenger als auf den anderen Seiten, und zwar aus
einem Grund: Hier arbeitet jemand mit einem anderen Menschen. Eine Seite,
die Deutungen statt Fragen ausgibt oder die Grenzen vergisst, richtet
Schaden an — nicht an der Seite, an einer Person.
"""
import pathlib, re, sys, subprocess, json

hier = pathlib.Path(__file__).parent
wiki = hier.parent / 'wiki'
rit = hier.parent / 'rituale'
kern = hier.parent / 'kern'


def lies(p):
    return p.read_text(encoding='utf-8')


koerper = lies(hier / 'begleit-koerper.html')
daten = lies(hier / 'begleit-daten.js')
rechner = lies(hier / 'begleit-rechner.js')
app = lies(hier / 'begleit-app.js')
# Aufgabe 94: kern/fuellen.js liegt mit auf der Seite. Die Lücken
# dieser Anzeige füllt AC_FUELL und nichts sonst — ein fehlender
# Wert bricht dort ab statt zu verschwinden.
fuellen = lies(kern / 'fuellen.js')

kopf = """<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Die Begleitung &middot; Praxis</title>
<link rel="stylesheet" href="schriften/schriften.css">
<script src="profil.js"></script>
<style>
"""

html = (kopf + lies(rit / 'basis.css') + "\n" + lies(hier / 'begleit-stil.css')
        + '</style><link rel="stylesheet" href="schwerkraft.css"><script src="niveau.js" defer></script>\n'
          '<script src="wortwahl.js" defer></script>\n</head><body>\n'
        + koerper + "\n<script>\n"
        + lies(rit / 'engine.js') + "\n"
        + lies(rit / 'himmel.js') + "\n"
        + lies(kern / 'bahn-rechner.js') + "\n"
        + fuellen + "\n" + daten + "\n" + rechner + "\n" + app
        + "\n</script>\n</body></html>\n")

ziel = wiki / 'begleitung.html'
html = html.replace('<head>', '<head>' + (hier.parent / 'app' / 'app-kopf.html').read_text(encoding='utf-8'), 1)
ziel.write_text(html, encoding='utf-8')

fehler, hinweise = [], []

# ── Die Anzeige schreibt keinen Satz und kein „dein" ─────────
#     Aufgabe 62, aus 34 und 38. Die Sätze dieser Seite stehen in
#     begleit-daten.js (C_T und die Tafeln daneben), die Anzeige
#     rechnet und setzt mit AC_FUELL ein. Was in begleit-app.js
#     steht, zieht beim Umzug in eine andere Umgebung nicht mit
#     (PRODUKT.md Abschnitt 7) — und genau deshalb ist das hier eine
#     Sperre und kein Vorsatz.
sys.path.insert(0, str(rit))
import pruefwerk

if not re.search(r'\bvar C_T\s*=', daten):
    fehler.append('Tafel C_T fehlt in begleit-daten.js')
fehler += pruefwerk.pruefe_anzeige_satzfrei(app, 'begleit-app.js',
                                            'begleit-daten.js')
fehler += pruefwerk.pruefe_anzeige_ohne_dein(app, 'begleit-app.js')
fehler += pruefwerk.pruefe_fueller(app, 'begleit-app.js')
#     Gefüllt wird auf dieser Seite an zwei Stellen: Die Fragen aus
#     dem Bild setzt begleit-rechner.js ein, alles andere die
#     Anzeige. Die Regel fragt, ob eine Lücke *jemand* füllt — also
#     werden beide gefragt. Nur die Anzeige zu fragen hieße, {feld}
#     für ungefüllt zu halten, obwohl es gefüllt wird.
fehler += pruefwerk.pruefe_vorlagenluecken(daten, app + '\n' + rechner,
                                           'begleit-daten.js')
fehler += pruefwerk.pruefe_fueller(rechner, 'begleit-rechner.js')

#     Und die Gegenprobe gegen die Fehlerklasse, die ein grüner
#     Riegel nicht ausschließt: dass er heute nur nichts zu finden
#     hatte (REGELN.md 6e, Nachsatz). In allen drei Anführungsarten —
#     ein Satz, der in doppelten oder schrägen Anführungszeichen
#     durchgeht, wäre das Loch, über das die Sätze einzeln
#     zurückkommen.
for _art, _an in (('einfache', "'"), ('doppelte', '"'), ('schräge', '`')):
    _mit = app + '\nvar _gegenprobe=' + _an + 'Fragen aus seinem Bild' + _an + ';\n'
    if not pruefwerk.pruefe_anzeige_satzfrei(_mit, 'begleit-app.js',
                                             'begleit-daten.js'):
        fehler.append(f'der Riegel sieht einen Satz in {_art} Anführung nicht — '
                      'dann hält er nur, was heute zufällig nicht dasteht')
    _mit = app + '\nvar _gegenprobe=' + _an + 'deine Notizen' + _an + ';\n'
    if not pruefwerk.pruefe_anzeige_ohne_dein(_mit, 'begleit-app.js'):
        fehler.append(f'der Riegel sieht ein „dein" in {_art} Anführung nicht — '
                      'dann kommt die ungebeugte Form einzeln zurück')

#     Wer AC_FUELL aufruft, bringt es auch mit.
if pruefwerk.ruft_ohne_stelle(lies(ziel)):
    fehler.append('die Seite füllt Lücken, aber kern/fuellen.js liegt nicht mit darauf')

# ── Keine Zahl wird außerhalb der einen Stelle zu Text ───────
#     Der Fehler, der beim Umzug am 2026-11-24 aufgefallen ist. An
#     vier Stellen ging eine Gradzahl ohne Umweg in den Text:
#
#         x.ab.toFixed(1) + '°'          → „4.2°"
#         ', ' + x.ab.toFixed(2) + '°'   → „, 4.21°"
#
#     Deutsche Zahlen tragen ein Komma (REGELN.md Abschnitt 4). Die
#     Seite hatte `kommaZahl` seit dem ersten Tag und benutzte es nur
#     in der Mechanik der Stellungen; daneben stand der Punkt. Das
#     ist dieselbe Klasse wie REGELN.md 6f: Die Sperre muss an dem
#     Schlüssel sitzen, der im Text landet — und das ist jedes
#     `toFixed`, dessen Ergebnis in eine Zeichenkette wandert, nicht
#     nur das, an das jemand gedacht hat.
#
#     Geprüft wird die Form, die gemeint ist (REGELN.md 6e): ein
#     `toFixed`, das weder in `kommaZahl` steht noch dessen Ergebnis
#     durch `kommaZahl` geht. Die festen Beispiele stehen darunter.
_ROHE_ZAHL = re.compile(r'(?<!kommaZahl\()[A-Za-z_$][\w.$\[\]]*\.toFixed\(')


def rohe_zahlen(quell):
    """Zeilen, in denen eine Zahl ohne Komma zu Text wird."""
    rein = pruefwerk.nur_code(quell)
    raus = []
    for m in _ROHE_ZAHL.finditer(rein):
        zeile = rein.count('\n', 0, m.start()) + 1
        # Die eine Stelle selbst darf `toFixed` benutzen; sie setzt
        # das Komma danach.
        if "replace('.', ',')" in rein.split('\n')[zeile - 1]:
            continue
        raus.append(zeile)
    return raus


assert rohe_zahlen("h += x.ab.toFixed(1) + '°';") == [1]
assert rohe_zahlen("h += ', ' + s.gv.toFixed(2);") == [1]
assert rohe_zahlen("h += esc(kommaZahl(x.ab, 1));") == []
assert rohe_zahlen("h += esc(grad(x.ab, 1));") == []
assert rohe_zahlen("return String(Number(n).toFixed(s)).replace('.', ',');") == []
assert rohe_zahlen("/* nicht: x.ab.toFixed(1) + '°' */\nvar a = 1;") == []

for _z in rohe_zahlen(app):
    fehler.append(f'Zahl ohne Komma in begleit-app.js (Zeile {_z}) — eine '
                  'Gradzahl wird über kommaZahl zu Text, sonst steht '
                  '„4.2°" auf der Seite (REGELN.md Abschnitt 4)')


# ── Die IDs, die das Skript sucht, gibt es auch ──────────────
ids = set(re.findall(r'\bid="([A-Za-z0-9_-]+)"', koerper))
gesucht = set(re.findall(r"""\bel\(['"]([A-Za-z0-9_-]+)['"]\)""", app))
# Was das Skript selbst in die Sitzung schreibt, steht nicht im Körper.
erzeugt = set(re.findall(r'id="(bg[a-z]+)"', app))
fehlt = gesucht - ids - erzeugt
if fehlt:
    fehler.append('Skript sucht IDs, die es nicht gibt: ' + ', '.join(sorted(fehlt)))

auf, zu = len(re.findall(r'<div\b', koerper)), len(re.findall(r'</div>', koerper))
if auf != zu:
    fehler.append(f'{auf} <div> gegen {zu} </div>')

# ── Der Bogen ist vollständig ────────────────────────────────
# Eine Sitzung ohne Ziel, ohne Ablauf oder ohne Fragen ist keine
# Sitzung, sondern eine Überschrift.
m = re.search(r'var C_SITZUNGEN = \[(.*?)\}\];', daten, re.S)
if not m:
    fehler.append('C_SITZUNGEN fehlt — dann hat die Begleitung keinen Verlauf')
else:
    block = m.group(1)
    nummern = [int(x) for x in re.findall(r'\{n:(\d+),', block)]
    if nummern != list(range(1, len(nummern) + 1)):
        fehler.append(f'die Sitzungen sind nicht durchnummeriert: {nummern}')
    if len(nummern) < 4:
        fehler.append(f'nur {len(nummern)} Sitzungen — ein Bogen braucht mehr')
    for feld in ('ziel', 'oeffnung', 'aufgabe', 'notiz', 'chartSatz'):
        n = len(re.findall(r'\b' + feld + r':', block))
        if n != len(nummern):
            fehler.append(f'„{feld}" steht {n}× bei {len(nummern)} Sitzungen')
    for feld in ('ablauf', 'kern', 'haken'):
        n = len(re.findall(r'\b' + feld + r':\[', block))
        if n != len(nummern):
            fehler.append(f'„{feld}" steht {n}× bei {len(nummern)} Sitzungen')
    # Die erste Sitzung ohne Chart. Das ist der Grundsatz der Seite:
    # Wer mit einer Deutung anfängt, bekommt danach nur noch Bestätigung.
    erste = block.split('{n:2,')[0]
    if 'chartZu:true' not in erste:
        fehler.append('die erste Sitzung öffnet das Chart — dann hört niemand mehr zu, '
                      'was der Mensch selbst sagt')

# ── Das Chart liefert Fragen, keine Aussagen ─────────────────
# Die teuerste Fehlerklasse dieser Seite. Eine Zeile, die behauptet
# statt zu fragen, wird im Gespräch als Befund vorgelesen.
mf = re.search(r'var C_FRAGE = \{(.*?)\}\};', daten, re.S)
if not mf:
    fehler.append('C_FRAGE fehlt — dann hat die Seite keine Fragen aus dem Chart')
else:
    fragen = re.findall(r"'([^']{20,})'", mf.group(1))
    ohne = [f for f in fragen if '?' not in f and '{feld}' in f]
    if ohne:
        fehler.append('Chart-Zeilen ohne Fragezeichen (das sind Aussagen über einen '
                      'Menschen): ' + '; '.join(x[:50] for x in ohne[:3]))
    ohne_feld = [f for f in fragen if '?' in f and '{feld}' not in f]
    if ohne_feld:
        fehler.append('Chart-Frage ohne Lebensfeld — dann gilt sie für jeden gleich: '
                      + ohne_feld[0][:60])
    # Kein Fachwort in den Fragen: Sie werden einem Menschen vorgelesen,
    # der von Astrologie nichts weiß und auch nichts wissen muss.
    # Die Wortliste dazu stand hier von Hand und führte 13 Wörter
    # (Aufgabe 101). Sie kommt jetzt aus `rituale/pruefwerk.py` und
    # führt 73 — gefehlt haben hier unter anderem „Sonne", „Mond",
    # „Venus", „Mars", „Lilith", alle zwölf Tierkreiszeichen und die
    # Knoten. Dazu war `\b` die falsche Grenze: Sie sieht „äöü" nicht
    # als Buchstaben, weshalb „Hausaufgabe" zwar durchging, „Häuser"
    # aber auch (REGELN.md 6e, Punkt 1).
    for f in fragen:
        _tr = pruefwerk.fachwoerter_auf_stufe0(f)
        if _tr:
            fehler.append('Fachwort „%s" in einer Frage, die vorgelesen wird: %s'
                          % (', '.join(_tr), f[:60]))
    # Gegenprobe (REGELN.md 6e): Ein grüner Riegel kann auch heißen,
    # dass heute keine Frage ein Fachwort trug.
    if not pruefwerk.pruefe_stufe0('Wo steht dein Aszendent?'):
        fehler.append('die Stufe-0-Regel schlägt auf einer Frage mit Fachwort '
                       'nicht mehr an')

    # Jede Anlage braucht beide Fassungen: „thema" ist Mandys
    # Überschrift in dritter Person, „du" wird vorgelesen. Am 29.10.
    # stand in einer Du-Frage „womit er anfängt" — die falsche
    # Person, direkt ins Gesicht eines Menschen.
    for k in ('Sonne', 'Mond', 'Merkur', 'Venus', 'Mars', 'Jupiter', 'Saturn',
              'Uranus', 'Neptun', 'Pluto', 'Chiron', 'Lilith'):
        mk = re.search(re.escape(k) + r":\s*\{(.*?)\n [A-ZL]", mf.group(1) + '\n Z', re.S)
        blk = mk.group(1) if mk else ''
        if "du:'" not in blk:
            fehler.append(f'C_FRAGE.{k} hat keine Du-Fassung — dann steht in einer '
                          'vorgelesenen Frage die dritte Person')

mfeld = re.search(r'var C_FELD = \[(.*?)\];', daten, re.S)
if not mfeld:
    fehler.append('C_FELD fehlt')
else:
    felder = re.findall(r"'([^']+)'", mfeld.group(1))
    if len(felder) != 12:
        fehler.append(f'{len(felder)} Lebensfelder statt zwölf')
    if len(set(felder)) != len(felder):
        fehler.append('zwei Häuser haben dasselbe Lebensfeld')
    # Ein Relativsatz als Einsetzstück zerbricht jeden Satz, in den
    # er kommt: „in dem, wie du auf andere wirkst regelmäßig".
    for f_ in felder:
        if ',' in f_ or f_.startswith('dem ') or f_.startswith('dem,'):
            fehler.append(f'Lebensfeld ist ein Nebensatz und zerbricht den Satz: „{f_}"')
        if len(f_) > 36:
            fehler.append(f'Lebensfeld zu lang für die Einsetzung: „{f_}"')

# ── Die Methode nennt ihre Herkunft ──────────────────────────
# Eine Linse, die aus einer psychologischen Schule stammt, und eine,
# die aus einer Überlieferung ohne Wirksamkeitsnachweis kommt, dürfen
# nicht gleich aussehen. Steht die Herkunft nicht da, wird aus einem
# Blickwinkel ein Verfahren — und das ist der Punkt, an dem Coaching
# anfängt, Behandlung zu spielen.
if 'C_METHODE' not in daten:
    fehler.append('C_METHODE fehlt — dann hat die Begleitung keine Methode')
else:
    for pflicht, was in (
            ('Adler', 'die mittlere Linse nennt ihre Herkunft nicht'),
            ('keine Therapie', 'die Methode grenzt sich nicht gegen Therapie ab'),
            ('ohne Wirksamkeitsnachweis', 'die Methode sagt nicht, was daran nicht belegt ist')):
        if pflicht not in daten:
            fehler.append(was)
    for feld in ('frage:', 'wo:', 'falle:'):
        n = len(re.findall(r'\b' + re.escape(feld), daten))
        if n < 3:
            fehler.append(f'„{feld}" steht nur {n}× bei drei Linsen')

# ── Jedes Werkzeug sagt, wann es NICHT passt ─────────────────
# Das Nützlichste an einem Werkzeugkasten, und das, was in fast
# allen fehlt. Ohne diese Zeile wird jeder Handgriff überall
# angewandt, auch da, wo er schadet.
mw = re.search(r'var C_WERKZEUG = \[(.*?)\}\];', daten, re.S)
if not mw:
    fehler.append('C_WERKZEUG fehlt')
else:
    blk = mw.group(1)
    anzahl = len(re.findall(r"\{n:'", blk))
    if anzahl < 4:
        fehler.append(f'nur {anzahl} Werkzeuge')
    for feld in ('wann:', 'satz:', 'wozu:', 'nicht:', 'her:'):
        n = len(re.findall(r'\b' + re.escape(feld), blk))
        if n != anzahl:
            fehler.append(f'„{feld}" steht {n}× bei {anzahl} Werkzeugen — '
                          'jedes braucht alle fünf Angaben')

# ── Die Grenzen ──────────────────────────────────────────────
# Ohne sie ist die Seite nicht professionell, sondern gefährlich.
for stueck, warum in (
        ('C_GRENZEN', 'ohne Grenzen ist das keine professionelle Seite'),
        ('krise:', 'ohne den Krisenfall fehlt der wichtigste Teil'),
        ('Telefonseelsorge', 'der Krisenfall nennt keine Anlaufstelle')):
    if stueck not in daten:
        fehler.append(f'{stueck} fehlt — {warum}')

for pflicht, was in (
        ('Keine Diagnose', 'die Grenze gegen das Diagnostizieren'),
        ('Keine Vorhersage', 'die Grenze gegen Vorhersagen'),
        ('Kein Ersatz für Behandlung', 'die Grenze gegen den Behandlungsersatz')):
    if pflicht not in daten:
        fehler.append(f'{was} fehlt in den harten Grenzen')

# Die Nummern müssen stimmen — eine falsche Nummer im Krisenfall ist
# schlimmer als keine.
for nummer in ('0800 111 0 111', '116 117', '112'):
    if nummer not in daten:
        fehler.append(f'die Nummer {nummer} fehlt im Krisenfall')

# ── Nichts, was wie eine Vorhersage klingt ───────────────────
for satz in ('wird passieren', 'du wirst bekommen', 'es wird gut gehen',
             'sagt voraus', 'prophezeit'):
    if satz in daten.lower():
        fehler.append(f'Vorhersagesprache in den Texten: „{satz}"')

# ── Die Notizen bleiben lokal, und das steht auch da ─────────
if 'localStorage' not in app:
    fehler.append('die Notizen werden nicht gespeichert')
if 'Browser' not in daten:
    fehler.append('nirgends steht, dass die Notizen im Browser bleiben')
for verraeter in ('fetch(', 'XMLHttpRequest', 'navigator.sendBeacon'):
    if verraeter in app:
        fehler.append(f'die Seite schickt etwas nach außen: {verraeter}')

# ── Keine echten Geburtsdaten im Quelltext ───────────────────
for quelle, name in ((daten, 'begleit-daten.js'), (rechner, 'begleit-rechner.js'),
                     (app, 'begleit-app.js'), (koerper, 'begleit-koerper.html')):
    if re.search(r'\b1987\b', quelle) or '08:58' in quelle:
        fehler.append(f'echte Geburtsdaten in {name}')

# ── Die Reihenfolge der Anlagen kommt aus dem Bild ───────────
# Aufgabe 19. Bis zum 2.11. sortierte stellungen() allein nach
# BG_GEWICHT — einer festen Zahl je Planet. Zwei Folgen: Bei jedem
# Menschen stand dasselbe oben, egal was in seinem Bild steht; und wo
# zwei Zahlen gleich sind (Sonne und Mond je 1,00, Venus und Mars je
# 0,85, Uranus und Neptun je 0,55), entschied die Reihenfolge der
# Liste BG_ANLAGEN. Die Coachin hält die oberste Anlage für die
# wichtigste dieses Menschen — dann darf dort nicht die Tabelle
# stehen.
#
# Dieselbe Fehlerklasse wie bei den Facetten (Aufgabe 8), und
# geprüft wird sie genauso: nicht an einem Fall, sondern an der
# Eigenschaft, über 1.200 erfundene Geburtsbilder.
#
#   1) Jede Stellung trägt alle drei Gewichte.
#   2) Kein Paar liegt auf allen drei gleich, solange die beiden
#      natal nicht auf derselben Länge stehen. Stehen sie das, ist
#      im Bild wirklich kein Unterschied — alles andere wäre eine
#      Sortierung aus der Liste.
#   3) Die Reihenfolge bewegt sich zwischen den Bildern. Eine
#      Gewichtung, die bei allen dasselbe ergibt, ist Zierde.
#   4) Sie weicht oft genug von der reinen BG_GEWICHT-Folge ab,
#      sonst rechnet sie und entscheidet doch nichts.
#
# Mit Absicht dabei: Bilder, in denen mehrere Anlagen auf demselben
# Grad verschiedener Zeichen stehen. Dort ist gs gleich, und die
# Prüfung sieht, ob die Verknüpfung dann noch trägt. Eine Probe, die
# diese Fälle nie zu sehen bekommt, prüft die Klasse nicht
# (REGELN.md 6e).
sprobe = hier / '_probe-stellungen.js'
sprobe.write_text(r"""
/* Probedaten sind erfunden — nie echte Geburtsdaten hier hinein. */
const fs=require('fs'), path=require('path');
const wurzel=path.join(__dirname,'..');
/* kern/fuellen.js liegt mit dabei: der Rechner setzt das Lebensfeld
   mit AC_FUELL ein (Aufgabe 94). Ohne diese Zeile bricht die Probe
   mit „AC_FUELL is not defined" ab — und zwar zu Recht. */
const code=['rituale/engine.js','kern/fuellen.js',
            'begleitung/begleit-daten.js',
            'begleitung/begleit-rechner.js']
  .map(f=>fs.readFileSync(path.join(wurzel,f),'utf8')).join('\n;\n');
const w={}; new Function('window','console','document',code)(w,console,undefined);
const AC=w.AC_BEGLEIT;
const GEW={Sonne:1.00,Mond:1.00,Merkur:0.80,Venus:0.85,Mars:0.85,
           Jupiter:0.60,Saturn:0.90,Uranus:0.55,Neptun:0.55,Pluto:0.60,
           Chiron:0.70,Lilith:0.50};
const raus={gleichstand:[], ohneGewichte:[], folgen:{}, gleichgrad:0,
            andersAlsTabelle:0, bilder:0, kurz:0, fehler:''};
function bild(s){
  const asc=(s*7.37)%360, C={ASC:asc, MC:(asc+270)%360};
  AC.ANLAGEN.forEach((p,i)=>C[p]=(s*13.73+i*41.31+s*s*0.0131)%360);
  /* Jedes zwölfte Bild mit absichtlichem Gleichstand auf gs: drei
     Anlagen auf denselben Grad verschiedener Zeichen gesetzt. Damit
     ist gs für die drei gleich, und die Probe sieht, ob die
     Verknüpfung im übrigen Bild die Reihenfolge noch trägt.
     Nicht alle zwölf: Zwölf Anlagen im Abstand von genau 30° auf
     demselben Grad wäre ein rundum symmetrisches Bild — dort sind
     die Lagen tatsächlich nicht zu unterscheiden, und so ein Bild
     gibt es am Himmel auch nicht. Drei genügen und lassen den Rest
     des Bildes unsymmetrisch. */
  if(s%12===0){
    const grad=(s*0.37)%30, drei=[s%12, (s+4)%12, (s+8)%12];
    drei.forEach((n,i)=>{ C[AC.ANLAGEN[n]]=(((n*2+i*3)%12)*30)+grad; });
    raus.gleichgrad++;
  }
  return C;
}
try{
  for(let s=1;s<=1200;s++){
    const C=bild(s), st=AC.stellungen(C);
    raus.bilder++;
    if(st.length<AC.ANLAGEN.length){ raus.kurz++; continue; }
    st.forEach(e=>{ if(typeof e.g!=='number'||typeof e.gv!=='number'
                      ||typeof e.gs!=='number')
      raus.ohneGewichte.push(e.anlage); });
    /* Kein Paar auf allen drei Gewichten gleich — es sei denn, die
       beiden stehen natal auf derselben Länge. */
    for(let i=0;i<st.length;i++) for(let j=i+1;j<st.length;j++){
      const a=st[i], b=st[j];
      if(a.g===b.g && a.gv===b.gv && a.gs===b.gs
         && Math.abs(a.lon-b.lon)>1e-9 && raus.gleichstand.length<5)
        raus.gleichstand.push('Bild '+s+': '+a.anlage+' und '+b.anlage
          +' liegen beide bei '+a.g+'|'+a.gv+'|'+a.gs);
    }
    const folge=st.map(e=>e.anlage).join(',');
    raus.folgen[folge]=(raus.folgen[folge]||0)+1;
    /* Und: weicht sie von der reinen Tabellenfolge ab? */
    const tabelle=AC.ANLAGEN.slice().sort((x,y)=>(GEW[y]||0.5)-(GEW[x]||0.5)).join(',');
    if(folge!==tabelle) raus.andersAlsTabelle++;
  }
}catch(e){ raus.fehler=String(e && e.message || e); }
raus.verschiedene=Object.keys(raus.folgen).length;
delete raus.folgen;
console.log(JSON.stringify(raus));
""", encoding='utf-8')
sp = subprocess.run(['node', str(sprobe)], capture_output=True, text=True,
                    cwd=str(hier.parent))
try:
    sprobe.unlink()
except OSError:
    pass
if sp.returncode != 0:
    fehler.append('die Stellungsprobe läuft nicht:\n' + (sp.stdout + sp.stderr)[-900:])
else:
    try:
        sn = json.loads(sp.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        sn = None
        fehler.append('die Stellungsprobe gibt keinen lesbaren Bericht:\n'
                      + (sp.stdout + sp.stderr)[-600:])
    if sn:
        if sn['fehler']:
            fehler.append('die Stellungsprobe bricht ab: ' + sn['fehler'])
        if sn['ohneGewichte']:
            fehler.append('eine Stellung kommt ohne alle drei Gewichte (g, gv, gs): '
                          + ', '.join(sorted(set(sn['ohneGewichte']))[:4]))
        if sn['gleichstand']:
            fehler.append('zwei Anlagen liegen auf allen Gewichten gleich, obwohl sie '
                          'natal verschieden stehen — dann sortiert die Liste '
                          'BG_ANLAGEN, nicht das Geburtsbild: '
                          + ' | '.join(sn['gleichstand'][:3]))
        if sn['kurz']:
            fehler.append(f"in {sn['kurz']} von {sn['bilder']} Bildern fehlen "
                          'Stellungen — dann prüft die Probe nicht alle Anlagen')
        # Die Probe muss die Gleichstandsfälle überhaupt zu sehen bekommen.
        if sn['gleichgrad'] < 50:
            fehler.append(f"die Stellungsprobe baute nur {sn['gleichgrad']} Bilder mit "
                          'gleichem Grad — zu wenige, um den Gleichstand zu prüfen')
        if sn['verschiedene'] < 100:
            fehler.append(f"über {sn['bilder']} Geburtsbilder kommen nur "
                          f"{sn['verschiedene']} verschiedene Reihenfolgen heraus — "
                          'die Reihenfolge hängt kaum am Bild')
        if sn['andersAlsTabelle'] * 2 < sn['bilder']:
            fehler.append(f"nur {sn['andersAlsTabelle']} von {sn['bilder']} Bildern "
                          'sortieren anders als die reine Gewichtstabelle — dann '
                          'entscheidet weiter der Planetenname')
        if not fehler:
            print(f"  Stellungen: {sn['bilder']} Geburtsbilder, "
                  f"{sn['verschiedene']} verschiedene Reihenfolgen, "
                  f"{sn['andersAlsTabelle']} anders als die Tabelle, "
                  f"{sn['gleichgrad']} mit gleichem Grad, kein Gleichstand")

# ── Rauchprobe ───────────────────────────────────────────────
pr = None
probe = hier / '_probe-begleitung.js'
_probe_js = ("""
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const f=[];
/*STUFE0*/
const ctx=await b.newContext({viewport:{width:390,height:900}});
const p=await ctx.newPage();
p.on('pageerror',e=>f.push(String(e.message).slice(0,140)));
await p.addInitScript(()=>localStorage.setItem('ac_profile_v1',JSON.stringify(
 {v:1,eigen:'p1',aktiv:'p1',zeigeNamen:true,liste:[
  {id:'p1',name:'Probe Eigen',alias:'Ich',y:1980,mo:7,d:15,h:14,mi:20,tz:1,
   lat:52.52,lon:13.405,ort:'Berlin',wlat:52.52,wlon:13.405,wort:'Berlin',
   eigen:true,readings:[]},
  {id:'p2',name:'Probe Klient',alias:'K.',y:1991,mo:11,d:3,h:6,mi:45,tz:1,
   lat:53.55,lon:9.99,ort:'Hamburg',wlat:53.55,wlon:9.99,wort:'Hamburg',
   eigen:false,readings:[]}]})));
await p.goto('file://ZIEL'); await p.waitForTimeout(1100);
/* ── Eine Sitzung oeffnen, bis sie wirklich offen ist ───────
   Die Leiste wird nach dem Laden mehr als einmal gebaut. Ein
   einzelner Klick kann in das Fenster dazwischen fallen: Der
   Knopf ist da, gleich danach ersetzt ihn ein Neuaufbau, und die
   Seite steht wieder auf Sitzung 1. Genau daran flatterte die
   Notizpruefung — etwa jeder vierte Lauf auf main war rot, ohne
   dass sich ein Commit geaendert hatte. Also wird geklickt, bis
   der Zustand steht, und nicht einmal und dann gehofft. */
async function sitzung(n){
  for(let v=0; v<25; v++){
    await p.evaluate(n=>{ const b=document.querySelector('#bgleiste .sz[data-n="'+n+'"]');
      if(b) b.click(); }, n);
    await p.waitForTimeout(160);
    const ist=await p.evaluate(n=>{ const b=document.querySelector('#bgleiste .sz[data-n="'+n+'"]');
      return !!b && /(^| )sz-ist( |$)/.test(b.className); }, n);
    if(ist) return true;
  }
  f.push('Sitzung '+n+' liess sich nicht oeffnen');
  return false;
}
const v=await p.evaluate(()=>({
  profile:document.querySelectorAll('#bgwahl .bw').length,
  rahmen:document.querySelectorAll('#bgrahmen .rh').length,
  sitzungen:document.querySelectorAll('#bgleiste .sz').length,
  sitzungTitel:(document.querySelector('.sz-h')||{}).textContent||'',
  chartZu:!!document.querySelector('.sz-chartlage.sz-zu'),
  kern:document.querySelectorAll('.sz-kern li').length,
  haken:document.querySelectorAll('.hk').length,
  notizfeld:!!document.getElementById('bgnotiz'),
  krise:!!document.querySelector('.kr-l li'),
  nummern:[...document.querySelectorAll('.kr-l span')].map(x=>x.textContent),
  grenzen:document.querySelectorAll('.bg-hart .gr').length,
  wenn:document.querySelectorAll('.we2').length,
  vorrat:document.querySelectorAll('.vf').length,
  breit:document.body.scrollWidth,
  schlecht:/undefined|NaN|\\[object|Invalid|\\{feld\\}/.test(document.body.innerText)}));
/* Das eigene Profil ist gewaehlt: Die Seite muss darauf hinweisen. */
const eigenHinweis=await p.evaluate(()=>!document.getElementById('bgeigen').hidden);
/* Auf das zweite Profil umschalten: Die Fragen muessen sich aendern. */
const vorher=await p.evaluate(()=>[...document.querySelectorAll('.cf li')].map(x=>x.textContent).join('|'));
await p.evaluate(()=>{ const b=[...document.querySelectorAll('#bgwahl .bw')];
  (b[1]||b[0]).click(); });
await p.waitForTimeout(500);
/* Sitzung 2 oeffnen: dort kommen die Chart-Fragen. */
await sitzung(2);
await p.waitForTimeout(250);
const s2=await p.evaluate(()=>({
  titel:(document.querySelector('.sz-h')||{}).textContent||'',
  chartZu:!!document.querySelector('.sz-chartlage.sz-zu'),
  fragen:[...document.querySelectorAll('.cf li')].map(x=>x.textContent.trim()),
  eigenHinweis:!document.getElementById('bgeigen').hidden}));
/* ── Die Notiz liegt im Speicher und wird von dort gelesen ──
   Hier stand bis zum 2.11. ein Neuladen mit festen Wartezeiten, und
   die Pruefung flatterte: etwa jeder vierte Lauf auf main war rot,
   ohne dass sich ein Commit geaendert hatte. Der Grund lag nicht an
   der Seite. Chromium wirft bei file:// den localStorage beim
   Neuladen manchmal weg; danach war nicht nur die Notiz fort,
   sondern auch das gewaehlte Profil, und gelesen wurde das leere
   Feld eines anderen Menschen.

   Gemeint war nie „der Browser nimmt den Speicher mit ueber eine
   Navigation" — das entscheidet der Browser. Gemeint war zweierlei,
   und beides haengt wirklich an der Seite:

     1) Die Notiz landet im Speicher, unter einem Schluessel, der
        Mensch und Sitzung auseinanderhaelt.
     2) Beim Aufbau holt die Seite sie von dort und nicht aus dem
        Feld, in dem sie noch steht.

   Das wird jetzt geprueft, und es ist jedes Mal dasselbe Ergebnis
   (REGELN.md 6e: geprueft wird die Form, die gemeint ist). */
await p.evaluate(()=>{ const t=document.getElementById('bgnotiz');
  t.value='Probenotiz'; t.dispatchEvent(new Event('input')); });
/* 1) Im Speicher, und zwar je Mensch und Sitzung getrennt. */
const notizSchluessel=await p.waitForFunction(()=>{
  for(const k of Object.keys(localStorage)){
    const v=String(localStorage.getItem(k)||'');
    if(v.indexOf('Probenotiz')<0) continue;
    /* Der Wert haelt den Menschen und die Sitzung auseinander. */
    try{
      const o=JSON.parse(v), wer=Object.keys(o)[0];
      if(wer && o[wer] && Object.keys(o[wer]).some(f=>/notiz-\d+/.test(f)))
        return k+' → '+wer+'/'+Object.keys(o[wer]).filter(f=>/notiz-\d+/.test(f))[0];
    }catch(e){}
    return k+' → ohne Mensch und Sitzung';
  }
  return false;
}, null, {timeout:6000}).then(h=>h.jsonValue());
/* 2) Das Feld leeren, ohne zu speichern, und neu aufbauen lassen.
      Steht die Notiz danach wieder da, kommt sie aus dem Speicher. */
await p.evaluate(()=>{ document.getElementById('bgnotiz').value=''; });
await sitzung(1);
await sitzung(2);
const nachher=await p.evaluate(()=>(document.getElementById('bgnotiz')||{}).value||'');
/* Auf Stufe 0 darf in den Fragen kein Fachwort stehen. */
await p.evaluate(()=>{ if(window.AC_NIV) AC_NIV.setzen(0); }); await p.waitForTimeout(350);
const jtext=await p.evaluate(()=>[...document.querySelectorAll('.cf li, .vf li, .jz-q')]
  .map(x=>x.textContent).join(' '));
const j0=AC_STUFE0(jtext);
/* Von welcher Stufe der Fragetext kommt und wie viel davon — Python
   entscheidet (REGELN.md 6e). Ohne diese Angabe könnte der Riegel auf
   Text von Stufe 2 laufen und wäre dort richtigerweise still. */
const jstufe=await p.evaluate(()=>window.AC_NIV?AC_NIV.stufe():null);
const jlaenge=jtext.length;
/* Der Spickzettel: eine Bildschirmhoehe, sonst taugt er nichts. */
await p.evaluate(()=>{ const b=document.getElementById('bgspickan'); if(b) b.click(); });
await p.waitForTimeout(400);
const spick=await p.evaluate(()=>{
  const z=document.getElementById('bgspick');
  if(!z||z.hidden) return null;
  return {hoehe:Math.round(z.getBoundingClientRect().height),
    fragen:z.querySelectorAll('.sp-fragen li').length,
    minuten:z.querySelectorAll('.sp-min span').length,
    raus:!!z.querySelector('.sp-raus')};
});
/* Sitzung 1 haelt das Chart zu — der Spickzettel auch.
   Dafuer erst zurueck auf Sitzung 1: Die Probe steht oben noch
   auf Sitzung 2. */
await sitzung(1);
await p.waitForTimeout(200);
await p.evaluate(()=>{ const b=document.getElementById('bgspickan'); if(b) b.click(); });
await p.waitForTimeout(350);
const spick1=await p.evaluate(()=>{
  const z=document.getElementById('bgspick');
  return z&&!z.hidden ? [...z.querySelectorAll('.sp-fragen li')].map(x=>x.textContent) : [];
});
const linsen=await p.evaluate(()=>({
  anzahl:document.querySelectorAll('.ln').length,
  werkzeuge:document.querySelectorAll('.wz').length,
  nichtZeilen:document.querySelectorAll('.wz-nicht').length,
  herkunft:document.querySelectorAll('.wz-her').length,
  abgrenzung:((document.getElementById('bgabgrenzung')||{}).textContent||'').length}));
/* ── Die Breite auf allen Telefonbreiten ───────────────────
   Ein Etikett, das gerechneten Text aufnimmt, kann bei 390px noch
   passen und bei 320px die Seite aufschieben. Bis zum 2.11. wurde
   nur bei 390px gemessen — und genau diese Klasse hat am 2.11.
   zugeschlagen, als die Mechanik im Fragenvorrat laenger wurde und
   auf white-space:nowrap stand. Gemessen wird auf der hoechsten
   Wissensstufe: dort steht alle Mechanik offen, das ist der
   breiteste Fall. */
await p.evaluate(()=>{ const b=document.getElementById('bgspickzu'); if(b) b.click(); });
await p.evaluate(()=>{ if(window.AC_NIV) AC_NIV.setzen(4); });
await p.waitForTimeout(400);
const eng=[];
for(const w of [320,360,390,768]){
  await p.setViewportSize({width:w,height:900});
  await p.waitForTimeout(300);
  const bw=await p.evaluate(()=>document.body.scrollWidth);
  if(bw>w+1) eng.push(w+'px wird zu '+bw+'px');
}
console.log(JSON.stringify({v,eigenHinweis,vorher,s2,nachher,notizSchluessel,j0,jstufe,jlaenge,spick,spick1,linsen,eng,fehler:[...new Set(f)]}));
await b.close();})();
""")
# Dieselbe Wortliste wie oben, als JavaScript — aus derselben Stelle
# und nicht von Hand (Aufgabe 101). Von Hand führte die Rauchprobe
# sieben Wörter, also eine **zweite**, noch kürzere Fassung derselben
# Regel. Die Gegenprobe reist mit `stufe0_js` mit und bricht die Probe
# ab, bevor die erste Seite geladen ist (REGELN.md 6e).
_probe_js = _probe_js.replace('/*STUFE0*/', pruefwerk.stufe0_js())
if 'AC_STUFE0' not in _probe_js or 'Aszendenten' not in _probe_js:
    raise SystemExit('die Stufe-0-Liste ist nicht in die Rauchprobe gekommen')
probe.write_text(_probe_js.replace('ZIEL', str(ziel)), encoding='utf-8')
try:
    r = subprocess.run(['node', str(probe)], capture_output=True, text=True, timeout=180)
    pr = json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else None
    if pr is None:
        fehler.append('Rauchprobe fehlgeschlagen: ' + (r.stderr or '')[-300:])
except Exception as e:
    fehler.append(f'Rauchprobe nicht gelaufen: {e}')
finally:
    probe.unlink(missing_ok=True)

if pr:
    v = pr['v']
    for f_ in pr['fehler']:
        fehler.append('JS-Fehler: ' + f_)
    if v['profile'] < 2:
        fehler.append('die Profilauswahl zeigt nicht alle Profile')
    if v['rahmen'] < 5:
        fehler.append(f"nur {v['rahmen']} Punkte im Rahmen")
    if v['sitzungen'] < 4:
        fehler.append(f"nur {v['sitzungen']} Sitzungen in der Leiste")
    if not v['chartZu']:
        fehler.append('die erste Sitzung zeigt nicht, dass das Chart zubleibt')
    if v['kern'] < 4:
        fehler.append(f"nur {v['kern']} Kernfragen in Sitzung 1")
    if v['haken'] < 2:
        fehler.append('Sitzung 1 sagt nicht, was zu tun ist, wenn es hakt')
    if not v['notizfeld']:
        fehler.append('es gibt kein Notizfeld')
    if not v['krise']:
        fehler.append('der Krisenfall nennt keine Anlaufstelle')
    if not any('0800 111 0 111' in x for x in v['nummern']):
        fehler.append('die Nummer der Telefonseelsorge steht nicht auf der Seite')
    if v['grenzen'] < 4:
        fehler.append(f"nur {v['grenzen']} harte Grenzen")
    if v['wenn'] < 5:
        fehler.append('zu wenige Sätze unter „Wenn er etwas sagt"')
    if v['vorrat'] < 6:
        fehler.append(f"nur {v['vorrat']} Einträge im Fragenvorrat")
    if v['breit'] > 390:
        fehler.append(f"Überlauf auf {v['breit']}px")
    # Auf allen Telefonbreiten, nicht nur auf einer (siehe Probe).
    if pr.get('eng'):
        fehler.append('die Seite läuft über: ' + ', '.join(pr['eng']))
    if v['schlecht']:
        fehler.append('undefined/NaN/{feld} im Text')
    if not pr['eigenHinweis']:
        fehler.append('die Seite warnt nicht, wenn das eigene Profil gewählt ist')
    # Sitzung 2 öffnet das Chart, und die Fragen stehen da.
    s2 = pr['s2']
    if s2['chartZu']:
        fehler.append('auch Sitzung 2 hält das Chart zu')
    if len(s2['fragen']) < 3:
        fehler.append(f"nur {len(s2['fragen'])} Chart-Fragen in Sitzung 2")
    for q in s2['fragen']:
        if '?' not in q:
            fehler.append(f'eine Chart-Zeile ist keine Frage: „{q[:50]}"')
        # Die Frage wird einem Menschen vorgelesen. Steht „er" oder
        # „ihm" darin, redet sie über ihn statt mit ihm.
        if re.search(r'\b(er|ihm|ihn|seine[rmns]?|sein)\b', q):
            fehler.append(f'dritte Person in einer vorgelesenen Frage: „{q[:60]}"')
    if s2['eigenHinweis']:
        fehler.append('der Hinweis aufs eigene Profil bleibt stehen, obwohl ein '
                      'anderes gewählt ist')
    if pr['vorher'] and s2['fragen'] and pr['vorher'] == '|'.join(s2['fragen']):
        fehler.append('die Fragen ändern sich nicht, wenn man die Person wechselt')
    if pr['nachher'] != 'Probenotiz':
        fehler.append('die Seite holt die Notiz beim Aufbau nicht aus dem '
                      f"Speicher, sondern lässt das Feld leer: „{pr['nachher']}\"")
    if not pr.get('notizSchluessel'):
        fehler.append('die Notiz landet nicht im Speicher')
    elif 'ohne Mensch und Sitzung' in str(pr['notizSchluessel']):
        fehler.append('die Notiz liegt im Speicher, aber nicht je Mensch und '
                      'Sitzung getrennt: ' + str(pr['notizSchluessel']))
    if pr['j0']:
        fehler.append('Fachsprache in den Fragen auf Stufe 0: ' + ', '.join(pr['j0']))
    # Der Riegel war still — jetzt die Frage, ob er überhaupt Fragetext
    # zu lesen hatte und ob der von Stufe 0 kam (Aufgabe 101).
    fehler += pruefwerk.pruefe_stufe0_gelesen(
        pr.get('jstufe'), ' ' * (pr.get('jlaenge') or 0),
        'den Fragen von begleitung.html', mindestens=200)

    sp = pr['spick']
    if not sp:
        fehler.append('der Spickzettel lässt sich nicht öffnen')
    else:
        # Wer während eines Gesprächs scrollen muss, schaut weg —
        # und der Mensch gegenüber sieht das.
        if sp['hoehe'] > 900:
            fehler.append(f"der Spickzettel ist {sp['hoehe']}px hoch — mehr als eine "
                          'Bildschirmhöhe, dann muss man im Gespräch scrollen')
        if sp['fragen'] < 3:
            fehler.append(f"nur {sp['fragen']} Fragen auf dem Spickzettel")
        if not sp['minuten']:
            fehler.append('der Spickzettel zeigt die Minuten nicht')
        if not sp['raus']:
            fehler.append('der Spickzettel sagt nicht, wie man aussteigt')
    # Der Spickzettel liegt im Gespräch vor ihr. Unterläuft er die
    # Regel der Seite, ist er schlimmer als keiner.
    kern1 = []
    m1 = re.search(r"kern:\[(.*?)\],\n  haken", daten, re.S)
    if m1:
        kern1 = re.findall(r"'((?:[^'\\]|\\.)*)'", m1.group(1))
    for q in pr['spick1']:
        if kern1 and q not in [k.replace("\\'", "'") for k in kern1]:
            fehler.append('der Spickzettel für Sitzung 1 zeigt eine Frage, die nicht '
                          f'aus Sitzung 1 stammt — das Chart bleibt dort zu: „{q[:50]}"')
    ln = pr['linsen']
    if ln['anzahl'] != 3:
        fehler.append(f"{ln['anzahl']} Linsen statt drei")
    if ln['werkzeuge'] < 4:
        fehler.append(f"nur {ln['werkzeuge']} Werkzeuge auf der Seite")
    if ln['nichtZeilen'] != ln['werkzeuge']:
        fehler.append('nicht jedes Werkzeug sagt, wann es nicht passt')
    if ln['herkunft'] != ln['werkzeuge']:
        fehler.append('nicht jedes Werkzeug nennt seine Herkunft')
    if ln['abgrenzung'] < 80:
        fehler.append('die Abgrenzung gegen Therapie steht nicht auf der Seite')

grosse = len(html.encode('utf-8'))
print(f"begleitung.html  {grosse:,} Bytes  →  {ziel}".replace(',', '.'))
if pr:
    print(f"  Rauchprobe: {pr['v']['sitzungen']} Sitzungen, {pr['v']['rahmen']} Rahmenpunkte, "
          f"{len(pr['s2']['fragen'])} Chart-Fragen in Sitzung 2, "
          f"{pr['v']['vorrat']} im Vorrat, Notiz aus dem Speicher "
          f"({pr.get('notizSchluessel')})")
for h in hinweise:
    print('  Hinweis: ' + h)
for f_ in fehler:
    print('  FEHLER: ' + f_)
if fehler:
    sys.exit(1)
