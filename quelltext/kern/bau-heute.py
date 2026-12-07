#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Setzt index.html neu zusammen."""
import pathlib, re, sys, subprocess, json

# Die gemeinsamen Prüfungen. Sie stehen in rituale/pruefwerk.py an
# einer Stelle, nicht je bau-*.py eine eigene Fassung (AUFGABEN 33).
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'rituale'))
import pruefwerk

# Für die Reihenfolgeprüfung im Wochenausblick: ein Datum über den
# Jahreswechsel hinweg ist nur dann sortiert, wenn der Monat zählt.
_MONFOLGE = {m: i for i, m in enumerate(
    ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August',
     'September', 'Oktober', 'November', 'Dezember'])}

# Trägt eine Fensterangabe ein genanntes Kalenderdatum ohne Jahreszahl?
# Nur eine echte Datumsform zählt — ein Tag mit Punkt und Monat dahinter.
# Dauerangaben („bis morgen“, „noch drei Tage“) sind keine Daten.
_DATUM = re.compile(
    r'\b\d{1,2}\.\s*(?:\d{1,2}\.|Jan(?:uar)?|Feb(?:ruar)?|März|Apr(?:il)?|Mai'
    r'|Juni?|Juli?|Aug(?:ust)?|Sep(?:tember)?|Okt(?:ober)?|Nov(?:ember)?'
    r'|Dez(?:ember)?)')


def _datum_ohne_jahr(s):
    return bool(_DATUM.search(s)) and not re.search(r'\b20\d\d\b', s)


# Die Regel wird gegen feste Beispiele gehalten, nicht gegen den Himmel von
# heute. Sonst hängt es vom Datum des Durchlaufs ab, ob sie überhaupt greift —
# und ein Fehler darin fällt erst auf, wenn er main rot macht.
for _s in ['bis morgen', 'noch bis morgen', 'noch drei Tage',
           'noch mindestens vier Wochen', 'bis 14. November 2026',
           'bis 3.12.2026', 'noch bis morgen früh']:
    assert not _datum_ohne_jahr(_s), 'Datumsregel schlägt falsch an: ' + _s
for _s in ['bis 14. November', 'bis 3.12.', 'noch bis 1. Januar']:
    assert _datum_ohne_jahr(_s), 'Datumsregel findet das Datum nicht: ' + _s

# ── Kein Text steht zweimal in der Terminliste ──────────────────────
# Am 2026-11-10 war `main` rot, ohne dass sich ein Commit geändert
# hatte: Merkur und Venus drehten in derselben Woche wieder vorwärts,
# in zwei verschiedenen Bereichen. Die Überschriften waren verschieden
# („Merkur läuft wieder direkt — Selbstwert" und „Venus läuft wieder
# direkt — Gesundheit"), der Satz darunter war wortgleich: Er hing am
# Schlüssel „dreht vor- oder rückwärts", die Überschrift am Bereich.
# Genau die Fehlerklasse aus REGELN.md 6f, nur eine Zeile tiefer.
#
# Zwei Antworten darauf. Erstens nennt jeder dieser Sätze seit dem
# 2026-11-10 seinen Bereich (`heute-daten.js`) — eine Karte, die
# weitergeschickt wird, muss allein stehen können (PRODUKT.md
# Abschnitt 2, Punkt 3). Zweitens diese Prüfung: Sie zählt *alle*
# Volltexte der Liste, nicht nur den des Aufmachers. Die alte Fassung
# hat die Dopplung nur gefunden, weil Merkur zufällig oben stand.
def _doppelter_volltext(texte):
    """Der erste Text, der in der Terminliste zweimal steht — oder
    None. Verglichen wird der ganze Text mit vereinheitlichtem
    Leerraum: Zwei Karten dürfen sich ähneln, aber nicht wortgleich
    sein. Leere Texte sind keine Dopplung; ob eine Karte überhaupt
    einen Text trägt, prüft eine andere Regel."""
    gesehen = set()
    for roh in texte:
        k = ' '.join(str(roh).split())
        if not k:
            continue
        if k in gesehen:
            return k
        gesehen.add(k)
    return None


# Feste Beispiele (REGELN.md 6e): Die Eingabe dieser Regel ist der
# Himmel des Tages, also darf sie nicht am Himmel geprüft werden.
assert _doppelter_volltext([]) is None
assert _doppelter_volltext(['Hier wird es zäh.', 'Hier wird es leicht.']) is None
assert _doppelter_volltext(['Hier wird es zäh.', 'Hier wird es zäh.']) \
    == 'Hier wird es zäh.'
assert _doppelter_volltext(['Hier  wird es zäh.', 'Hier wird es zäh.']) \
    == 'Hier wird es zäh.'
assert _doppelter_volltext(['', '', '  ']) is None
# Der Fall vom 2026-11-10, vorher und nachher:
assert _doppelter_volltext(
    ['Was hier seit Wochen zäh war, nimmt wieder Fahrt auf.',
     'Was hier seit Wochen zäh war, nimmt wieder Fahrt auf.']) is not None
assert _doppelter_volltext(
    ['Selbstwert: was hier seit Wochen zäh war, nimmt wieder Fahrt auf.',
     'Gesundheit: was hier seit Wochen zäh war, nimmt wieder Fahrt auf.']) is None


# ── Die Beugung der gebauten Überschriften ──────────────────────────
# Aufgabe 31: Bis zum 2.11. stand auf der Startseite „Jupiter auf dein
# Mond", „Mars quer zu dein Mars", „Saturn gegenüber dein Auftreten".
# Elf Köpfe, keiner richtig.
#
# Die Fehlerklasse ist nicht „es fehlt ein n". Sie ist: Eine Vorlage
# setzt ein Wort ein, dessen Gestalt von zwei Angaben abhängt — dem Fall,
# den die Formel verlangt, und dem Geschlecht des Punktes dahinter — und
# kennt keine von beiden. Deshalb prüft diese Regel beide Angaben und
# nicht ein Wort, das meistens dabeisteht (REGELN.md 6e, Regel 1).
#
# Eine Prüfung auf „steht da ‚dein' vor einem großen Wort" wäre genau
# dieser Fehler noch einmal: „auf deine Venus" und „auf dein Auftreten"
# sind richtig — weiblicher Akkusativ und sächlicher Akkusativ heißen so.
_DEIN = {'nom': {'m': 'dein',  'w': 'deine', 's': 'dein'},
         'akk': {'m': 'deinen', 'w': 'deine', 's': 'dein'},
         'dat': {'m': 'deinem', 'w': 'deiner', 's': 'deinem'}}

# Welchen Fall eine Formel verlangt, steht in den Daten — aber ob diese
# Angabe stimmt, ist keine Sache der Daten, sondern des Deutschen. Stünde
# es nur dort, ließe sich die Prüfung dadurch abstellen, dass man den Fall
# verstellt: Daten und Prüfung wären sich einig und beide falsch.
# Deshalb hier, am Verhältniswort, das den Fall regiert — dem letzten Wort
# der Formel.
_PRAEPFALL = {'auf': 'akk',        # auf die Frage wohin
              'gegenüber': 'dat', 'zu': 'dat', 'mit': 'dat',
              'von': 'dat', 'bei': 'dat', 'an': 'dat'}


def _regierter_fall(formel):
    """Der Fall, den die Formel verlangt — oder None, wenn ihr letztes
    Wort hier nicht steht. Dann ist die Formel neu und ihr Fall ungeklärt;
    das gehört gemeldet und nicht geraten."""
    return _PRAEPFALL.get(formel.rsplit(' ', 1)[-1])


assert _regierter_fall('auf') == 'akk'
assert _regierter_fall('gegenüber') == 'dat'
assert _regierter_fall('quer zu') == 'dat'
assert _regierter_fall('im Einklang mit') == 'dat'
assert _regierter_fall('in Reichweite von') == 'dat'
assert _regierter_fall('in Konjunktion zu') == 'dat'
assert _regierter_fall('längs über') is None

# Dasselbe für die andere Hälfte: Das Geschlecht eines Punktes steht in
# den Daten, aber ob „Mond" männlich ist, entscheidet nicht die Datei.
# Stünde es nur dort, ginge Nummer 2 derselben Probe durch — Daten und
# Prüfung einig, beide falsch. Hier steht das Wort mit Geschlecht und,
# wo es sich beugt, mit seinen Formen: Nominativ ist der Schlüssel,
# dahinter Akkusativ und Dativ. Ein neuer Punkt kommt hier nicht vorbei,
# ohne dass jemand sein Geschlecht genannt hat.
_WORTFORMEN = {
    'Sonne':             ('w', 'Sonne', 'Sonne'),
    'Mond':              ('m', 'Mond', 'Mond'),
    'Merkur':            ('m', 'Merkur', 'Merkur'),
    'Venus':             ('w', 'Venus', 'Venus'),
    'Mars':              ('m', 'Mars', 'Mars'),
    'Jupiter':           ('m', 'Jupiter', 'Jupiter'),
    'Saturn':            ('m', 'Saturn', 'Saturn'),
    'Uranus':            ('m', 'Uranus', 'Uranus'),
    'Neptun':            ('m', 'Neptun', 'Neptun'),
    'Pluto':             ('m', 'Pluto', 'Pluto'),
    # Schwach gebeugt: der Aszendent, den Aszendenten, dem Aszendenten.
    'Aszendent':         ('m', 'Aszendenten', 'Aszendenten'),
    'MC':                ('s', 'MC', 'MC'),
    'Auftreten':         ('s', 'Auftreten', 'Auftreten'),
    # Das Eigenschaftswort beugt mit: der öffentlichen Seite.
    'öffentliche Seite': ('w', 'öffentliche Seite', 'öffentlichen Seite'),
}


def _beugung_fehler(titel, formeln, punkte):
    """Was an einer gebauten Überschrift grammatisch nicht aufgeht — oder None.

    `formeln`: Formel → Fall, etwa {'auf': 'akk', 'gegenüber': 'dat'}.
    `punkte`:  Hauptwort im Nominativ → (Geschlecht, {Fall: Hauptwort}),
               beides aus `bahn-daten.js`, nicht hier noch einmal gepflegt.

    Steht in der Überschrift keine der Formeln, ist sie nicht Sache dieser
    Prüfung und kommt ohne Befund zurück.
    """
    # Die längste zuerst: „in Reichweite von" enthält kein „auf", aber
    # „quer zu" und „zu" würden sich sonst in die Quere kommen.
    for formel in sorted(formeln, key=len, reverse=True):
        marke = ' ' + formel + ' '
        i = titel.find(marke)
        if i < 0:
            continue
        fall = formeln[formel]
        rest = titel[i + len(marke):].strip()
        if ' ' not in rest:
            return f'„{titel}": hinter „{formel}" steht kein Punkt'
        dein, hauptwort = rest.split(' ', 1)
        # Welcher Punkt gemeint ist, verrät das Hauptwort — in jeder
        # Gestalt, die er annehmen kann.
        for nom, (g, beugt) in punkte.items():
            formen = {nom} | set(beugt.values())
            if hauptwort not in formen:
                continue
            soll = _DEIN[fall][g] + ' ' + (beugt.get(fall) or nom)
            if rest != soll:
                return (f'„{titel}": hinter „{formel}" steht {fall.upper()}, '
                        f'also „{soll}" und nicht „{dein} {hauptwort}"')
            return None
        return f'„{titel}": „{hauptwort}" ist kein Punkt aus den Daten'
    return None


# Die Regel gegen feste Beispiele, bevor die erste Seite gebaut wird:
# Welche Überschriften der Himmel heute hergibt, ist Zufall — ob die Regel
# taugt, darf davon nicht abhängen (REGELN.md 6e, Regel 2).
_PB = {'Mond': ('m', {}), 'Venus': ('w', {}),
       'Aszendent': ('m', {'akk': 'Aszendenten', 'dat': 'Aszendenten'}),
       'Auftreten': ('s', {}),
       'öffentliche Seite': ('w', {'dat': 'öffentlichen Seite'})}
_FB = {'auf': 'akk', 'gegenüber': 'dat', 'quer zu': 'dat',
       'im Einklang mit': 'dat', 'in Reichweite von': 'dat',
       'in Konjunktion zu': 'dat'}
for _t in ['Jupiter auf deinen Mond',
           'Mars auf deine Venus',            # weiblicher Akkusativ, richtig
           'Saturn auf dein Auftreten',       # sächlicher Akkusativ, richtig
           'Saturn gegenüber deinem Auftreten',
           'Mars quer zu deinem Mond',
           'Neptun im Einklang mit deiner Venus',
           'Pluto in Reichweite von deiner Venus',
           'Mars auf deinen Aszendenten',
           'Venus gegenüber deiner öffentlichen Seite',
           'Venus auf deine öffentliche Seite',
           'Jupiter in Konjunktion zu deinem Mond',
           'Jupiter ohne Formel dein Mond']:  # keine Formel, nichts zu prüfen
    assert _beugung_fehler(_t, _FB, _PB) is None, \
        'Beugungsregel schlägt falsch an: ' + _t + ' → ' + str(_beugung_fehler(_t, _FB, _PB))
for _t in ['Jupiter auf dein Mond',
           'Mars quer zu dein Mond',
           'Saturn gegenüber dein Auftreten',
           'Jupiter in Reichweite von deine Venus',
           'Pluto im Einklang mit dein Mond',
           'Mars gegenüber deinem Aszendent',
           'Venus gegenüber deine öffentliche Seite',
           'Jupiter in Konjunktion zu dein Mond']:
    assert _beugung_fehler(_t, _FB, _PB), 'Beugungsregel findet den Fehler nicht: ' + _t
assert _beugung_fehler('Jupiter auf deinen Saturn', _FB, _PB), \
    'ein Punkt, den es in den Daten nicht gibt, muss auffallen'


hier = pathlib.Path(__file__).parent
wiki = hier.parent / 'wiki'
rit  = hier.parent / 'rituale'


def lies(p):
    return p.read_text(encoding='utf-8')


kopf = """<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Jetzt &middot; Astro-Charlie</title>
<link rel="stylesheet" href="schriften/schriften.css">
<script src="profil.js"></script>
<style>
"""

ber = hier.parent / 'bereiche'

# Aufgabe 94: kern/fuellen.js liegt mit auf der Seite. Die Lücken
# einer Vorlage füllt AC_FUELL — die eine Stelle, an der ein
# fehlender Wert abbricht statt lautlos zu verschwinden.
fuellen = lies(hier / 'fuellen.js')

html = (kopf + lies(rit / 'basis.css') + "\n" + lies(hier / 'kern-stil.css')
        + "\n" + lies(hier / 'heute-stil.css')
        + "\n" + lies(ber / 'wahl-stil.css')
        + '</style><script src="niveau.js" defer></script>\n'
          '<script src="wortwahl.js" defer></script>\n</head><body>\n'
        + lies(hier / 'heute-koerper.html') + "\n<script>\n" + fuellen + "\n"
        + lies(rit / 'engine.js') + "\n"
        + lies(rit / 'himmel.js') + "\n"
        + lies(rit / 'ritual.js') + "\n"
        + lies(hier / 'kern-rad.js') + "\n"
        + lies(hier.parent / 'zeit' / 'zeit-rechner.js') + "\n"
        # Die eine Liste der Bereiche vor dem Rechner, der sie holt.
        + lies(ber / 'lebensbereiche.js') + "\n"
        + lies(ber / 'bereich-rechner.js') + "\n"
        + lies(ber / 'bereich-daten.js') + "\n"
        + lies(ber / 'wahl-daten.js') + "\n"
        + lies(ber / 'wahl-app.js') + "\n"
        + lies(hier / 'themen-daten.js') + "\n"
        + lies(hier / 'bahn-rechner.js') + "\n"
        + lies(hier / 'bahn-daten.js') + "\n"
        # Die Sätze der Seite vor der Anzeige, die sie holt.
        + lies(hier / 'heute-daten.js') + "\n"
        + lies(hier / 'heute-app.js')
        + "\n</script>\n</body></html>\n")

ziel = wiki / 'index.html'
# Die App-Ansicht: Manifest, Symbol, Zwischenspeicher. Die Zeilen dafür
# stehen in app/app-kopf.html — an einer Stelle für alle Seiten.
html = html.replace('<head>', '<head>' + (hier.parent / 'app' / 'app-kopf.html').read_text(encoding='utf-8'), 1)
ziel.write_text(html, encoding='utf-8')

fehler, hinweise = [], []
koerper = lies(hier / 'heute-koerper.html')
app = lies(hier / 'heute-app.js')
daten = [lies(hier / 'heute-daten.js'), lies(hier / 'themen-daten.js'),
         lies(hier / 'bahn-daten.js')]

# ── In heute-app.js steht kein Satz, und sie beugt „dein" nicht ──
# Aufgabe 48 (aus 34 und 38). Bis zum 2026-11-09 standen hier
# einhundertsechzig Zeichenketten und achtmal ein von Hand
# geschriebenes „dein" — auf der Seite, die ein Mensch am häufigsten
# vor sich hat. Die Regeln stehen in rituale/pruefwerk.py an einer
# Stelle (Aufgabe 43); ab hier hält der Riegel sie.
#
# Was dieser Riegel verhindert, ist nicht ein Tippfehler, sondern eine
# Bauart: Ein Satz in der Anzeige wandert beim Umzug nach Stufe 3 nicht
# mit (PRODUKT.md Abschnitt 7), und ein „dein" in der Anzeige kennt das
# Geschlecht des Punktes nicht — so entstand „dein Venus" in der
# Mechanikzeile von „Schlaf und Bewegung". Die Form bildet jetzt
# B_BEUGE aus bahn-daten.js.
fehler += pruefwerk.pruefe_anzeige_satzfrei(app, 'heute-app.js', 'heute-daten.js')
fehler += pruefwerk.pruefe_anzeige_ohne_dein(app, 'heute-app.js')
fehler += pruefwerk.pruefe_fueller(app, 'heute-app.js')
# ── Der große Satzanfang kommt von einer Stelle (Aufgabe 99) ────
#      `PLANET[k].kurz(n)` liefert „deine Sonne" — eine gebeugte
#      Form in Kleinschreibung. Wer sie an einen Absatzanfang
#      setzt, muss sie großschreiben, und bis zum 2026-12-02 hat
#      sich das jede Anzeige selbst gebaut: elf Fassungen unter
#      sieben Namen, von denen keine den ersten Buchstaben hinter
#      einem `<b>` fand. Diese Anzeige ruft jetzt `AC_GROSS` aus
#      `kern/fuellen.js`; dieser Riegel hält, dass es dabei bleibt.
fehler += pruefwerk.pruefe_grossschreibung(app, 'heute-app.js')
#      Die Gegenprobe: ein grüner Riegel kann auch heißen, dass er
#      heute nichts zu finden hatte (`REGELN.md` 6e, Nachsatz).
_mit = app + '\nvar _gegenprobe=s.charAt(0).toUpperCase()+s.slice(1);\n'
if not pruefwerk.pruefe_grossschreibung(_mit, 'heute-app.js'):
    fehler.append('der Riegel gegen die eigene Großschreibung greift in '
                  'heute-app.js nicht — dann hält er nur, was heute zufällig '
                  'nicht dasteht')
#      Und die Seite trägt die Stelle wirklich mit: ein Aufruf ohne
#      `kern/fuellen.js` darauf wäre keine rote Prüfung, sondern ein
#      stummer Fehler erst auf der gezeichneten Seite.
_fehlt_stelle = pruefwerk.ruft_ohne_stelle(ziel.read_text(encoding='utf-8'))
if _fehlt_stelle:
    fehler.append('die Seite ruft ' + ', '.join(_fehlt_stelle)
                  + ', hat aber kern/fuellen.js nicht mit darauf')


# ── Ein Handgriff verspricht nichts ───────────────────────────
# Dieselbe Regel wie auf der Bereichsseite, aus derselben Datei
# (AUFGABEN 33). „Heute" zeigt dieselben Handgriffe, also muss hier
# dasselbe anschlagen — und zwar auch ohne Browser.
fehler += pruefwerk.pruefe_handgriffe(lies(ber / 'bereich-daten.js'))

# Und die Gegenprobe gegen die Fehlerklasse, die eine Datenprüfung
# nicht sieht: eine Anzeige, die ihren Handgriff selbst mitbringt.
# Bis zum 5.11. stand in handgriff() genau das — zwei Sätze, die in
# keiner Datendatei standen und deshalb von keiner Prüfung gelesen
# wurden. Gemessen wird am Rückgabewert: er kommt aus den Daten oder
# er kommt nicht durch.
for _m in re.finditer(r'function handgriff\(.*?\n\}', app, re.S):
    for _r in re.findall(r'return\s+([^;]+);', _m.group(0)):
        if "'" in _r or '"' in _r or '`' in _r:
            fehler.append('handgriff() in heute-app.js gibt einen eigenen Satz '
                          'zurück statt eines aus bereich-daten.js: '
                          f'„{_r.strip()[:60]}" — dann liest ihn keine Prüfung')

# Deutsche Substantive bleiben groß — toLowerCase macht daraus Unsinn.
if '.toLowerCase(' in app:
    fehler.append('toLowerCase verändert deutsche Großschreibung — nicht benutzen')

ids = set(re.findall(r'\bid="([A-Za-z0-9_-]+)"', koerper))
# Fehlerklasse: eine Seite richtet sich nach der Bereichsauswahl,
# bietet sie aber nicht an — oder umgekehrt.
if 'berwahl' not in ids:
    fehler.append('die Leiste für die Bereichsauswahl fehlt im Körper')
if 'AC_WAHL' not in app:
    fehler.append('die Startseite beachtet die Bereichsauswahl nicht')
if "addEventListener('ac-bereiche'" not in app:
    fehler.append('der Kurzblick wird nach einer Änderung der Auswahl '
                  'nicht neu gezeichnet')
gesucht = set(re.findall(r"""\bel\(['"]([A-Za-z0-9_-]+)['"]\)""", app))
if gesucht - ids:
    fehler.append('Skript sucht IDs, die es nicht gibt: ' + ', '.join(sorted(gesucht - ids)))

auf, zu = len(re.findall(r'<div\b', koerper)), len(re.findall(r'</div>', koerper))
if auf != zu:
    fehler.append(f'div-Bilanz: {auf} auf, {zu} zu')

# ── Jede genannte Seite gibt es ────────────────────────────────
# Bis zum 2026-11-09 suchte diese Prüfung nach `href="…"` und las nur
# `koerper + app`. Beides war zu eng, und Aufgabe 48 hat es sichtbar
# gemacht: Seit die Dateinamen beim Text in `heute-daten.js` stehen —
# als `ohneProfilDatei` und als `wo:'zauber.html|…'` —, kam kein
# einziger davon mehr an dieser Prüfung vorbei. Sie wäre grün geblieben,
# weil ihr Fall nicht mehr bei ihr vorbeikommt (REGELN.md 6e, umgekehrt).
#
# Geprüft wird jetzt die Form, die gemeint ist: der Name einer Seite,
# wo immer er steht. Nicht das Attribut, das meistens davorsteht.
def _seitennamen(text):
    """Jede Seite, die irgendwo genannt wird — in einem Attribut, in
    einer Zeichenkette, mit Sprungmarke oder mit Beschriftung."""
    return set(re.findall(r'\b([a-z0-9][a-z0-9_-]*\.html)\b', text))


assert _seitennamen('<a href="bereiche.html#ber-x">') == {'bereiche.html'}
assert _seitennamen("wo:'zauber.html|Planetenstunden heute'") == {'zauber.html'}
assert _seitennamen("datei:'profile.html',") == {'profile.html'}
assert _seitennamen('siehe themen-daten.js') == set()
assert _seitennamen('kein Verweis hier') == set()
assert _seitennamen("'a.html' und \"b.html\"") == {'a.html', 'b.html'}

_verweise = _seitennamen(koerper + app + '\n'.join(daten))
# Und die Gegenprobe, dass sie überhaupt etwas findet: Die Seite nennt
# die vier Türen und die Bereichsseite. Findet die Regel weniger als
# fünf Seiten, sucht sie an der falschen Stelle — dann ist ihr Grün
# keine Aussage.
if len(_verweise) < 5:
    fehler.append(f'die Verweisprüfung findet nur {len(_verweise)} Seiten — '
                  'die Startseite nennt mehr, also sucht sie falsch')
for href in sorted(_verweise):
    if not (wiki / href).exists():
        fehler.append('Verweis ins Leere: ' + href)

# Die Signaturen der geliehenen Module: lieber hier anschlagen als im Browser
sig = lies(rit / 'himmel.js') + lies(rit / 'ritual.js')
for name, muster in [('ohneLauf liefert .leer', r'leer:\s*!!'),
                     ('naechsterZeichenwechsel nimmt nur jd', r'function naechsterZeichenwechsel\(jd\)'),
                     ('stationen liefert .direkt', r'direkt:\s*\(fb>=0\)'),
                     ('lunationen nimmt von und bis', r'function lunationen\(von,bis\)')]:
    if not re.search(muster, sig):
        fehler.append('Modul hat sich geändert — ' + name + ' stimmt nicht mehr')

# Rauchprobe
probe = hier / '_probe-heute.js'
probe.write_text(r"""
const {chromium}=(function(){const orte=[process.env.AC_PLAYWRIGHT,'playwright','/opt/npm-tools/node_modules/playwright'];for(const o of orte){if(!o)continue;try{return require(o);}catch(e){}}throw new Error('Playwright nicht gefunden. AC_PLAYWRIGHT setzen oder playwright installieren.');})();
(async()=>{
const b=await chromium.launch(); const f=[];
/* Was auf der Seite steht, je Stufe. Geprueft wird in Python:
   Der Rauchlauf berichtet, die Regel entscheidet
   (REGELN.md 6e). */
const texte=[];
const p=await (await b.newContext({viewport:{width:390,height:900}})).newPage();
p.on('pageerror',e=>f.push(String(e.message).slice(0,130)));
await p.addInitScript(()=>{localStorage.removeItem('ac_kap_heute');
 localStorage.setItem('ac_profile_v1',JSON.stringify(
 {v:1,eigen:'p1',aktiv:'p1',zeigeNamen:true,liste:[{id:'p1',name:'Probe Person',alias:'Probe',
  y:1980,mo:7,d:15,h:14,mi:20,tz:1,lat:52.52,lon:13.405,ort:'Berlin',
  wlat:52.52,wlon:13.405,wort:'Berlin',eigen:true,readings:[]}]}));});
await p.goto('file://ZIEL'); await p.waitForTimeout(1500);
if(!(await p.evaluate(()=>[...document.querySelectorAll('a[href="profile.html"]')].some(a=>a.checkVisibility())))) f.push('mit Profil kein sichtbarer Weg zu den Profilen');
const v=await p.evaluate(()=>({
  gruss:(document.getElementById('htgruss')||{}).textContent.trim(),
  satz:(document.getElementById('htsatz')||{}).textContent.trim().length,
  fakten:document.querySelectorAll('.ht-f').length,
  woche:document.querySelectorAll('.we').length,
  bereiche:document.querySelectorAll('.ht-b').length,
  bnamen:[...document.querySelectorAll('.ht-bn')].map(x=>x.textContent.trim()),
  btexte:[...document.querySelectorAll('.ht-bt')].filter(x=>x.textContent.trim().length>30).length,
  btext:[...document.querySelectorAll('.ht-bt')].map(x=>x.textContent.trim()),
  radfelder:document.querySelectorAll('.kr-haus').length,
  transit:document.querySelectorAll('.kr-tk').length,
  kap:document.querySelectorAll('.kb').length,
  /* Dazu die ungefüllte Lücke: Eine Vorlage, die „{bereich}" auf die
     Seite schreibt, ist derselbe Fehler wie „undefined" — ein Wort,
     das die Anzeige nicht eingesetzt hat. */
  schlecht:/undefined|NaN|\[object|Invalid|\{[a-z]+\}/.test(document.body.innerText),
  breit:document.body.scrollWidth}));
/* Was gerade läuft: der neue Abschnitt vom 28.10. */
const lauf=await p.evaluate(()=>({
  karten:[...document.querySelectorAll('.lf')].length,
  haupt:document.querySelectorAll('.lf-haupt').length,
  saetze:[...document.querySelectorAll('.lf-was')].map(x=>x.textContent.trim()),
  wanderer:[...document.querySelectorAll('.lf-tech')]
    .map(x=>(x.textContent.trim().split(' ')[0]||'')),
  bahnen:document.querySelectorAll('.lf-bahn').length,
  marken:[...document.querySelectorAll('.lf-bahn')].map(b=>({
    jetzt:!!b.querySelector('.lf-jetzt'),
    exakt:!!b.querySelector('.lf-exakt')})),
  klein:[...document.querySelectorAll('.lf-tech')]
    .filter(x=>/\b(konjunktion|quadrat|trigon|sextil|opposition)\b/.test(x.textContent))
    .map(x=>x.textContent.slice(0,60))}));

/* Die Woche als Woche: Form, Band, Gruppen, Ausblick.
   Vorher war das eine Liste aus zehn Tagen. */
const wo=await p.evaluate(()=>{
  const tage=[...document.querySelectorAll('#htwoband .wt')];
  const grp=[...document.querySelectorAll('.wo-grp')];
  return {
    form:(document.getElementById('htwoform')||{}).textContent.trim(),
    tage:tage.length,
    heute:tage.filter(t=>t.classList.contains('ist')).length,
    heuteErst:tage.length?tage[0].classList.contains('ist'):false,
    klickbar:tage.filter(t=>t.tagName==='A').length,
    punkteOhneGruppe:tage.filter(t=>t.tagName==='A'&&!document.getElementById(
      t.getAttribute('href').slice(1))).length,
    gruppen:grp.length,
    koepfe:grp.map(g=>(g.querySelector('.wo-gh')||{}).textContent||''),
    lose:[...document.querySelectorAll('.we')].filter(w=>!w.closest('.wo-grp')).length,
    danach:(document.getElementById('htwodanach')||{}).textContent.trim()};
});

/* Treffer und Zeitstrahl. */
const tr=await p.evaluate(()=>{
  const karten=[...document.querySelectorAll('.tr')];
  const st=[...document.querySelectorAll('.st-e')];
  return {
    karten:karten.length,
    titel:karten.map(c=>(c.querySelector('.tr-n')||{}).innerText||''),
    saetze:karten.map(c=>((c.querySelector('.tr-s')||{}).textContent||'').trim()),
    balken:karten.filter(c=>c.querySelector('.tr-bahn i')).length,
    tempoZeilen:document.querySelectorAll('.tr-t').length,
    schnellGetrennt:!!document.querySelector('.trs-l'),
    strahl:st.length,
    strahlOffen:st.filter(d=>d.open).length,
    strahlTage:st.map(d=>((d.querySelector('.st-d')||{}).textContent||'').trim()),
    strahlNamen:st.map(d=>((d.querySelector('.st-n')||{}).innerText||'').trim()),
    strahlTexte:st.map(d=>((d.querySelector('.st-i p')||{}).textContent||'').trim()),
    monate:[...document.querySelectorAll('.st-m')].map(e=>e.textContent.trim()),
    jetztMarke:!!document.querySelector('.st-jetzt'),
    mehrTreffer:!document.getElementById('httreffermehr').hidden,
    mehrStrahl:!document.getElementById('htstrahlmehr').hidden};
});

/* Aufgabe 31: die Beugung der Köpfe, beide Register getrennt.
   innerText zeigt immer nur das Register der eingestellten Stufe —
   geprüft gehören beide, sonst bleibt die Stufe-2-Fassung ungesehen.
   Die Tabellen kommen aus bahn-daten.js und nicht aus einer zweiten
   Liste in bau-heute.py: eine Angabe, eine Stelle. */
const bg=await p.evaluate(()=>{
  const paare=e=>({s0:((e.querySelector('[data-bis="1"]')||{}).textContent||'').trim(),
                   s2:((e.querySelector('.ac-tech')||{}).textContent||'').trim()});
  const punkte={};
  Object.keys(B_ZIEL).forEach(k=>{
    [B_ZIEL[k], B_ZIEL[k].laie].forEach(z=>{
      if(z && z.wort) punkte[z.wort]=[z.g, z.beugt||{}]; });
  });
  const formeln={};
  Object.keys(B_WINKELWORT).forEach(a=>{
    formeln[B_WINKELWORT[a].wort]=B_WINKELWORT[a].fall;
    formeln[B_WINKELTECH.vor+' '+a+' '+B_WINKELTECH.nach]=B_WINKELTECH.fall;
  });
  return {punkte:punkte, formeln:formeln,
          koepfe:[...document.querySelectorAll('.tr-n, .st-n')].map(paare)};
});

/* Schlaf und Bewegung: die Trennung von Gemessenem und
   Ueberliefertem ist hier die ganze Prüfung. */
const kp=await p.evaluate(()=>{
  const w=document.getElementById('htkoerperteil'); if(!w) return null;
  const sum=[...w.querySelectorAll('.th-dazu summary')].map(e=>e.textContent.trim());
  return {
    da:true,
    kopf:((w.querySelector('.kp-kopf')||{}).textContent||'').trim(),
    schlaf:((w.querySelectorAll('.kp-k p')[0]||{}).textContent||'').trim(),
    bewegung:((w.querySelectorAll('.kp-k')[1]||{}).textContent||'').trim(),
    treffer:w.querySelectorAll('.kp-tr').length,
    herkunft:sum,
    selbst:!!w.querySelector('.kp-selbst'),
    text:w.innerText};
});

/* Der Aufmacher: Datum, Dopplung, Fensterangaben. */
const auf=await p.evaluate(()=>{
  const k=document.querySelector('.ht-auf-k');
  const titel=[...document.querySelectorAll('.we .tt')].map(x=>x.textContent.trim());
  return {
    da:!!k,
    wann:(document.querySelector('.ht-auf-w')||{}).textContent||'',
    titel:(document.querySelector('.ht-auf-t')||{}).textContent.trim()||'',
    text:(document.querySelector('.ht-auf-x')||{}).textContent.trim()||'',
    wochentitel:titel,
    volltexte:[...document.querySelectorAll('.we:not(.we-oben) .tx')]
      .map(x=>x.textContent.trim()),
    fenster:[...document.querySelectorAll('.ht-bbis-v')].map(x=>x.textContent.trim()),
    erstGross:!!document.querySelector('.ht-b-gross'),
    stellZu:!document.querySelector('#htstell').open,
    stellOben:(()=>{ const st=document.querySelector('#htstell'),
      be=document.querySelector('#htbereicheteil');
      return st&&be ? st.getBoundingClientRect().top < be.getBoundingClientRect().top : false; })()};
});

// „Wenig" muss die hinteren Bänder ausblenden
await p.evaluate(()=>document.querySelector('.kb[data-k="wenig"]').click());
await p.waitForTimeout(220);
const k=await p.evaluate(()=>({
  wocheWeg:document.getElementById('htwocheteil').hidden,
  themenWeg:document.getElementById('htthementeil').hidden,
  koerperWeg:document.getElementById('htkoerperteil').hidden,
  laeuftDa:!document.getElementById('httrefferteil').hidden,
  bereicheDa:!document.getElementById('htbereicheteil').hidden,
  jetztDa:!document.getElementById('htjetzt').hidden}));
/* Erst die Kapazität zurückstellen, dann auf Stufe 0 messen.
   Sonst misst die Laienprüfung eine Seite, auf der die Hälfte der
   Abschnitte gerade vom Klick auf „Wenig" ausgeblendet ist —
   dieselbe Fehlerklasse, die am 29.10. bei der Mechanikzählung
   auffiel, nur eine Zeile weiter unten. */
await p.evaluate(()=>{ const b=document.querySelector('.kb[data-k="viel"]')
  || document.querySelector('.kb:not([data-k="wenig"])'); if(b) b.click(); });
await p.waitForTimeout(260);
const kapZurueck=await p.evaluate(()=>!document.getElementById('htthementeil').hidden);
/* Auf Stufe 0 darf die Startseite keine Fachsprache zeigen. */
await p.evaluate(()=>{ if(window.AC_NIV) AC_NIV.setzen(0); }); await p.waitForTimeout(400);
texte.push(['Stufe 0',await p.evaluate(()=>document.body.innerText)]);
/* Jetzt erst wird die Mechanik in „Schlaf und Bewegung“ gezählt.
   Vorher stand der Wissensstand auf dem Auslieferstand, und dort
   SOLL sie zu sehen sein — die Zahl maß also den Normalfall und
   meldete ihn als Regelbruch.

   Zwei Fallen stecken in der Messung selbst, und beide haben hier
   schon zugeschlagen:

   offsetParent taugt nicht als Sichtprüfung — in einer zugeklappten
   Klappe hat ein Kind weiter eine Box und einen offsetParent.
   checkVisibility() beantwortet genau die Frage, die gemeint ist.

   Und innerText taugt es auch nicht: Ist der Abschnitt selbst nicht
   gerendert — der Klick auf „Wenig“ oben blendet ihn aus —, gibt
   innerText den rohen Textinhalt zurück, samt allem, was auf Stufe 0
   gerade versteckt ist. Deshalb wird für die Messung kurz wieder
   alles eingeblendet und danach zurückgestellt: Eine Prüfung, die an
   einem ausgeblendeten Abschnitt misst, prüft nichts. */
if(kp) kp.techSichtbar=await p.evaluate(()=>{
  const w=document.getElementById('htkoerperteil'); if(!w) return 0;
  const ist=document.querySelector('#htkapr .kb.ist');
  const zurueck=ist?ist.getAttribute('data-k'):null;
  const viel=document.querySelector('.kb[data-k="viel"]');
  if(viel) viel.click();
  const n=[...w.querySelectorAll('.ac-tech')].filter(e=>
    e.checkVisibility ? e.checkVisibility() : e.offsetParent!==null).length;
  if(zurueck && zurueck!=='viel'){
    const b=document.querySelector('.kb[data-k="'+zurueck+'"]');
    if(b) b.click();
  }
  return n;});
/* Zwei Listen, nicht eine. Der Unterschied ist der ganze Punkt.

   MECHANIK ist Fachsprache: Worte, die einen Rechenweg verschl\u00fcsseln.
   Wer \u201eOrbis" nicht kennt, kann es nicht erraten, und es hilft ihm
   auch nichts. Das bleibt auf Stufe 0 drau\u00dfen.

   NAMEN sind etwas anderes: \u201eMerkur r\u00fcckl\u00e4ufig" und \u201eVollmond" sind
   die Worte, unter denen die Leute diese Sachen kennen und nach
   ihnen suchen. Sie wegzulassen macht die Seite nicht
   zug\u00e4nglicher, sondern unkenntlich \u2014 genau das hat Mandy am
   28.10. bemerkt. Sie d\u00fcrfen vorkommen; der Preis steht unten:
   \u201eDie gro\u00dfen Themen" muss sie erkl\u00e4ren. REGELN.md Abschnitt 2a. */
const MECHANIK=['Konjunktion','Quadrat','Trigon','Sextil','Orbis','Transit',
 'Aszendent','Whole','Radix','Planetenstunde','Planetenstunden','Ekliptik',
 'Orbis','applikativ','separativ'];
const NAMEN=['Pluto','Neptun','Uranus','Saturn','Jupiter','Merkur',
 'r\u00fcckl\u00e4ufig','Kazimi'];
const wortDa=(t,x)=>new RegExp('(?<![A-Za-z\u00c4\u00d6\u00dc\u00e4\u00f6\u00fc\u00df])'+x+
  '(?![A-Za-z\u00c4\u00d6\u00dc\u00e4\u00f6\u00fc\u00df])').test(t);
const j0=await p.evaluate(J=>{
  const t=document.body.innerText;
  return J.filter(x=>new RegExp('(?<![A-Za-z\u00c4\u00d6\u00dc\u00e4\u00f6\u00fc\u00df])'+x+
    '(?![A-Za-z\u00c4\u00d6\u00dc\u00e4\u00f6\u00fc\u00df])').test(t)); }, MECHANIK);
/* Welche Namen auf Stufe 0 \u00fcberhaupt vorkommen \u2014 und ob der
   Abschnitt da ist, der sie erkl\u00e4rt. */
const n0=await p.evaluate(J=>{
  const t=document.body.innerText;
  const w=document.getElementById('htthementeil');
  return {benutzt:J.filter(x=>new RegExp('(?<![A-Za-z\u00c4\u00d6\u00dc\u00e4\u00f6\u00fc\u00df])'+x+
    '(?![A-Za-z\u00c4\u00d6\u00dc\u00e4\u00f6\u00fc\u00df])').test(t)),
    erklaertDa:!!(w && w.offsetParent!==null && w.querySelector('.th-was'))};
}, NAMEN);

/* Der Preis f\u00fcr diese Ausnahme: Jeder Name muss auf derselben
   Karte erkl\u00e4rt werden, in Alltagssprache, bevor irgendetwas
   anderes dasteht. Ein Name ohne Erkl\u00e4rung ist Fachsprache. */
const th=await p.evaluate(()=>[...document.querySelectorAll('.th')].map(c=>({
  name:(c.querySelector('.th-n')||{}).textContent||'',
  was:((c.querySelector('.th-was')||{}).textContent||'').trim(),
  tut:((c.querySelector('.th-tut')||{}).textContent||'').trim(),
  felder:[...c.querySelectorAll('.th-felder li')].map(e=>e.textContent.trim()),
  schnittGrenze:!!c.querySelector('.th-schnitt .th-grenze'),
  schnitt:!!c.querySelector('.th-schnitt'),
  gut:!!c.querySelector('.th-z'),
  wasVorTut:(()=>{ const a=c.querySelector('.th-was'), b=c.querySelector('.th-tut');
    return (a&&b) ? (a.compareDocumentPosition(b)&4)===4 : true; })(),
  techSichtbar:[...c.querySelectorAll('.th-tech')].filter(e=>e.offsetParent!==null).length
})));
const t0=await p.evaluate(()=>[...document.querySelectorAll('.ac-tech')]
  .filter(e=>e.offsetParent!==null).length);
await p.evaluate(()=>{ if(window.AC_NIV) AC_NIV.setzen(3); }); await p.waitForTimeout(400);
texte.push(['Stufe 3',await p.evaluate(()=>document.body.innerText)]);
const t3=await p.evaluate(()=>[...document.querySelectorAll('.ac-tech')]
  .filter(e=>e.offsetParent!==null).length);
/* Die Bereichsauswahl: da, wirksam, und sie sagt, dass sie ausblendet. */
const wahl=await p.evaluate(()=>({
  knoepfe:document.querySelectorAll('#berwahl button[data-bw]').length,
  tipp:(document.querySelector('#berwahl .bw-tipp')||{}).textContent||''}));

await p.evaluate(()=>{ window.AC_WAHL.setzen(['liebe']); });
await p.waitForTimeout(800);
const einer=await p.evaluate(()=>({
  bereiche:document.querySelectorAll('.ht-b').length,
  namen:[...document.querySelectorAll('.ht-bn')].map(x=>x.textContent.trim()),
  tipp:(document.getElementById('htbwhin')||{}).innerText||'',
  gespeichert:JSON.parse(localStorage.getItem('ac_profile_v1')||'{}').bereiche||[]}));
await p.evaluate(()=>{ window.AC_WAHL.setzen([]); });
await p.waitForTimeout(800);
const zurueck=await p.evaluate(()=>document.querySelectorAll('.ht-b').length);
console.log(JSON.stringify({v,k,kapZurueck,j0,n0,th,kp,tr,bg,t0,t3,lauf,wo,auf,wahl,einer,zurueck,fehler:[...new Set(f)],texte}));
await b.close();})();
""".replace('file://ZIEL', 'file://' + str(ziel)), encoding='utf-8')
# Die Einsetzung greift auf die ganze Adresse und nicht auf das Wort
# „ZIEL": Seit die Rauchprobe B_ZIEL aus der Seite liest, stünde sonst
# mitten im Skript „B_/pfad/zu/index.html". Dieselbe Fehlerklasse wie
# in REGELN.md 6e — ein Allerweltswort als Schlüssel.
try:
    r = subprocess.run(['node', str(probe)], capture_output=True, text=True, timeout=180)
    pr = json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else None
    if pr is None:
        fehler.append('Rauchprobe: ' + (r.stderr.strip().splitlines() or ['?'])[-1][:170])
except Exception as e:
    fehler.append('Rauchprobe: ' + str(e)[:170]); pr = None
finally:
    probe.unlink(missing_ok=True)

if pr:
    v, k = pr['v'], pr['k']
    for f_ in pr['fehler']:
        fehler.append('JS-Fehler: ' + f_)
    if not v['gruss']:       fehler.append('kein Gruß im Kopf')
    if v['satz'] < 80:       fehler.append('der Jetzt-Satz ist leer oder zu kurz')
    if v['fakten'] < 3:      fehler.append(f'nur {v["fakten"]} Fakten im Kopf')
    if v['woche'] < 2:       fehler.append(f'nur {v["woche"]} Einträge in der Woche')
    if v['bereiche'] < 3:    fehler.append(f'nur {v["bereiche"]} Bereiche im Kurzblick')
    if v['bereiche'] > 4:    fehler.append(f'{v["bereiche"]} Bereiche — der Kurzblick soll kurz sein')
    if len(set(v['bnamen'])) != len(v['bnamen']):
        fehler.append('ein Bereich steht zweimal im Kurzblick: ' + ', '.join(v['bnamen']))
    if len(set(v['btext'])) != len(v['btext']):
        fehler.append('derselbe Handgriff steht mehrfach im Kurzblick')
    # Und am gezeichneten Ergebnis, nicht nur an den Daten: Was hier
    # steht, hat ein Mensch vor sich.
    fehler += pruefwerk.pruefe_gezeichnete_handgriffe(v['btext'], '„Heute"')
    if v['btexte'] < v['bereiche']:
        fehler.append('nicht jeder Bereich im Kurzblick sagt, was zu tun ist')
    if v['radfelder'] != 12: fehler.append('Rad unvollständig')
    if v['transit'] < 8:     fehler.append(f'nur {v["transit"]} Transitpunkte')
    if v['kap'] != 3:        fehler.append('Kapazitätsschalter fehlt')
    if v['schlecht']:        fehler.append('undefined/NaN/Invalid oder eine ungefüllte Lücke im Text')
    if v['breit'] > 390:     fehler.append(f'Überlauf auf {v["breit"]}px')
    if not k['wocheWeg']:
        fehler.append('„Wenig" blendet die Terminliste nicht aus')
    # Wer wenig Kapazität angibt, hat sie nicht für eine längere
    # Seite. Die langen Abschnitte gehen weg, der Kern bleibt.
    if not k['themenWeg']:
        fehler.append('„Wenig" blendet „Die großen Themen" nicht aus')
    if not k['koerperWeg']:
        fehler.append('„Wenig" blendet „Schlaf und Bewegung" nicht aus')
    if not k['laeuftDa']:
        fehler.append('„Wenig" blendet auch „Was dein Bild gerade trifft" aus — das ist der Kern')
    if not pr['kapZurueck']:
        fehler.append('die Kapazität lässt sich nicht zurückstellen — dann misst '
                      'alles danach eine halb ausgeblendete Seite')
    if not k['bereicheDa']:
        fehler.append('„Wenig" blendet die Bereiche aus — die sollen bleiben')
    if not k['jetztDa']:
        fehler.append('„Wenig" blendet auch das Jetzt-Band aus')
    # ── Keine Zahl im sichtbaren Text trägt einen Punkt ─────────
    #     `REGELN.md` Abschnitt 4 verlangt das Komma, und die Regel
    #     dafür steht seit dem 2026-11-26 an einer Stelle — gerufen
    #     hat sie bis zum 2026-12-03 fast niemand (Aufgabe 100). Die
    #     Zahl mit dem Punkt entsteht erst beim Zeichnen; kein Blick
    #     in den Quelltext findet sie.
    #
    #     Gelesen wird auf Stufe 0 und auf Stufe 3: Dort stehen die
    #     Grade und Orben, die es auf Stufe 0 gar nicht gibt — eine
    #     Prüfung an einer Stelle wäre eine, deren Fall heute nicht
    #     vorkam (REGELN.md 6e).
    _texte = pr.get('texte') or []
    if len(_texte) < 2:
        fehler.append(f'die Rauchprobe hat nur {len(_texte)} von zwei Stufen '
                      'gelesen — ohne Text prüft die Zahlenregel nichts')
    for _lage, _text in _texte:
        fehler += pruefwerk.pruefe_dezimalpunkte(_text, f'der Seite ({_lage})')
    #     Und die Gegenprobe: ein grüner Riegel kann auch heißen, dass
    #     er heute nichts zu finden hatte (REGELN.md 6e).
    if _texte and not pruefwerk.pruefe_dezimalpunkte(
            _texte[0][1] + '\nOrbis 3.00 Grad'):
        fehler.append('die Zahlenprüfung schlägt auf dem Text dieser Seite '
                      'nicht mehr an — dann hält sie nur, was heute '
                      'zufällig nicht dasteht')
    if pr['j0']:
        fehler.append('Fachsprache auf Stufe 0 sichtbar: ' + ', '.join(pr['j0']))
    # Namen darf die Seite nennen — aber nur, solange der Abschnitt
    # dasteht, der sie erklärt. Ohne ihn wären es doch wieder Worte,
    # die man kennen muss, um mitzukommen.
    if pr['n0']['benutzt'] and not pr['n0']['erklaertDa']:
        fehler.append('Namen auf Stufe 0 (' + ', '.join(pr['n0']['benutzt']) +
                      '), aber „Die großen Themen" erklärt sie nicht')
    if pr['t0'] != 0:
        fehler.append(f"{pr['t0']} Mechanik-Elemente schon auf Stufe 0 sichtbar")
    if pr['t3'] < 3:
        fehler.append(f"auf Stufe 3 nur {pr['t3']} Mechanik-Elemente — zu wenig")
    import datetime as _dt
    _dtjahr = _dt.date.today().year
    # ── Die großen Themen: ein Name nur mit Erklärung ──────────
    # Mandy am 28.10.: „merkur rückläufig venus rückläufig etc …
    # Das sind die themen die es spannend machen."
    #
    # Sie hat recht, und die Grundregel war falsch verstanden:
    # „Inhalt vor Maschinenraum" heißt, nicht mit Gradzahlen
    # anzufangen — nicht, die Namen wegzulassen, unter denen die
    # Leute die Sachen kennen. Dieser Abschnitt darf sie deshalb
    # nennen. Der Preis dafür steht hier: Wer einen Namen nennt,
    # erklärt ihn auf derselben Karte, vor allem anderen, in
    # Alltagssprache. Sonst ist es doch wieder Fachsprache.
    th = pr['th']
    if not th:
        fehler.append('keine einzige Karte unter „Die großen Themen"')
    for c in th:
        nm = c['name'].strip() or '(ohne Namen)'
        if len(c['was']) < 80:
            fehler.append(f'„{nm}" nennt einen Namen, ohne ihn zu erklären')
        if not c['wasVorTut']:
            fehler.append(f'„{nm}": die Erklärung steht hinter der Wirkung')
        # Was es im Leben macht, darf als Absatz oder als Liste der
        # Ecken dastehen, an denen es klemmt — aber eines von beidem
        # muss da sein, und zusammen genug Substanz haben.
        _wirkung = len(c['tut']) + sum(len(f) for f in c['felder'])
        if _wirkung < 120:
            fehler.append(f'„{nm}" sagt nicht, was es im Leben macht')
        if c['tut'].endswith(':') and not c['felder']:
            fehler.append(f'„{nm}" kündigt eine Aufzählung an, die nicht kommt')
        # Ein Rat, etwas zu verschieben, ohne die Grenze dazu wäre
        # Gesundheitsberatung durch die Hintertür (PRODUKT.md 5).
        if c['schnitt'] and not c['schnittGrenze']:
            fehler.append(f'„{nm}" rät etwas aufzuschieben, ohne die Grenze dazu')
        if not c['gut']:
            fehler.append(f'„{nm}" sagt nicht, wofür der Zeitraum taugt')
        if c['techSichtbar']:
            fehler.append(f'„{nm}" zeigt die Mechanik schon auf Stufe 0')
    # Angst verkauft und gehört nicht hierher (PRODUKT.md 5).
    _angst = ('vermeide', 'meide ', 'auf keinen fall', 'bloß nicht', 'gefährlich',
              'warnung', 'achtung!', 'niemals')
    for c in th:
        _t = (c['was'] + ' ' + c['tut']).lower()
        for w in _angst:
            if w in _t:
                fehler.append(f'„{c["name"].strip()}" arbeitet mit Angst: „{w.strip()}"')

    # ── Was dein Bild trifft, und der Zeitstrahl ───────────────
    # Mandy am 29.10.: „Heute ist da angeblich nichts bei mir, aber
    # das wage ich zu bezweifeln."
    #
    # Sie hatte recht. Der Abschnitt, der Treffer prüfte, kannte nur
    # Konjunktionen — Opposition, Quadrat, Trigon und Sextil fielen
    # durch. An dem Tag standen vierzehn Berührungen auf ihrem Bild,
    # darunter zwei unter einem halben Grad. Die Prüfung unten macht
    # genau diese Fehlerklasse unmöglich: Ein Abschnitt, der Treffer
    # zeigt, muss alle fünf Winkel kennen.
    tr = pr['tr']
    if tr['karten'] < 1:
        fehler.append('keine einzige Berührung unter „Was dein Bild gerade trifft"')
    if tr['balken'] != tr['karten']:
        fehler.append('nicht jede Berührung zeigt, wie nah sie dran ist')
    if tr['tempoZeilen'] > 1:
        fehler.append(f"die Tempo-Zeile steht {tr['tempoZeilen']}× — einmal reicht")
    if len(set(tr['titel'])) != len(tr['titel']):
        fehler.append('dieselbe Berührung steht zweimal')
    if len(set(tr['saetze'])) != len(tr['saetze']):
        fehler.append('zwei Berührungen sagen wortwörtlich dasselbe')
    for _s in tr['saetze']:
        if len(_s) < 80:
            fehler.append(f'eine Berührung sagt zu wenig: „{_s[:40]}"')
    # Der eigentliche Fehler vom 29.10.: nur Konjunktionen gezählt.
    _winkel = set()
    for _t in tr['titel'] + tr['strahlNamen']:
        for _w in ('Konjunktion', 'Opposition', 'Quadrat', 'Trigon', 'Sextil',
                   ' auf ', 'gegenüber', 'quer zu', 'Einklang', 'Reichweite'):
            if _w in _t:
                _winkel.add(_w.strip())
    if len(_winkel) < 2:
        fehler.append('die Trefferliste kennt offenbar nur einen Winkel — '
                      f'gefunden: {", ".join(sorted(_winkel)) or "keiner"}')
    # Aufgabe 31: Die Köpfe sind die Karten, von denen jemand einen
    # Screenshot macht. Ein falsch gebeugtes „dein" steht dort in der
    # größten Schrift der Seite.
    bg = pr['bg']
    _punkte = {w: (g, b) for w, (g, b) in bg['punkte'].items()}
    if len(_punkte) < 12:
        fehler.append('die Punkte tragen kein Geschlecht mehr — '
                      f"gefunden: {len(_punkte)}")
    for _wort, (_g, _beugt) in sorted(_punkte.items()):
        if _wort not in _WORTFORMEN:
            fehler.append(f'„{_wort}" ist neu — Geschlecht und Formen '
                          'gehören in _WORTFORMEN')
            continue
        _sg, _sakk, _sdat = _WORTFORMEN[_wort]
        if _g != _sg:
            fehler.append(f'„{_wort}" ist {_sg}, in den Daten steht {_g}')
        for _fall, _soll in (('akk', _sakk), ('dat', _sdat)):
            _ist = _beugt.get(_fall) or _wort
            if _ist != _soll:
                fehler.append(f'„{_wort}" heißt im {_fall.upper()} „{_soll}", '
                              f'in den Daten „{_ist}"')
    if len(bg['formeln']) < 10:
        fehler.append('die Verbindungsformeln tragen keinen Fall mehr — '
                      f"gefunden: {len(bg['formeln'])}")
    for _formel, _fall in sorted(bg['formeln'].items()):
        _soll = _regierter_fall(_formel)
        if _soll is None:
            fehler.append(f'„{_formel}": welchen Fall das verlangt, steht '
                          'nirgends — Verhältniswort in _PRAEPFALL eintragen')
        elif _soll != _fall:
            fehler.append(f'„{_formel}" verlangt {_soll.upper()}, '
                          f'in den Daten steht {_fall.upper()}')
    if not bg['koepfe']:
        fehler.append('keine einzige gebaute Überschrift zum Prüfen gefunden')
    for _k in bg['koepfe']:
        for _reg, _t in (('Stufe 0', _k['s0']), ('Stufe 2', _k['s2'])):
            if not _t:
                fehler.append(f'eine Überschrift hat kein Register {_reg}')
                continue
            _f = _beugung_fehler(_t, bg['formeln'], _punkte)
            if _f:
                fehler.append(f'{_reg}: {_f}')

    if not tr['schnellGetrennt']:
        fehler.append('die schnellen Wanderer stehen nicht getrennt — dann steht '
                      'Pluto auf dem MC neben dem Mond auf Merkur')

    if tr['strahl'] < 3:
        fehler.append(f"nur {tr['strahl']} Einträge im Zeitstrahl")
    if tr['strahlOffen']:
        fehler.append('ein Zeitstrahl-Eintrag ist schon offen — dann ist er keine Liste mehr')
    if not tr['jetztMarke']:
        fehler.append('der Zeitstrahl sagt nicht, wo heute ist')
    if not tr['monate']:
        fehler.append('der Zeitstrahl hat keine Monatsmarken — dann ist es eine Liste')
    if len(set(tr['monate'])) != len(tr['monate']):
        fehler.append('ein Monat steht zweimal im Zeitstrahl')
    for _m in tr['monate']:
        if not re.search(r'\b(19|20)\d\d$', _m):
            fehler.append(f'Monatsmarke ohne Jahreszahl: „{_m}"')
    if not all(t.endswith('.') for t in tr['strahlTage'] if t):
        fehler.append('ein Zeitstrahl-Eintrag hat keinen Tag')
    # Die beiden Rückverweise dürfen mehrfach dastehen — sie sind
    # die Markierung dafür, dass hier absichtlich nichts wiederholt
    # wird. Alles andere nicht.
    _echte = [t for t in tr['strahlTexte']
              if 'Steht oben' not in t and 'Dieselbe Begegnung' not in t]
    if len(set(_echte)) != len(_echte):
        fehler.append('zwei Zeitstrahl-Einträge sagen wortwörtlich dasselbe')
    # Trennbare Verben: „Pluto baut um gerade" statt „baut gerade um".
    for _s in tr['saetze'] + tr['strahlTexte']:
        if re.search(r'\b(um|auf|ein|größer|weicher|unscharf|zur Sprache) gerade\b', _s):
            fehler.append(f'zerbrochenes Verb im gebauten Satz: „{_s[:60]}"')

    # ── Schlaf und Bewegung ────────────────────────────────────
    # Mandy am 28.10.: „mir fiel auf dass ich anhand des Mondes zB
    # besser oder schlechter schlafe … Sowas zB auch mega spannend."
    #
    # Das ist der einzige Abschnitt der Seite, in dem Gemessenes und
    # Überliefertes nebeneinanderstehen. Wenn die beiden Herkünfte
    # verschwimmen, wird aus einer alten Zuordnung eine Studie — und
    # genau das ist die Sorte Behauptung, die PRODUKT.md Abschnitt 5
    # ausschließt. Die Trennung ist deshalb Pflicht, nicht Zierde.
    kp = pr['kp']
    if not kp:
        fehler.append('der Abschnitt „Schlaf und Bewegung" fehlt')
    else:
        if len(kp['schlaf']) < 60:
            fehler.append('„Schlaf und Bewegung" sagt nichts über den Schlaf')
        if len(kp['bewegung']) < 60:
            fehler.append('„Schlaf und Bewegung" sagt nichts über Bewegung')
        if not any('gemessen' in t.lower() for t in kp['herkunft']):
            fehler.append('„Schlaf und Bewegung" sagt nicht, was daran gemessen ist')
        if not any('überliefer' in t.lower() for t in kp['herkunft']):
            fehler.append('„Schlaf und Bewegung" sagt nicht, was daran Überlieferung ist')
        if not kp['selbst']:
            fehler.append('„Schlaf und Bewegung" lädt nicht zum Nachprüfen an sich selbst ein')
        if kp['techSichtbar']:
            fehler.append('„Schlaf und Bewegung" zeigt die Mechanik schon auf Stufe 0')
        # Eine Zahl ohne Quelle ist hier die teuerste Fehlerklasse:
        # Sie macht aus einer Zuordnung einen Befund.
        import re as _re
        _zahlen = _re.findall(r'\b\d+\s*(?:Minuten|Prozent|%)', kp['text'])
        if _zahlen and 'Studie' not in kp['text'] and 'Feldstudie' not in kp['text']:
            fehler.append('Zahlen in „Schlaf und Bewegung" ohne Hinweis auf die Quelle: '
                          + ', '.join(_zahlen[:3]))
        # Kein Trainingsplan. Die Seite schlägt vor, sie verordnet nicht.
        for w in ('Sätze', 'Wiederholungen', 'kcal', 'Kalorien', 'mindestens 30 Minuten'):
            if w in kp['text']:
                fehler.append(f'„Schlaf und Bewegung" verordnet statt vorzuschlagen: „{w}"')

    # ── Die Woche ist eine Woche ───────────────────────────────
    # Bis zum 28.10. war dieser Abschnitt eine Liste aus zehn Tagen.
    # Eine Liste beantwortet „was kommt als Nächstes", nicht „wie ist
    # meine Woche". Diese Prüfungen halten die Form fest, damit sie
    # nicht beim nächsten Eingriff wieder zur Liste wird.
    wo = pr['wo']
    if wo['tage'] != 7:
        fehler.append(f"das Wochenband hat {wo['tage']} Tage statt sieben")
    if wo['heute'] != 1:
        fehler.append(f"{wo['heute']} Tage im Band sind als heute markiert")
    if not wo['heuteErst']:
        fehler.append('das Wochenband fängt nicht bei heute an')
    if wo['punkteOhneGruppe']:
        fehler.append(f"{wo['punkteOhneGruppe']} Tage im Band springen ins Leere")
    if wo['lose']:
        fehler.append(f"{wo['lose']} Termine stehen ohne Tagesüberschrift — "
                      'dann ist es wieder eine Liste')
    if len(wo['form']) < 60:
        fehler.append('die Woche sagt nicht, welche Form sie hat')
    if wo['gruppen'] and not any(k.startswith('Heute') or k[:2] in
                                 ('Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So')
                                 for k in wo['koepfe']):
        fehler.append('eine Tagesüberschrift nennt keinen Wochentag')
    if len(set(wo['koepfe'])) != len(wo['koepfe']):
        fehler.append('derselbe Tag hat zwei Überschriften')
    # Der Ausblick muss in der Reihenfolge stehen, in der er kommt.
    if wo['danach']:
        _tage = [int(m) for m in re.findall(r'am (\d+)\.', wo['danach'])]
        _mon = re.findall(r'am \d+\. (\w+)', wo['danach'])
        # Über den Jahreswechsel kommt Januar nach Dezember: der Monat
        # wird fortlaufend gezählt, ein Umbruch ist erlaubt.
        _lauf, _vor, _plus = [], -1, 0
        for _m, _t in zip(_mon, _tage):
            _i = _MONFOLGE.get(_m, 99)
            if _vor >= 0 and _i < _vor:
                _plus += 12
            _vor = _i
            _lauf.append((_i + _plus, _t))
        if _lauf != sorted(_lauf):
            fehler.append('der Ausblick steht nicht in der Reihenfolge, in der er kommt')

    # Seit dem 18.11. gibt es „Was gerade läuft" nicht mehr: es sagte
    # dasselbe wie „Was dein Bild gerade trifft". Kommt es zurück,
    # steht alles wieder doppelt.
    if pr['lauf']['karten']:
        fehler.append('„Was gerade läuft" steht wieder auf der Seite — das '
                      'doppelt „Was dein Bild gerade trifft"')

    a = pr['auf']
    if not a['da']:
        fehler.append('kein Aufmacher im Kopf')
    if len(a['text']) < 40:
        fehler.append('der Aufmacher sagt nicht, worum es geht')
    # Der Aufmacher darf nicht zweimal ausführlich auf der Seite stehen
    gleich = [t2 for t2 in a['wochentitel'] if t2 == a['titel']]
    if len(gleich) > 1:
        fehler.append('der Aufmacher steht mehrfach in der Terminliste')
    # Und keiner der anderen Titel steht zweimal. Die Zeile darüber fand die
    # Dopplung am 1.11. nur, weil sie zufällig den Aufmacher traf — zwei
    # gleiche Titel weiter unten in der Liste wären durchgegangen. Ein Titel
    # wie „Beruf: der deutlichste Tag“ darf es einmal geben, nicht zweimal.
    from collections import Counter as _Counter
    for _t, _n in _Counter(a['wochentitel']).items():
        if _n > 1 and _t != a['titel']:
            fehler.append(f'Titel steht {_n}× in der Terminliste: ' + repr(_t))
    # Der Aufmacher steht mit in diesem Topf: dass sein Text unten noch
    # einmal auftaucht, ist derselbe Fehler wie zwei gleiche Karten
    # weiter unten — und nicht länger der einzige, der auffällt.
    _dop = _doppelter_volltext(
        list(a['volltexte']) + ([a['text']] if a['titel'] else []))
    if _dop:
        fehler.append('derselbe Text steht zweimal in der Terminliste: '
                      + repr(_dop[:70]))
    # „Heute" muss zum Kalendertag passen, nicht zur Stundendifferenz
    if a['wann'].lower().startswith('heute'):
        if ', ' in a['wann']:
            uhrz = a['wann'].split(', ')[-1].strip()
            try:
                hh, mm = (int(x) for x in uhrz.split(':'))
                if (hh, mm) < (_dt.datetime.now().hour, _dt.datetime.now().minute):
                    fehler.append(f"Aufmacher sagt „heute {uhrz}“, das ist schon vorbei")
            except ValueError:
                pass
    # Fensterangaben: kein nacktes Datum ohne Jahr, keine Mondphase in ferner Zukunft
    for f2 in a['fenster']:
        # Jede Angabe sagt entweder eine Dauer oder einen nahen Tag — nie beides unklar
        if not any(w in f2 for w in ('noch', 'mindestens', 'morgen')):
            fehler.append('Fensterangabe ohne Dauer: ' + repr(f2))
        # Ein genanntes Datum trägt immer die Jahreszahl. Entscheidend ist die
        # Datumsform, nicht das Wort „bis“: „bis morgen“ und „noch drei Tage“
        # sind Dauerangaben und brauchen kein Jahr. Vorher stand hier
        # `'bis ' in f2 and '20' not in f2` — das hat „bis morgen“ gemeldet und
        # damit main an einem Tag rot gemacht, an dem sich kein Commit geändert
        # hatte, nur der Himmel. Siehe REGELN.md 6e.
        if _datum_ohne_jahr(f2):
            fehler.append('Datum ohne Jahreszahl: ' + repr(f2))
        # Jenseits eines Jahres ist ein tagesgenaues Datum falsche Genauigkeit
        import re as _re
        m = _re.search(r'bis \d+\. \w+ (20\d\d)', f2)
        if m and int(m.group(1)) > _dtjahr + 1:
            fehler.append('tagesgenaues Datum weit in der Zukunft: ' + repr(f2))
        if 'bis noch' in f2 or 'noch noch' in f2:
            fehler.append('verdoppeltes Wort in der Fensterangabe: ' + repr(f2))
    if a['fenster'] and not a['erstGross']:
        fehler.append('die Bereichsliste hat kein Gefälle — alle Zeilen gleich groß')
    if not a['stellZu']:
        fehler.append('die Einstellleiste steht offen statt zugeklappt')
    if a['stellOben']:
        fehler.append('die Einstellungen stehen über dem Inhalt')

    w, e = pr['wahl'], pr['einer']
    if w['knoepfe'] != 11:
        fehler.append(f"{w['knoepfe']} statt 11 Knöpfe in der Bereichsauswahl")
    if len(w['tipp']) < 40:
        fehler.append('die Auswahl erklärt sich nicht: ' + repr(w['tipp'][:60]))
    if e['bereiche'] != 1:
        fehler.append(f"ein gewählter Bereich ergibt {e['bereiche']} Zeilen "
                      'im Kurzblick — die Auswahl wirkt hier nicht')
    if e['namen'] != ['Liebe']:
        fehler.append('der Kurzblick zeigt den falschen Bereich: ' + str(e['namen']))
    # Geprüft wird die Aussage, nicht der Wortlaut: Es muss dastehen, dass
    # ausgeblendet wird UND dass dort trotzdem etwas los sein kann.
    _t = e['tipp'].lower()
    if 'ausgeblendet' not in _t or 'gerechnet' not in _t:
        fehler.append('die Startseite blendet Bereiche aus, ohne sichtbar zu sagen, '
                      'dass dort trotzdem etwas los sein kann: ' + repr(e['tipp'][:90]))
    if e['gespeichert'] != ['liebe']:
        fehler.append('die Auswahl liegt nicht in AC_P neben dem Profil: '
                      + str(e['gespeichert']))
    if pr['zurueck'] < 3:
        fehler.append(f"nach \"alle zehn\" nur {pr['zurueck']} Bereiche im Kurzblick")
    print('  Rauchprobe: %d Fakten, %d Wocheneinträge, %d Bereiche, '
          '%d Transitpunkte' % (v['fakten'], v['woche'], v['bereiche'], v['transit']))

print(f'index.html  {ziel.stat().st_size:,} Bytes  →  {ziel}')
for h in hinweise:
    print('  Hinweis: ' + h)
for f in fehler:
    print('  FEHLER: ' + f)
sys.exit(1 if fehler else 0)
