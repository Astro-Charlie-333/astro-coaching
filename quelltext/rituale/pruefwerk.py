#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prüfungen, die mehr als eine Seite angehen — an einer Stelle.

Warum es diese Datei gibt: Dieselbe Fehlerklasse stand bis zum 5.11. in
jedem `bau-*.py` einzeln (AUFGABEN 25, 34, 38, 40 sagen es für vier
weitere). Eine Prüfung, die in sechs Ordnern sechsmal steht, ist in fünf
davon veraltet, sobald sie einmal verschärft wird.

Hier steht die Regel einmal. Wer sie braucht, importiert sie:

    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / 'rituale'))
    import pruefwerk

Jede Regel hier gehorcht `REGELN.md` Abschnitt 6e: Sie prüft die **Form**,
die gemeint ist, und sie wird gegen feste Beispiele gehalten — die
`assert`-Zeilen unter jeder Regel laufen beim Import, also bevor die erste
Seite gebaut wird. Bricht eine Regel, bricht sie dort und nicht an der
Seite des Tages.
"""
import json
import re

# ═══════════════════════════════════════════════════════════════
#  Ein Handgriff verspricht nichts
#
#  `PRODUKT.md` Abschnitt 5: keine Vorhersage, keine Dringlichkeit,
#  die es nicht gibt. Ein Handgriff steht unter „Was du tun kannst"
#  und sagt, was jetzt zu tun ist — nicht, was passiert, wenn man es
#  lässt. Drei Formen verletzen das, und alle drei standen am
#  2026-10-30 wirklich auf der Seite:
#
#   A  ein Preis auf das Nichthandeln
#      „Was du in diesem Fenster nicht fragst, musst du später
#      teurer verhandeln." — erst eine Verneinung der Handlung,
#      dann die Rechnung dafür.
#   B  eine Folge jenseits des Fensters
#      „Die Kraft, die das Festhalten kostet, brauchst du nachher."
#      — eine Zeitverschiebung und eine Behauptung darüber, was dann
#      ist.
#   C  eine Behauptung darüber, was der Handgriff hervorbringt
#      „Was dabei wegbricht, hat nur so ausgesehen, als trüge es."
#      — sagt dem Menschen voraus, was seine Handlung mit sich
#      bringt, und bewertet es gleich mit.
#
#  Was ausdrücklich durchgeht: ein Vergleich mit dem Üblichen
#  („leichter als sonst"), eine Reihenfolge innerhalb des Fensters
#  („zuerst das, dann das") und die Angabe, wofür das Fenster taugt —
#  die steht ohnehin in einem eigenen Feld.
# ═══════════════════════════════════════════════════════════════

# Die Zeit nach dem Fenster. „dann" steht absichtlich nicht dabei:
# das ordnet innerhalb des Fenters und ist keine Verschiebung.
_SPAETER = r'(?:später|nachher|danach|irgendwann|künftig|in Zukunft|am Ende)'

# Eine Behauptung darüber, was dann der Fall ist.
_FOLGT = (r'(?:wird|wirst|werden|brauchst|braucht|musst|muss|soll|sollen|'
          r'zahlst|bezahlst|kostet|hast du|bist du)')

# Ein Preis, auch ohne Zeitwort davor.
_PREIS = re.compile(
    r'teurer|zahlst du|bezahlst du|rächt sich|holt dich .{0,20}\bein\b|'
    # „sonst" als Folge, nicht als Vergleich („leichter als sonst")
    # und nicht als Aufzählung („was sonst noch läuft").
    r'(?<!als )(?<!wie )\bsonst\b(?!\s+noch)|\bandernfalls\b|\bansonsten\b',
    re.I)

# Erst die Handlung verneinen, dann die Rechnung aufmachen.
_NICHTPREIS = re.compile(
    r'\bWas du\b[^,.;]*\bnicht\b[^,.;]*,\s*\w+\s+du\b', re.I)

# Was der Handgriff hervorbringt.
_ERTRAG = re.compile(r'\bWas (?:dabei|daraus|davon|dadurch)\b', re.I)

_ZUKUNFT = re.compile(_SPAETER + r'[^.!?]{0,80}?' + _FOLGT + r'\b|'
                      + _FOLGT + r'\b[^.!?]{0,80}?' + _SPAETER, re.I)


def handgriff_tadel(text):
    """Sagt, warum dieser Handgriff nicht durchgeht — oder None.

    Geprüft wird Satz für Satz, weil eine Zeitverschiebung im ersten
    Satz nichts mit einer Behauptung im dritten zu tun hat.
    """
    if not text:
        return None
    for satz in re.split(r'(?<=[.!?])\s+', text.strip()):
        if not satz:
            continue
        if _NICHTPREIS.search(satz):
            return ('setzt einen Preis darauf, es zu lassen: '
                    f'„{satz[:70]}"')
        if _PREIS.search(satz):
            return f'macht eine Rechnung auf: „{satz[:70]}"'
        if _ZUKUNFT.search(satz):
            return ('behauptet eine Folge nach dem Fenster: '
                    f'„{satz[:70]}"')
        if _ERTRAG.search(satz):
            return ('sagt voraus, was der Handgriff hervorbringt: '
                    f'„{satz[:70]}"')
    return None


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
# Diese Sätze standen wirklich auf der Seite und müssen anschlagen.
for _s in (
    'Fragen. Jetzt. Was du in diesem Fenster nicht fragst, '
    'musst du später teurer verhandeln.',
    'Lass gehen, was ohnehin geht. Die Kraft, die das Festhalten '
    'kostet, brauchst du nachher.',
    'Nimm dir die Sache vor, die du aufschiebst. Was dabei wegbricht, '
    'hat nur so ausgesehen, als trüge es.',
    'Du hast freie Hand und baust in Ruhe, was später tragen soll.',
    'Frag jetzt, sonst wird es schwerer.',
    'Sag es, andernfalls entscheidet jemand anders.',
    'Was du heute nicht klärst, zahlst du am Ende doppelt.',
):
    assert handgriff_tadel(_s), f'müsste anschlagen: {_s}'

# Und diese müssen durchgehen — sonst prüft die Regel das falsche.
for _s in (
    'Lass alles Wichtige von jemandem gegenlesen, der nicht beteiligt '
    'ist. Verträge unterschreibst du in diesen Wochen besser mit dem '
    'Kopf als aus dem Bauch.',
    'Halte dir etwas frei: einen Abend, einen Puffer im Kalender, eine '
    'Entscheidung, die noch offen bleiben darf.',
    'Die Energie in etwas Körperliches stecken, bevor sie in ein '
    'Gespräch gerät. Dann das Gespräch führen.',
    'Das Treffen ansetzen, das Schöne kaufen, den Frieden anbieten. '
    'Kleine Fenster, kleine Dinge.',
    'Zeig dich. Schick die Mail, melde dich, mach den Vorschlag — '
    'man sieht dich diese Tage besser.',
    'Frag nach dem, was du willst. Das geht dieser Tage leichter '
    'als sonst.',
    'Sieh nach, was sonst noch an dir zieht, und nimm dir davon eines.',
    'Das Gespräch führen, das Schreiben schreiben, die Frage stellen, '
    'die du dir schon lange selbst beantwortest.',
):
    assert not handgriff_tadel(_s), \
        f'müsste durchgehen: {_s} → {handgriff_tadel(_s)}'
del _s


# ── Die Handgriffe aus bereich-daten.js ────────────────────────
# Sie stehen dort an einer Stelle: B_WAND[*].tun für die neun
# Wanderer und B_LEER.* für den stillen Bereich. „Heute" und die
# Bereichsseite holen beide genau hier — wer einen Handgriff
# ändert, ändert ihn für alle Seiten auf einmal.
_FELD = re.compile(r"^\s*(tun[A-Za-zÄÖÜäöü]*)\s*:\s*'((?:[^'\\]|\\.)*)'",
                   re.M)


def handgriffe(daten_js):
    """Jeder Handgriff aus bereich-daten.js, als (Ort, Text)."""
    raus = []
    for m in _FELD.finditer(daten_js):
        # Der Ort ist die Zeilennummer plus der Feldname; mehr braucht
        # niemand, um die Stelle zu finden.
        zeile = daten_js.count('\n', 0, m.start()) + 1
        raus.append((f'{m.group(1)} (Zeile {zeile})',
                     m.group(2).replace("\\'", "'")))
    return raus


def pruefe_handgriffe(daten_js, woher='bereich-daten.js'):
    """Alle Handgriffe der Datendatei. Gibt die Fehlerzeilen zurück."""
    fehler = []
    gefunden = handgriffe(daten_js)
    if len(gefunden) < 9:
        fehler.append(f'{woher}: nur {len(gefunden)} Handgriffe gefunden — '
                      'die neun Wanderer und der stille Bereich müssen dabei '
                      'sein, sonst prüft die Regel ins Leere')
    for wo, text in gefunden:
        tadel = handgriff_tadel(text)
        if tadel:
            fehler.append(f'Handgriff {woher} {wo} {tadel}')
    return fehler


def pruefe_gezeichnete_handgriffe(texte, woher='der Seite'):
    """Dasselbe, aber an dem, was wirklich auf der Seite steht.

    Nötig, weil ein Handgriff auch aus einer Anzeige kommen kann, die
    ihren Satz selbst mitbringt — und dann steht er in keiner
    Datendatei. Gemessen am gezeichneten Ergebnis fällt das auf.
    """
    fehler = []
    for text in texte:
        tadel = handgriff_tadel(text)
        if tadel:
            fehler.append(f'Handgriff auf {woher} {tadel}')
    return fehler


# ═══════════════════════════════════════════════════════════════
#  In einer Anzeige steht kein Satz
#
#  `PRODUKT.md` Abschnitt 7: Rechnen, Texte und Anzeige bleiben
#  getrennt, und kein Text wandert in die Anzeige. Ein Satz, der in
#  einer `*-app.js` steht, wandert beim Umzug nach Stufe 3 nicht mit,
#  wird beim nächsten Umbau nebenbei geändert und von keiner Prüfung
#  gesehen. Genau so entstand „liegt auf deinen Ausdruck".
#
#  Bis heute stand diese Regel zweimal: streng in `bau-bereiche.py`
#  für `bereich-app.js`, lose daneben für `wahl-app.js` — und für die
#  zwanzig übrigen Anzeigen gar nicht. Das ist die Fehlerklasse aus
#  `REGELN.md` Abschnitt 6c: Was verlässlich sein soll, gehört an eine
#  Stelle. Hier ist sie.
#
#  Geprüft wird die Form, nicht ein Wort (`REGELN.md` 6e): Jede
#  Zeichenkette wird vom Markup befreit; was dann noch nach Sprache
#  aussieht, ist ein Satz. Nach Sprache sieht es aus, wenn zwei Wörter
#  nebeneinanderstehen oder ein Wort ein Satzzeichen trägt. Technische
#  Zeichenketten — IDs, Klassen, Auswahlausdrücke, Typen — haben kein
#  Leerzeichen, keinen Großbuchstaben und keinen Umlaut; ein deutscher
#  Satz hat immer eines davon.
#
#  Alle drei Anführungsarten werden gelesen. Eine Prüfung, die nur die
#  einfache Anführung sieht, lässt sich mit einem Anführungszeichen
#  umgehen — dann steht derselbe Fehler nur an einer Stelle, an die
#  niemand sieht.
_ENTITAET = {'&middot;': '·', '&mdash;': '—',
             '&ndash;': '–', '&amp;': '&', '&lt;': '<', '&gt;': '>',
             '&quot;': '"', '&nbsp;': ' ', '&hellip;': '…'}
_SATZZEICHEN = '.,:;!?…—·()'
_WORT = r'[A-Za-zÄÖÜäöüß]{2,}(?:-[A-Za-zÄÖÜäöüß0-9]+)*'
# Keine Sprache, sondern eine Anweisung an den Browser. Die Ausnahme
# steht als vollständige Zeichenkette da, nicht als enthaltenes Wort —
# sonst wäre sie ein Schlupfloch.
_DIREKTIVEN = {'use strict', 'use asm'}
# ── Ein Auswahlausdruck ist keine Sprache ──────────────────────
# Der Absatz darüber stimmt für ein einzelnes technisches Wort:
# `#berwahl` trägt kein Leerzeichen und fällt durch. Für eine *Liste*
# von Auswahlausdrücken stimmt er nicht — `#berwahl, .bw-leiste`
# trägt Komma und Leerzeichen und sieht damit aus wie Sprache. Das
# war die letzte Zeichenkette in `wahl-app.js` (Aufgabe 49): keine,
# die in eine Datendatei gehört, sondern eine Anweisung an den
# Browser. Ein Satz lässt sich dorthin nicht verschieben, also muss
# die Regel ihn erkennen, statt die Anzeige sich zu verbiegen.
#
# Erkannt wird die Form, nicht das Komma (REGELN.md 6e): mehrere
# durch Komma getrennte Teile, und **jeder** Teil beginnt mit einem
# Auswahlzeichen (`#`, `.` oder `[`). Daran kommt kein deutscher Satz
# vorbei — „Liebe, Beruf" hat dieselbe Satzform, aber keinen Teil mit
# Auswahlzeichen. Und ein einzelnes `#FCF7EF` bleibt draußen: eine
# Farbe ist kein Auswahlausdruck, sondern Gestaltung in einer
# Anzeige, und die soll gemeldet werden.
#
# Die Zeichen eines Teils dürfen auch unmittelbar aneinanderhängen:
# `.z-zelle[data-z]` ist ein Teil und nicht zwei (Aufgabe 56). Bis
# zum 2026-11-17 verlangte die Regel zwischen zwei Auswahlzeichen ein
# Leerzeichen oder einen Nachkommen-Pfeil — damit war ein Klassenname
# mit angehängter Attributauswahl ein „Satz". Ein deutscher Satz kommt
# auch so nicht durch: jeder Teil muss mit `#`, `.` oder `[` anfangen.
_AUSWAHLZEICHEN = r'(?:[#.][A-Za-z_][A-Za-z0-9_-]*|\[[^\],]+\])'
_AUSWAHLTEIL = re.compile(_AUSWAHLZEICHEN
                          + r'(?:[\s>+~]*' + _AUSWAHLZEICHEN + r')*')


def auswahlliste(s):
    """Ob `s` eine Liste von Auswahlausdrücken ist — zwei oder mehr
    Teile, jeder mit Auswahlzeichen. Nur dann ist das Komma Technik
    und nicht Sprache."""
    teile = [t.strip() for t in s.split(',')]
    return (len(teile) >= 2
            and all(_AUSWAHLTEIL.fullmatch(t) for t in teile))


# ── Eine Medienabfrage ist keine Sprache ───────────────────────
# Dieselbe Klasse wie die Auswahlliste darüber, und derselbe Grund
# (Aufgabe 50): `(prefers-reduced-motion: reduce)` fragt den Browser,
# ob dieser Mensch Bewegung abgestellt hat. Sie steht in `ich-app.js`,
# `karte-app.js` und `haeuser-app.js` — und sie trägt Leerzeichen,
# Doppelpunkt und zwei Wörter, sieht also aus wie Sprache. Verschieben
# lässt sie sich nicht: `matchMedia` verlangt genau diese Zeichenkette,
# und eine Datendatei kennt keinen Browser.
#
# Erkannt wird die Form, nicht das Wort (REGELN.md 6e): jede Bedingung
# geklammert, alles klein, kein Umlaut — und das Merkmal vor dem
# Doppelpunkt aus einem **aufgezählten** Satz. Dass die Merkmale hier
# einzeln stehen und nicht als Muster, ist der Punkt: `(liebe: beruf)`
# hat dieselbe Form und ist Sprache. Wer ein Merkmal braucht, das hier
# fehlt, trägt es ein und sieht dabei, dass er eine Sperre anfasst.
_MEDIENTYP = {'all', 'screen', 'print', 'speech', 'not', 'only'}
_MEDIENMERKMAL = {
    'width', 'min-width', 'max-width',
    'height', 'min-height', 'max-height',
    'orientation', 'aspect-ratio', 'min-aspect-ratio', 'max-aspect-ratio',
    'resolution', 'min-resolution', 'max-resolution',
    'color', 'monochrome', 'hover', 'any-hover', 'pointer', 'any-pointer',
    'display-mode', 'forced-colors', 'scripting', 'update',
    'prefers-color-scheme', 'prefers-contrast',
    'prefers-reduced-motion', 'prefers-reduced-transparency'}
_MEDIENWERT = re.compile(r'[a-z0-9]+(?:[-./][a-z0-9]+)*')
_MEDIENBEDINGUNG = re.compile(r'\(\s*([a-z-]+)\s*(?::\s*([^()]+?)\s*)?\)')


def medienfrage(s):
    """Ob `s` eine Medienabfrage ist. Nur dann sind Doppelpunkt und
    Leerzeichen darin Technik und nicht Sprache."""
    s = s.strip()
    if not s or re.search(r'[A-ZÄÖÜäöüß]', s):
        return False
    teile = [t.strip() for t in re.split(r',|\band\b|\bor\b', s) if t.strip()]
    bedingungen = 0
    for t in teile:
        woerter = t.split()
        if woerter and all(w in _MEDIENTYP for w in woerter):
            continue                      # „screen", „only print"
        m = _MEDIENBEDINGUNG.fullmatch(t)
        if not m or m.group(1) not in _MEDIENMERKMAL:
            return False
        wert = m.group(2)
        if wert is not None and not all(_MEDIENWERT.fullmatch(w)
                                        for w in wert.split()):
            return False
        bedingungen += 1
    return bedingungen > 0


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
for _m in ['(prefers-reduced-motion: reduce)',
           '(prefers-color-scheme: dark)',
           '(max-width: 600px)',
           '(min-resolution: 2dppx)',
           'screen and (min-width: 48em)',
           'only screen and (max-width: 32rem)',
           '(hover: hover) and (pointer: fine)',
           '(orientation: portrait)',
           '(display-mode: standalone)',
           '(min-aspect-ratio: 16/9)']:
    assert medienfrage(_m), f'ist eine Medienabfrage: {_m}'
# Und was dieselbe Form hat, aber Sprache ist. Ohne diese Zeilen wäre
# die Regel ein Loch: eine Klammer und ein Doppelpunkt sind billig.
for _m in ['(liebe: beruf)',
           '(zeit: jetzt)',
           '(Was du tun kannst: jetzt)',
           'Gerade steht nichts in deinen Häusern.',
           'bei jedem Menschen woanders',
           'prefers-reduced-motion: reduce',
           '(prefers-reduced-motion: reduce) und dein Mond',
           'Liebe, Beruf',
           'Zahl, Bereich[Liebe]',
           '']:
    assert not medienfrage(_m), f'ist keine Medienabfrage: {_m}'
del _m
# ── Eine Klassenliste ist keine Sprache ────────────────────────
# Die dritte dieser Art, und derselbe Grund wie bei den beiden
# darüber (Aufgabe 51): `ta.className = 'mb-roh an'` setzt zwei
# Klassen an ein Element. Das war die letzte Zeichenkette in
# `monat-app.js` — keine, die in eine Datendatei gehört, sondern eine
# Anweisung an den Browser. Eine *einzelne* Klasse fällt schon durch
# (`mb-roh` trägt kein Leerzeichen und keinen Großbuchstaben); zwei
# durch ein Leerzeichen getrennte tragen eines und sehen damit aus wie
# Sprache. Verschieben lässt sich so eine Zeichenkette nicht: eine
# Datendatei kennt keine Stilvorlage.
#
# Erkannt wird die Form, nicht das Leerzeichen (REGELN.md 6e), und
# die Teile werden **aufgezählt** wie die Merkmale der Medienabfrage:
# jeder Teil ist entweder mit Bindestrich geschrieben — so benennt
# dieses Projekt seine Klassen (`mb-roh`, `bw-leiste`, `ac-tech`,
# `ist-falsch`) — oder eine der vier bloßen Zustandsklassen, die es
# wirklich gibt. Daran kommt kein deutscher Satz vorbei:
# „alles-oder-nichts denken" hat einen Bindestrich, aber „denken" ist
# weder das eine noch das andere. Wer eine fünfte Zustandsklasse
# braucht, trägt sie ein und sieht dabei, dass er eine Sperre anfasst.
_KLASSE = re.compile(r'[a-z][a-z0-9]*(?:-[a-z0-9]+)+')
_ZUSTANDSKLASSE = {'an', 'auf', 'ist', 'voll'}


def klassenliste(s):
    """Ob `s` eine Liste von CSS-Klassen ist — zwei oder mehr Teile,
    mindestens einer mit Bindestrich, die übrigen aufgezählt. Nur dann
    ist das Leerzeichen darin Technik und nicht Sprache."""
    teile = s.split()
    return (len(teile) >= 2
            and all(_KLASSE.fullmatch(t) or t in _ZUSTANDSKLASSE
                    for t in teile)
            and any('-' in t for t in teile))


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
for _k in ['mb-roh an',
           'mb-leer mb-roh',
           'bw-leiste an',
           'ist-falsch ist-richtig',
           'hz-opts auf',
           'mo-chip mo-klein ist',
           'ac-tech voll']:
    assert klassenliste(_k), f'ist eine Klassenliste: {_k}'
# Und was dieselbe Form hat, aber Sprache ist. Ohne diese Zeilen wäre
# die Regel ein Loch: ein Leerzeichen und ein Bindestrich sind billig.
for _k in ['alles-oder-nichts denken',
           'nicht an-deiner stelle',
           'ohne dein zutun',
           'Was du tun kannst',
           'dein Mond.',
           'Das Muster',
           'Liebe, Beruf',
           'Zahl, Bereich[Liebe]',
           'mb-roh',
           'an',
           'an auf',
           '']:
    assert not klassenliste(_k), f'ist keine Klassenliste: {_k}'
del _k


# Die drei Anführungsarten in einem Durchgang. Die Reihenfolge ist
# gleichgültig: `finditer` läuft von links, und an einer Stelle greift
# nur die Art, die dort wirklich beginnt — ein Apostroph in einer
# doppelt angeführten Zeichenkette wird also mitgelesen und nicht als
# Beginn einer neuen gezählt.
_LITERAL = re.compile(r"'((?:[^'\\\n]|\\.)*)'"
                      r'|"((?:[^"\\\n]|\\.)*)"'
                      r'|`((?:[^`\\]|\\.)*)`')


def nur_code(t):
    """Kommentare und Suchmuster weg — in einem Kommentar darf stehen,
    warum hier kein Satz steht, und /&/g ist kein Text."""
    t = re.sub(r'/\*.*?\*/', ' ', t, flags=re.S)
    t = re.sub(r'(?m)^\s*//.*$', ' ', t)
    return re.sub(r'(?<=[(,])\s*/(?:[^/\\\n]|\\.)*/[gimsuy]*', ' ', t)


def satz_darin(lit):
    """Was von einer Zeichenkette übrig bleibt, wenn man das Markup
    abzieht — oder None, wenn nichts nach Sprache aussieht."""
    if lit.strip() in _DIREKTIVEN:
        return None
    if auswahlliste(lit.strip()):
        return None
    if medienfrage(lit.strip()):
        return None
    if klassenliste(lit.strip()):
        return None
    rest = re.sub(r'</?[a-zA-Z][^>]*>?', ' ', lit)
    for k, v in _ENTITAET.items():
        rest = rest.replace(k, v)
    rest = re.sub(r'&[a-zA-Z]+;|&#\d+;', ' ', rest)
    if (' ' not in rest and not re.search(r'[A-ZÄÖÜ]', rest)
            and not re.search(r'[äöüßÄÖÜ]', rest)):
        return None          # eine technische Zeichenkette
    w = re.findall(_WORT, rest)
    if len(w) >= 2 or (w and re.search('[' + re.escape(_SATZZEICHEN) + ']',
                                       rest)):
        return rest.strip()
    return None


def saetze_in_anzeige(code):
    """Jede Zeichenkette einer Anzeige, die nach Sprache aussieht,
    als (Zeile, Text). Leere Liste heißt: diese Anzeige ist satzfrei."""
    code = nur_code(code)
    raus = []
    for m in _LITERAL.finditer(code):
        lit = m.group(1) or m.group(2) or m.group(3) or ''
        gefunden = satz_darin(lit)
        if gefunden:
            raus.append((code.count('\n', 0, m.start()) + 1, gefunden))
    return raus


def pruefe_anzeige_satzfrei(code, anzeige, daten):
    """Bricht ab, sobald in `anzeige` ein Satz steht. `daten` ist die
    Datei, in die er gehört — die Meldung soll den Weg zeigen."""
    return [f'Satz in {anzeige} statt in {daten} (Zeile {z}): "{t[:70]}"'
            for z, t in saetze_in_anzeige(code)]


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
# Die Eingabe dieser Regel ändert sich mit jeder Anzeige, die
# umzieht. Diese Zeilen laufen beim Import — bricht die Regel, bricht
# sie hier und nicht an der Anzeige des Tages.
for _s in ['Noch kein Profil angelegt.',
           'Hier legst du eins an',
           'Was du tun kannst',
           'dein Mond.',
           'Das Muster',
           'Reading für',
           '. Haus',
           'Liebe, Beruf',
           'Zahl, Bereich[Liebe]',
           '#berwahl, Beruf',
           '#FCF7EF',
           'Jan.']:
    assert satz_darin(_s), f'müsste anschlagen: {_s}'
for _s in ['use strict',
           'nivleiste',
           '#berwahl',
           '#berwahl, .bw-leiste',
           '.bw-leiste, .bw-tipp',
           '#berwahl .bw-knoepfe, .bw-leiste',
           # Klasse und Attributauswahl hängen aneinander (Aufgabe 56)
           '.z-zelle[data-z], .zl[data-z]',
           '.z-k.leer, .z-k[data-z]',
           'ac-tech',
           'data-ab',
           'div',
           'aria-expanded',
           '</span>',
           '<span class="x"></span>',
           '',
           ' ']:
    assert not satz_darin(_s), \
        f'müsste durchgehen: {_s} → {satz_darin(_s)}'
# Und alle drei Anführungsarten werden gelesen, sonst ist die Regel
# mit einem Anführungszeichen abstellbar.
assert len(saetze_in_anzeige(
    "var a='Noch kein Profil angelegt.';\n"
    'var b="Hier legst du eins an";\n'
    'var c=`Was du tun kannst`;\n')) == 3
# Ein Kommentar darf sagen, warum hier kein Satz steht.
assert saetze_in_anzeige("// Hier steht kein Satz, weil er in die Daten gehört.\n"
                         "var a='nivleiste';\n") == []
# Ein Apostroph in einer doppelt angeführten Zeichenkette verschiebt
# die Zählung nicht.
assert len(saetze_in_anzeige('var a="das geht\'s nicht";var b=\'nivleiste\';')) == 1
del _s


# ═══════════════════════════════════════════════════════════════
#  Eine Anzeige schreibt „dein" nicht selbst
#
#  Aufgabe 38: Die Punkte tragen ihr Geschlecht in `bahn-daten.js`,
#  und `B_BEUGE` setzt „dein" im verlangten Fall davor — an einer
#  Stelle. Wo eine Anzeige die Form von Hand hinschreibt, steht
#  „liegt auf deinen Ausdruck" nur noch nicht da, wo es jemand sieht.
#
#  Gezählt wird, was in den Zeichenketten der Anzeige steht, nicht im
#  Code: `ohneDein` ist ein Name und kein Text, `B_DEIN` eine Tabelle.
#  Geprüft wird also die Form „dieses Wort steht in einem Text, den
#  die Anzeige selbst mitbringt".
_DEINFORM = re.compile(r'(?<![A-Za-zÄÖÜäöüß])[Dd]ein(?:e|em|en|er|es)?'
                       r'(?![A-Za-zÄÖÜäöüß])')


def deins_in_anzeige(code):
    """Jedes von Hand geschriebene „dein" in den Zeichenketten einer
    Anzeige, als (Zeile, Wort)."""
    code = nur_code(code)
    raus = []
    for m in _LITERAL.finditer(code):
        lit = m.group(1) or m.group(2) or m.group(3) or ''
        zeile = code.count('\n', 0, m.start()) + 1
        raus += [(zeile, d.group(0)) for d in _DEINFORM.finditer(lit)]
    return raus


def pruefe_anzeige_ohne_dein(code, anzeige):
    """Bricht ab, sobald `anzeige` „dein" selbst hinschreibt."""
    return [f'„{w}" von Hand in {anzeige} (Zeile {z}) — die Form gehört '
            'an die eine Stelle, die das Geschlecht des Punktes kennt '
            '(B_BEUGE in bahn-daten.js)'
            for z, w in deins_in_anzeige(code)]


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
assert [w for _, w in deins_in_anzeige("var a='auf deinen Mond';")] == ['deinen']
assert deins_in_anzeige("var ohneDein = 1; var B_DEIN = {};") == []
assert deins_in_anzeige("var a='deinstalliert';") == []
assert deins_in_anzeige("// auf deinen Mond\nvar a='nivleiste';") == []
assert [w for _, w in deins_in_anzeige('var a="deine Venus";')] == ['deine']
# Alle drei Anführungsarten, sonst ist auch diese Regel mit einem
# Anführungszeichen abstellbar — die Satzregel darüber hat dieses
# Beispiel seit dem 7.11., hier fehlte es bis zum 2026-11-11.
assert [w for _, w in deins_in_anzeige('var a=`deinem Mond`;')] == ['deinem']
assert len(deins_in_anzeige("var a='dein';\nvar b=\"deine\";\nvar c=`deinen`;\n")) == 3


# ═══════════════════════════════════════════════════════════════
#  Jede Lücke einer Vorlage wird auch gefüllt
#
#  Sobald die Sätze einer Seite als Vorlagen in der Datendatei
#  stehen, entsteht eine neue Fehlerklasse: `{bereich}` wird nur
#  ersetzt, wo es auch eingesetzt wird. Eine Lücke, die niemand
#  füllt, steht in geschweiften Klammern auf der Seite — und die
#  Rauchprobe findet sie nur an der Stelle, die heute gerendert
#  wird (REGELN.md 6e).
#
#  Die Regel stand seit dem 2026-11-14 in `bau-zeit.py` und seit dem
#  2026-11-15 in `bau-karte.py`, in zwei verschiedenen Fassungen: die
#  eine las den Quelltext mitsamt Kommentaren und kannte nur
#  Schlüssel, die andere zog die Kommentare ab und zählte auch die
#  Lücke mit, die eine Anzeige selbst ersetzt. Mit `bau-mond.py` wäre
#  am 2026-11-16 eine dritte dazugekommen, deshalb steht sie jetzt
#  hier (Aufgabe 80, REGELN.md 5): Eine Regel in drei bau-*.py ist
#  nach der ersten Verschärfung in zwei von drei veraltet.
#
#  Was dieser Fassung fehlt, steht in Aufgabe 69: Sie sammelt alle
#  Schlüssel einer Anzeige in einen Topf und lässt deshalb eine Lücke
#  durch, die ein anderer Abschnitt zufällig gleich benennt. Jede
#  Seite, die sie aufruft, prüft zusätzlich im Ergebnis, dass keine
#  geschweifte Klammer auf der Seite steht.
#
#  Gefüllt heißt zweierlei: als Schlüssel in einem Füll-Aufruf
#  (`bereich:`) oder als Lücke, die die Anzeige selbst ersetzt
#  (`replace('{B}', …)`). Beides zählt, und zwar nur beides —
#  sonst wäre die Regel über ein beliebiges Vorkommen abstellbar.
_LUECKE = re.compile(r'\{([a-zA-Z][a-zA-Z0-9]*)\}')


def luecken_ohne_fueller(daten_quell, app_quell):
    """Welche Lücke aus den Vorlagen niemand füllt. Kommentare zählen
    nicht mit: dort darf stehen, wie eine Lücke aussieht."""
    offen = set(_LUECKE.findall(nur_code(daten_quell)))
    gefuellt = set(re.findall(r'\b([a-zA-Z][a-zA-Z0-9]*)\s*:', app_quell))
    gefuellt |= set(re.findall(r"""replace\(\s*['"]\{([a-zA-Z][a-zA-Z0-9]*)\}""",
                               app_quell))
    return sorted(offen - gefuellt)


def pruefe_vorlagenluecken(daten_quell, app_quell, daten):
    """Bricht ab, sobald eine Vorlage eine Lücke trägt, die in der
    Anzeige nicht gefüllt wird."""
    ohne = luecken_ohne_fueller(daten_quell, app_quell)
    if not ohne:
        return []
    return ['Vorlagenlücke in %s, die niemand füllt: %s'
            % (daten, ', '.join('{%s}' % x for x in ohne))]


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
assert luecken_ohne_fueller("a:'{herr} im {herrhaus}. Haus'",
                            'kFuell(K_T.a,{herr:x,herrhaus:y})') == []
assert luecken_ohne_fueller("a:'{herr} im {herrhaus}. Haus'",
                            'kFuell(K_T.a,{herr:x})') == ['herrhaus']
assert luecken_ohne_fueller("t:'Du gehst {B} direkt an'",
                            "K_ZEICHEN[z].t.replace('{B}', K_BEREICH[h-1])") == []
assert luecken_ohne_fueller("t:'Du gehst {B} direkt an'", 'var B=1;') == ['B']
assert luecken_ohne_fueller("a:'ohne Luecke'", '') == []
# Eine Lücke, die in einem Kommentar erklärt wird, ist keine Vorlage.
assert luecken_ohne_fueller('/* Die Lücken heißen {so}. */\n', '') == []
assert pruefe_vorlagenluecken("a:'{herr}'", '', 'x-daten.js') == [
    'Vorlagenlücke in x-daten.js, die niemand füllt: {herr}']
assert pruefe_vorlagenluecken("a:'{herr}'", 'moFuell(T.a,{herr:x})', 'x-daten.js') == []


# ═══════════════════════════════════════════════════════════════
#  Eine Anzeige baut keinen eigenen Füller
#
#  Aufgabe 94, gefunden beim Erledigen von Aufgabe 60 am
#  2026-11-21. Die Funktion, die `{so}` durch einen Wert ersetzt,
#  stand in siebzehn Anzeigen einzeln — und in drei Fassungen, die
#  sich bei genau einem Fall unterschieden: Was passiert, wenn der
#  Wert fehlt? Dreizehn machten aus `undefined` ein '', drei ein
#  'undefined' auf der Seite, eine brach ab. Nur die letzte war
#  richtig, und sie war es erst seit einem Tag.
#
#  Die Funktion steht jetzt an einer Stelle (`kern/fuellen.js`,
#  `AC_FUELL`). Diese Regel hält das: Sie sucht nicht nach einem
#  Namen — der ist frei wählbar und die Regel damit abstellbar —,
#  sondern nach der **Form**, in der sich ein Füller überhaupt
#  bauen lässt (REGELN.md 6e). Eine Lücke entsteht nur auf zwei
#  Arten, und beide brauchen den Schlüssel als Veränderliche:
#
#   A  aus dem Schlüssel zusammengesetzt:  '{' + k + '}'
#   B  als Suchmuster mit Fanggruppe:      /\{([a-zA-Z]+)\}/g
#
#  Was ausdrücklich durchgeht: ein Aufruf von `AC_FUELL`, und ein
#  Suchmuster auf eine **feste** Lücke — `/\{A\}s/g` in
#  beziehung-app.js setzt zwei Namen samt deutscher Besitzform ein
#  und ist kein Füller über Schlüssel, sondern eine eigene Sache.
# ═══════════════════════════════════════════════════════════════

# A: eine Lücke, deren Name erst beim Laufen entsteht.
_FUELL_GEBAUT = re.compile(r"""['"]\{['"]\s*\+""")

# B: ein Suchmuster, das den Namen der Lücke fängt. Ohne Fanggruppe
#    ist es eine feste Lücke und keine über Schlüssel.
_FUELL_MUSTER = re.compile(r'/\\\{\s*\([^)\n]*\)\s*\\\}')


def _ohne_kommentar(t):
    """Nur die Kommentare weg. `nur_code` zieht auch Suchmuster ab —
    und genau die sind hier das Gesuchte."""
    t = re.sub(r'/\*.*?\*/', ' ', t, flags=re.S)
    return re.sub(r'(?m)^\s*//.*$', ' ', t)


def eigene_fueller(code):
    """Jede Stelle, an der eine Anzeige selbst eine Lücke aus einem
    Schlüssel baut, als (Zeile, Art)."""
    t = _ohne_kommentar(code)
    raus = [(t.count('\n', 0, m.start()) + 1, 'zusammengesetzt')
            for m in _FUELL_GEBAUT.finditer(t)]
    raus += [(t.count('\n', 0, m.start()) + 1, 'als Suchmuster')
             for m in _FUELL_MUSTER.finditer(t)]
    return sorted(raus)


def pruefe_fueller(code, anzeige):
    """Bricht ab, sobald `anzeige` sich einen eigenen Füller baut."""
    return [f'eigener Füller in {anzeige} (Zeile {z}, {art}) — eine '
            'Lücke füllt AC_FUELL aus kern/fuellen.js, die eine '
            'Stelle, an der ein fehlender Wert abbricht statt zu '
            'verschwinden (Aufgabe 94)'
            for z, art in eigene_fueller(code)]


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
# Die beiden Arten, die es wirklich gab.
assert [a for _, a in eigene_fueller(
    "s=s.split('{'+k+'}').join(String(werte[k]));")] == ['zusammengesetzt']
assert [a for _, a in eigene_fueller(
    's = s.split("{" + k + "}").join(m[k]);')] == ['zusammengesetzt']
assert [a for _, a in eigene_fueller(
    r"String(v).replace(/\{([a-zA-Z]+)\}/g, function(_, k){ return w[k]; })"
)] == ['als Suchmuster']
assert [a for _, a in eigene_fueller(
    r"String(v).replace(/\{([a-zA-Z0-9]+)\}/g, f)")] == ['als Suchmuster']
# Der Aufruf der einen Stelle ist kein eigener Füller.
assert eigene_fueller("var t = AC_FUELL(T.a, {name:n, haus:h});") == []
assert eigene_fueller("return mbEsc(AC_FUELL(vorlage, werte));") == []
# Eine feste Lücke ohne Fanggruppe bleibt erlaubt: beziehung-app.js
# setzt zwei Namen mit deutscher Besitzform ein.
assert eigene_fueller(r"x.replace(/\{A\}s/g, esc(bes(A)))") == []
assert eigene_fueller(r"x.replace(/\{B\}/g, esc(B))") == []
# Eine geschweifte Klammer im Text ist keine Form.
assert eigene_fueller("var a='Die Lücken heißen {so}.';") == []
# Ein Kommentar darf die Form zeigen, die hier nicht stehen darf.
assert eigene_fueller("/* nicht: '{' + k + '}' */\nvar a=1;") == []
assert eigene_fueller("// auch nicht: '{'+k+'}'\nvar a=1;") == []
# Beide Arten in einer Datei werden beide gemeldet, nach Zeile.
assert [z for z, _ in eigene_fueller(
    "a('{'+k+'}');\n" + r"b(/\{([a-z]+)\}/g);" + "\n")] == [1, 2]
assert pruefe_fueller("s.split('{'+k+'}')", 'x-app.js')[0].startswith(
    'eigener Füller in x-app.js (Zeile 1, zusammengesetzt)')
assert pruefe_fueller('AC_FUELL(a,b)', 'x-app.js') == []


# Wer AC_FUELL aufruft, muss es auch mitbringen. Beim Umzug am
# 2026-11-22 ist das einmal passiert: Die Rechenprüfung der Bereiche
# lud tief-bauer.js ohne fuellen.js und brach mit „AC_FUELL is not
# defined" ab. Dort hat es der Bau gefunden, weil diese Rechnung
# wirklich lief — eine Anzeige, deren Zweig heute nicht gerendert
# wird, käme damit durch (REGELN.md 6e).
# Alle drei Stellen aus `kern/fuellen.js`, nicht nur die erste. Bis
# zum 2026-11-27 fragte diese Regel allein nach `AC_FUELL` — und
# hätte eine Seite durchgelassen, die `AC_KOMMA` ruft, ohne es zu
# haben. Dieselbe Fehlerklasse wie REGELN.md 6f: Die Sperre saß am
# ersten Namen und nicht an der Datei, um die es geht.
DIE_STELLEN = ('AC_FUELL', 'AC_KOMMA', 'AC_GROSS')


def ruft_ohne_stelle(seite):
    """Welche Stelle aus kern/fuellen.js hier gerufen wird, ohne dass
    sie auf der Seite steht. Leere Liste heißt: alles da."""
    return [n for n in DIE_STELLEN
            if n + '(' in seite and 'function ' + n + '(' not in seite]


assert ruft_ohne_stelle('var t = AC_FUELL(T.a, {n:1});') == ['AC_FUELL']
assert ruft_ohne_stelle('var t = AC_KOMMA(2.5, 1);') == ['AC_KOMMA']
assert ruft_ohne_stelle('var t = AC_GROSS(s);') == ['AC_GROSS']
assert not ruft_ohne_stelle('function AC_FUELL(form, werte){}\n'
                            'var t = AC_FUELL(T.a, {n:1});')
assert not ruft_ohne_stelle('<p>eine Seite ohne Lücken</p>')
# Der Name allein ist kein Aufruf — so steht er in einem Kommentar
# und in dieser Meldung.
assert not ruft_ohne_stelle('/* gefüllt wird mit AC_FUELL */')


# ═══════════════════════════════════════════════════════════════
#  Ein Artikel verlangt die Form, die die Tabelle vorgibt
#
#  Am 2026-11-24 war `main` rot, ohne dass sich ein Commit geändert
#  hatte — dieselbe Klasse wie REGELN.md 6e, zum zweiten Mal. Die
#  Meldung von `bau-zauber.py`:
#
#      FEHLER: ohne Profil: „des Mond" steht auf der Seite
#      FEHLER: ohne Profil: „der Mond" steht auf der Seite
#
#  Auf der Seite stand „Heute ist Montag, der Tag des Mondes" — also
#  genau die Form aus der Tabelle — und daneben „Der Mond läuft
#  gerade leer", ein richtiger deutscher Satz. Geprüft wurde aber:
#  *steht die Zeichenkette „des " + Name irgendwo im Text?* „des
#  Mondes" enthält „des Mond", und „der Mond" ist ein Nominativ, den
#  keine Vorlage zusammengeklebt hat. Die Regel ging seit dem
#  2026-11-19 durch, weil der Tagesherrscher an keinem Bautag Mond
#  hieß; sie schlug an dem Tag zu, an dem er es war.
#
#  Gemeint war: *hinter einem Artikel steht der rohe Name, obwohl die
#  Tabelle eine andere Form vorgibt.* Daraus zwei Formen, die die
#  Regel einhalten muss (REGELN.md 6e, Punkt 1):
#
#    · Der Name ist ein eigenes Wort. „des Mondes" ist nicht
#      „des Mond".
#    · Geprüft wird der Artikel, in dem die Beugung wirklich sitzt:
#      der Genitiv. „der Mond", „den Mond", „dem Mond" sind Fälle,
#      die ein Satz richtig braucht — kein zusammengeklebtes Wort.
#
#  Und die Entscheidung steht hier und nicht im Browser: Der
#  Rauchlauf berichtet, was auf der Seite steht; was daran falsch
#  ist, entscheidet diese Funktion — darunter die festen Beispiele.
_GEN_ARTIKEL = 'des'


def roh_hinter_artikel(text, roh, *tabelle):
    """Die Formen, in denen `roh` hinter dem Genitivartikel als
    eigenes Wort steht, obwohl keine Tabellenform so lautet."""
    if not roh or not text:
        return []
    falsch = _GEN_ARTIKEL + ' ' + roh
    if falsch in tabelle:
        return []
    treffer = re.search(r'(?<![A-Za-zÄÖÜäöüß])' + _GEN_ARTIKEL + r' '
                        + re.escape(roh) + r'(?![A-Za-zÄÖÜäöüß])', text)
    return [falsch] if treffer else []


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
# Der Fall vom 2026-11-24: die Tabellenform steht da, die Regel
# schweigt.
assert roh_hinter_artikel('Heute ist Montag, der Tag des Mondes — das '
                          'färbt alle 24 Stunden.', 'Mond',
                          'des Mondes', 'des Jupiter') == []
# Und der Nominativ im Nebensatz ist keine gebaute Form.
assert roh_hinter_artikel('Der Mond läuft gerade leer. Vorbei ist es '
                          '12:14 Uhr, dann tritt der Mond in Zwillinge.',
                          'Mond', 'des Mondes') == []
assert roh_hinter_artikel('Sie berührt den Mond nicht mehr.', 'Mond',
                          'des Mondes') == []
# Der Fehler, um den es geht: der rohe Name hinter dem Genitiv.
assert roh_hinter_artikel('Heute ist Montag, der Tag des Mond.', 'Mond',
                          'des Mondes') == ['des Mond']
assert roh_hinter_artikel('Heute ist Sonntag, der Tag des Sonne.', 'Sonne',
                          'der Sonne') == ['des Sonne']
# Wo die Tabelle selbst „des " + Name sagt, ist die Form richtig.
assert roh_hinter_artikel('Stunde des Merkur', 'Merkur', 'des Merkur') == []
# Ein Name, der in einem längeren Wort steckt, ist nicht dieser Name.
assert roh_hinter_artikel('die Bahn des Marsmondes', 'Mars',
                          'des Mars') == []
assert roh_hinter_artikel('', 'Mond', 'des Mondes') == []
assert roh_hinter_artikel('der Tag des Mondes', '', 'des Mondes') == []


# ═══════════════════════════════════════════════════════════════
#  Eine Rauchprobe fragt die Seite nach ihrem Ort
#
#  Am 2026-12-01 war `main` rot, ohne dass sich ein Commit geändert
#  hatte — und eine halbe Stunde später war sie von selbst wieder
#  grün. Die Meldung:
#
#      FEHLER: mit Profil: der Stundenherrscher steht nicht im
#              Genitiv aus der Tabelle
#
#  Die Rauchprobe in `bau-zauber.py` las den Text der Seite und
#  rechnete die Planetenstunde daneben selbst nach:
#
#      AC_HIMMEL.planetenStunde(jd, 52.52, 13.405)   /* Berlin */
#
#  Das Probeprofil wohnt aber in Hamburg (`wlat`/`wlon`), und die
#  Seite rechnet über `ort()` mit dem Wohnort. Zwei Orte, zwei
#  Rechnungen: Die Planetenstunde hängt an Sonnenauf- und
#  -untergang, und die liegen in Hamburg rund eine Viertelstunde
#  anders. Nachgezählt über einen ganzen Tag, Minute für Minute:
#  **an 330 von 1440 Minuten** nennen Berlin und Hamburg einen
#  anderen Stundenherrscher, an 19 einen anderen Tagesherrscher.
#  Die Prüfung hatte also an fast einem Viertel des Tages unrecht
#  und ging nur durch, weil der Bau meist in den anderen drei
#  Vierteln lief.
#
#  Das ist nicht der Genitiv-Fehler, den sie melden wollte, sondern
#  dieselbe Klasse wie `_datum_ohne_jahr` (REGELN.md 6e): eine
#  Prüfung, deren Eingabe sich mit der Uhr ändert. Nur sitzt der
#  Fehler hier eine Stufe tiefer — **die Prüfung führte eine zweite
#  Kopie einer Eingabe, die die Seite schon hat.** Eine Kopie
#  driftet; welche von beiden recht hat, sagt kein Lauf.
#
#  Daraus die Regel:
#
#  > Wer in einer Rauchprobe nachrechnet, was die Seite gezeichnet
#  > hat, nimmt die Eingaben **von der Seite** — nicht aus zweiter
#  > Hand. Der Ort kommt aus `ort()`, nicht aus zwei Zahlen.
#
#  Geprüft wird die Form und kein Wort (REGELN.md 6e, Punkt 1): ein
#  Aufruf einer ortsabhängigen Engine-Rechnung, dessen letzte zwei
#  Argumente Zahlen sind. Die Koordinaten **im Probeprofil** bleiben
#  erlaubt und müssen es bleiben — ein Profil ohne Ort gibt es nicht.
#  Verboten ist nur die zweite Rechnung daneben.
#
#  Ortsabhängig ist, was in `rituale/himmel.js` `(jd, lat, lon)`
#  nimmt. Kommt dort eine Rechnung dazu, gehört sie in diese Liste.
ORTSRECHNUNGEN = ('sonnenZeiten', 'planetenStunde', 'stundenTabelle')

_ORT_RUF = re.compile(r'\b(?:AC_HIMMEL\s*\.\s*)?('
                      + '|'.join(ORTSRECHNUNGEN) + r')\s*\(')
_ORT_ZAHL = re.compile(r'^-?\d+(?:[.,]\d+)?$')


def _argumente(code, ab):
    """Die Argumente eines Aufrufs, der bei `ab` mit „(" anfängt, auf
    oberster Ebene an den Kommas getrennt — oder None, wenn die
    Klammer nicht aufgeht."""
    tiefe, teil, args = 0, [], []
    for i in range(ab, len(code)):
        z = code[i]
        if z in '([{':
            tiefe += 1
            if tiefe == 1:
                continue
        elif z in ')]}':
            tiefe -= 1
            if tiefe == 0:
                args.append(''.join(teil))
                return args
        elif z == ',' and tiefe == 1:
            args.append(''.join(teil))
            teil = []
            continue
        if tiefe >= 1:
            teil.append(z)
    return None


def ort_aus_zweiter_hand(code):
    """Jede ortsabhängige Rechnung, die ihren Ort als zwei Zahlen
    mitbekommt, als (Zeile, Fund). Python-Kommentare und
    JS-Kommentare zählen nicht mit: dort darf die Regel erklärt
    werden."""
    code = nur_code(re.sub(r'(?m)^[ \t]*#.*$', ' ', code))
    fund = []
    for m in _ORT_RUF.finditer(code):
        args = _argumente(code, m.end() - 1)
        if not args or len(args) < 3:
            continue
        if all(_ORT_ZAHL.match(a.strip()) for a in args[-2:]):
            fund.append((code.count('\n', 0, m.start()) + 1,
                         m.group(1) + '(…, ' + ', '.join(
                             a.strip() for a in args[-2:]) + ')'))
    return fund


def pruefe_ort_aus_zweiter_hand(code, datei):
    """Bricht ab, sobald `datei` eine ortsabhängige Rechnung mit
    festen Koordinaten ruft."""
    return [f'fester Ort in {datei} (Zeile {z}): „{f}" — eine '
            'Rauchprobe nimmt den Ort von der Seite (ort()) und '
            'rechnet ihn nicht aus zweiter Hand nach; sonst driften '
            'Seite und Prüfung auseinander (REGELN.md 6e)'
            for z, f in ort_aus_zweiter_hand(code)]


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
# Was anschlagen muss — der Fall vom 2026-12-01 in seinen
# Schreibweisen, auch mit einer Klammer im ersten Argument.
for _c in ["AC_HIMMEL.planetenStunde(Date.now()/86400000+2440587.5,52.52,13.405)",
           "AC_HIMMEL.planetenStunde(jd, 52.52, 13.405)",
           "planetenStunde(jd,52.52,13.405)",
           "AC_HIMMEL.sonnenZeiten(jd, 53.55, 9.99)",
           "AC_HIMMEL.stundenTabelle(jetztJD(), -33.87, 151.21)",
           "const st = AC_HIMMEL . planetenStunde ( jd , 52.52 , 13.405 ) ;"]:
    assert ort_aus_zweiter_hand(_c), f'müsste anschlagen: {_c}'
# Was durchgehen muss. Der Ort von der Seite ist der richtige Weg,
# und die Koordinaten im Probeprofil sind keine zweite Rechnung.
for _c in ["AC_HIMMEL.planetenStunde(jd, O.lat, O.lon)",
           "AC_HIMMEL.planetenStunde(jd, ort().lat, ort().lon)",
           "const o=ort(); AC_HIMMEL.sonnenZeiten(jd,o.lat,o.lon)",
           "{id:'p1',y:1994,lat:52.52,lon:13.405,wlat:53.55,wlon:9.99}",
           "AC_HIMMEL.ohneLauf(jd)",
           "lon('Mond', jd)",
           "   # AC_HIMMEL.planetenStunde(jd, 52.52, 13.405) stand hier",
           "/* planetenStunde(jd,52.52,13.405) bis zum 2026-12-01 */",
           "AC_HIMMEL.planetenStunde(jd)",
           ""]:
    assert not ort_aus_zweiter_hand(_c), \
        f'müsste durchgehen: {_c} → {ort_aus_zweiter_hand(_c)}'
# Und die Meldung nennt den Weg, der statt dessen gilt.
assert 'ort()' in pruefe_ort_aus_zweiter_hand(
    "AC_HIMMEL.planetenStunde(jd, 52.52, 13.405)", 'bau-x.py')[0]
del _c


# ═══════════════════════════════════════════════════════════════
#  Zwei Optionen eines Reglers heißen nicht gleich
#
#  Gefunden am 2026-11-25 auf `ereignisse-lesen.html`. Der Regler
#  für die Lautstärke bot auf Stufe 0 sechs Rungen an, und zwei
#  davon lasen „Volltreffer":
#
#      ORBWERTE = [0.2, 0.5, 1.0, 2.0, 3.0, 4.5]
#      laut(0,2) → Volltreffer   laut(0,5) → Volltreffer
#
#  Der **Wert** einer Option ist der Orbis, die **Beschriftung**
#  hängt an der Lautstärkeklasse — und zwei Werte fallen in
#  dieselbe Klasse. Das ist genau die Fehlerklasse aus REGELN.md
#  6f: Die Sperre saß am Wert, der Text hängt am Schlüssel
#  daneben. Wer die zweite Rung wählt, bedient einen Regler, der
#  nichts sagt; und der Superlativ „Volltreffer" gilt zweimal,
#  also keinmal.
#
#  Geprüft wird am gezeichneten Ergebnis, nicht an den Daten: ob
#  zwei Werte in einer Klasse landen, entscheidet die Rechnung,
#  und sichtbar wird es erst in der Liste.
def doppelte_beschriftung(regler):
    """`regler` ist eine Liste von (Name, [Beschriftungen]) — eine
    Meldung je Regler, in dem eine Beschriftung zweimal steht."""
    raus = []
    for name, texte in regler:
        sauber = [t.strip() for t in texte]
        doppelt = sorted({t for t in sauber
                          if t and sauber.count(t) > 1})
        if doppelt:
            raus.append(
                f'der Regler „{name}" bietet {", ".join(doppelt)} '
                'zweimal an — zwei Rungen mit demselben Namen sind '
                'eine Wahl ohne Unterschied (REGELN.md 6f)')
    return raus


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
# Der Fall vom 2026-11-25.
assert len(doppelte_beschriftung(
    [('egor', ['Volltreffer', 'Volltreffer', 'sehr eng', 'eng'])])) == 1
assert 'Volltreffer' in doppelte_beschriftung(
    [('egor', ['Volltreffer', 'Volltreffer'])])[0]
# Was durchgehen muss.
assert doppelte_beschriftung([('egor', ['Volltreffer', 'sehr eng'])]) == []
assert doppelte_beschriftung([('egpl', [])]) == []
assert doppelte_beschriftung([]) == []
# Führende Leerzeichen machen aus zwei gleichen Namen keine zwei.
assert len(doppelte_beschriftung(
    [('x', ['Volltreffer', ' Volltreffer '])])) == 1
# Eine leere Beschriftung ist keine Dopplung, sondern ein
# Platzhalter („bitte wählen") — davon gibt es je Regler einen.
assert doppelte_beschriftung([('x', ['', '', 'eng'])]) == []
# Jeder Regler wird einzeln gezählt: derselbe Name in zwei
# verschiedenen Reglern ist kein Fehler.
assert doppelte_beschriftung([('a', ['eng']), ('b', ['eng'])]) == []
# Und mehr als eine Dopplung in einem Regler wird in einer
# Meldung genannt, alphabetisch.
assert doppelte_beschriftung(
    [('x', ['a', 'a', 'b', 'b'])]) == [
    'der Regler „x" bietet a, b zweimal an — zwei Rungen mit '
    'demselben Namen sind eine Wahl ohne Unterschied (REGELN.md 6f)']


# ═══════════════════════════════════════════════════════════════
#  Jeder Regler wird an einer Stelle abgelesen (Aufgabe 98)
#
#  `doppelte_beschriftung` darüber beurteilt eine Liste von
#  Beschriftungen. Woher die Liste kommt, stand bis zum 2026-11-30
#  in `bau-ereignis.py` — und damit in der einen Datei, die die
#  Regel überhaupt rief. Elf ausgelieferte Seiten haben einen
#  Regler; hätte jede ihre eigene Ablesung bekommen, wäre die Lage
#  von `pruefe_handgriffe` vor dem 5.11. zum vierten Mal
#  entstanden: eine Sache in elf Fassungen, zehn davon veraltet,
#  sobald eine klüger wird (`REGELN.md` Abschnitt 5).
#
#  Drei Dinge gehören zur Ablesung, und jedes davon ist schon
#  einmal schiefgegangen:
#
#  1 · **Auf jeder Stufe.** Die Beschriftungen wechseln mit dem
#      Wissensstand — auf Stufe 0 steht nur die Klasse, ab Stufe 1
#      der Grad davor. Eine Ablesung auf einer Stufe sagt über die
#      anderen vier nichts.
#  2 · **Am gezeichneten Ergebnis.** Ob zwei Werte in dieselbe
#      Klasse fallen, entscheidet die Rechnung; im Quelltext steht
#      es nicht (`REGELN.md` 6f).
#  3 · **Mit einer Kennung, die den Regler benennt.** Auf
#      `herrscher.html` und `spannungskarte.html` tragen die
#      meisten Regler kein `id`. „(ohne Kennung)" vierzehnmal
#      nennt den Fehler, aber nicht die Stelle — deshalb steht
#      hilfsweise die Position dahinter.
REGLER_ABLESEN = r"""
/* Liest jeden Regler der Seite auf jeder Wissensstufe ab.
   Beurteilt wird das in Python (pruefwerk.regler_tadel) — hier
   wird nur abgelesen, was dasteht. Steht an einer Stelle:
   rituale/pruefwerk.py, REGLER_ABLESEN. */
async function acReglerTafel(pg){
  const tafel = {};
  for(const n of [0,1,2,3,4]){
    await pg.evaluate(s=>{ if(window.AC_NIV) AC_NIV.setzen(s); }, n);
    await pg.waitForTimeout(320);
    tafel[n] = await pg.evaluate(()=>[...document.querySelectorAll('select')]
      .map((s,i)=>[s.id || s.name || ('Regler ' + (i+1)),
                   [...s.options].map(o=>o.textContent)]));
  }
  return tafel;
}
"""


def regler_tadel(tafel, wo='', erwartet=None):
    """Hält eine abgelesene Tafel gegen `doppelte_beschriftung`.

    `tafel` ist, was `acReglerTafel` liefert: {Stufe: [(Name,
    [Beschriftungen])]}. Aus JSON kommen die Stufen als Zeichen —
    beides geht. `erwartet` ist die Zahl der Regler, die auf jeder
    Stufe dastehen muss; `None` heißt: mindestens einer.

    Dass die Tafel leer sein kann, ist der wichtigere Teil dieser
    Regel. Ohne Profil zeichnet `briefing.html` seinen Regler gar
    nicht erst — eine Ablesung ohne Profil findet dort nichts und
    ist grün, weil ihr Fall nicht vorkam (`REGELN.md` 6e). Eine
    Tafel ohne Regler ist deshalb ein Fehler und kein Freispruch.
    """
    vor = (wo + ': ') if wo else ''
    if not tafel:
        return [vor + 'die Rauchprobe hat keinen Regler gefunden — '
                      'dann prüft sie die Beschriftungen nicht']
    raus = []
    for stufe in sorted(tafel, key=lambda s: int(s)):
        liste = tafel[stufe]
        if erwartet is None:
            if not liste:
                raus.append(f'{vor}Stufe {stufe}: kein Regler gezeichnet')
        elif len(liste) != erwartet:
            raus.append(f'{vor}Stufe {stufe}: {len(liste)} statt '
                        f'{erwartet} Regler')
        for m in doppelte_beschriftung([(n, b) for n, b in liste]):
            raus.append(f'{vor}Stufe {stufe}: ' + m)
    return raus


def mit_dopplung(tafel):
    """Dieselbe Tafel, mit einer absichtlich doppelten Beschriftung.

    Die Gegenprobe zu `regler_tadel`: Ein grüner Lauf heißt nur
    dann etwas, wenn derselbe Weg bei einer Dopplung rot wird
    (`REGELN.md` 6e, Nachsatz zu 6c). Jeder Bau hält seine eigene
    Tafel hier hinein und bricht ab, wenn die Regel schweigt.
    """
    for stufe in sorted(tafel, key=lambda s: int(s)):
        for i, (name, texte) in enumerate(tafel[stufe]):
            echte = [t for t in texte if t.strip()]
            if not echte:
                continue
            kopie = {s: [list(x) for x in l] for s, l in tafel.items()}
            kopie[stufe][i] = [name, list(texte) + [echte[0]]]
            return kopie
    return None


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
# Der Fall vom 2026-11-25, durch die Tafel gelesen.
assert len(regler_tadel({0: [('egor', ['Volltreffer', 'Volltreffer'])]})) == 1
assert 'Stufe 0' in regler_tadel(
    {0: [('egor', ['Volltreffer', 'Volltreffer'])]})[0]
# Aus JSON kommen die Stufen als Zeichenketten, und die Reihenfolge
# ist dann die des Alphabets und nicht die der Zahlen.
assert [m.split(':')[0] for m in regler_tadel(
    {'10': [('a', ['x', 'x'])], '2': [('a', ['y', 'y'])]})] == \
    ['Stufe 2', 'Stufe 10']
# Was durchgehen muss.
assert regler_tadel({0: [('egor', ['Volltreffer', 'eng'])]}) == []
assert regler_tadel({0: [('a', ['x'])], 1: [('a', ['x'])]}) == []
# Eine leere Tafel ist ein Fehler, kein Freispruch — das ist der
# Fall briefing.html ohne Profil.
assert len(regler_tadel({})) == 1
assert 'keinen Regler gefunden' in regler_tadel({})[0]
# Und eine Stufe ohne Regler ebenso.
assert len(regler_tadel({0: [('a', ['x'])], 1: []})) == 1
# Die erwartete Zahl wird genannt, wenn sie gesetzt ist.
assert regler_tadel({0: [('a', ['x'])]}, erwartet=1) == []
assert '2 statt 1' not in ''.join(regler_tadel({0: [('a', ['x'])]},
                                               erwartet=1))
assert '1 statt 5' in regler_tadel({0: [('a', ['x'])]}, erwartet=5)[0]
# Die Seite steht vor der Meldung, wenn eine genannt ist.
assert regler_tadel({}, wo='briefing.html')[0].startswith('briefing.html: ')

# Die Gegenprobe macht aus einer sauberen Tafel eine schmutzige,
# und die Regel muss das merken. Beides zusammen ist der Beweis,
# dass ein grüner Lauf etwas heißt.
_sauber = {0: [('a', ['eng', 'weit'])], 1: [('a', ['1 Grad', '3 Grad'])]}
assert regler_tadel(_sauber) == []
assert len(regler_tadel(mit_dopplung(_sauber))) == 1
# Eine Tafel, in der nichts beschriftet ist, lässt sich nicht
# vergiften — dann gibt es auch nichts zu doppeln.
assert mit_dopplung({0: [('a', ['', ' '])]}) is None
assert mit_dopplung({}) is None
# Die Vorlage bleibt unberührt: sonst würde die Gegenprobe die
# Tafel verderben, die danach noch geprüft wird.
assert _sauber == {0: [('a', ['eng', 'weit'])],
                   1: [('a', ['1 Grad', '3 Grad'])]}
del _sauber


# ═══════════════════════════════════════════════════════════════
#  Eine Zahl im Text trägt ein Komma
#
#  Gefunden am 2026-11-26 auf `ophiuchus.html`: „44.6 Tage",
#  „-4.9° Breite", „Die Sonne braucht für den Skorpion 6.7." — jede
#  Zahl der Seite trug einen Punkt. `REGELN.md` Abschnitt 4 verlangt
#  seit Monaten das Komma, und die Begleitungsseite hatte am
#  2026-11-24 denselben Fehler an vier Stellen.
#
#  Dort wurde er mit einer Regel über den Quelltext beantwortet
#  (`.toFixed(` außerhalb von `kommaZahl`). Die greift hier nicht:
#  Dieselbe Seite rechnet mit `toFixed(1)` auch eine Balkenbreite in
#  Prozent aus, und **CSS verlangt den Punkt**. Eine Regel, die den
#  Quelltext liest, müsste die beiden Fälle am Aufruf
#  unterscheiden — und steht damit wieder an dem Schlüssel, den
#  jemand im Kopf hatte, und nicht an der Form, die im Text landet
#  (REGELN.md 6f, derselbe Nachsatz wie bei `kommaZahl`).
#
#  Geprüft wird deshalb der **sichtbare Text der gezeichneten
#  Seite**. Das ist die Form, die gemeint ist (REGELN.md 6e): Was im
#  Stilattribut steht, liest diese Regel nie, und was ein Mensch
#  liest, prüft sie immer — gleich, über welchen Weg es dorthin kam.
#
#  Der deutsche Tausenderpunkt bleibt erlaubt, und er kommt wirklich
#  vor: Im Text der Seite steht „rund 25.800 Jahren". Ihn vom
#  Dezimalpunkt zu trennen ist eine Formfrage und keine Wortfrage —
#  hinter einem Tausenderpunkt stehen genau drei Ziffern, hinter
#  einem Dezimalpunkt eine, zwei oder mehr als drei.
# Der Punkt am Satzende gehört nicht zur Zahl: „für den Skorpion 6.7."
# ist eine Zahl mit Punkt und ein Satzende, nicht eine Zahl mit zwei.
# Deshalb sperrt der Blick nach vorn nur Ziffern und das Komma.
_ZAHLKETTE = re.compile(r'(?<![\d,.])\d+(?:\.\d+)+(?![\d,])')

#  Ein Geburtsdatum ist keine krumme Zahl
#
#  Nachgetragen am 2026-12-03 (Aufgabe 100). `praxis.html` druckt
#  Geburtsdaten in deutscher Schreibung — „9.3.1975" —, und die
#  Zahlenregel las darin eine Zahl mit zwei Punkten. Solange sie das
#  tut, kann keine Seite sie rufen, die Daten zeigt, und das sind die
#  meisten Arbeitsseiten der Praxis.
#
#  Erkannt wird die Form, die gemeint ist (REGELN.md 6e, Punkt 1):
#  Tag-Punkt-Monat-Punkt-Jahr, mit Tag 1 bis 31, Monat 1 bis 12 und
#  vierstelligem Jahr. Nicht „irgendwo stehen zwei Punkte zwischen
#  Ziffern" — das ist wieder ein Wort, das meistens dabeisteht.
#
#  **Was absichtlich nicht dazugehört:** das Datum ohne Jahr
#  („22.11."). Es ist der Form nach nicht von einer Zahl am Satzende
#  zu unterscheiden, und „für den Skorpion 6.7." muss anschlagen —
#  dieselben zwei Punkte, dieselbe Stellung. Wer hier die Grenze
#  verschieben will, braucht erst eine Form, die beide Fälle trennt;
#  der Blick auf das nächste Zeichen ist keine.
_DATUM = re.compile(r'(?<![\d,.])(?:0?[1-9]|[12]\d|3[01])\.'
                    r'(?:0?[1-9]|1[0-2])\.'
                    r'\d{4}(?!\d)')


def _ohne_datumsangaben(text):
    """Der Text, in dem jedes deutsche Kalenderdatum durch Leerzeichen
    ersetzt ist. Gleiche Länge, damit die Blicke vor und zurück der
    Zahlenregel weiter auf dieselben Nachbarn treffen."""
    return _DATUM.sub(lambda m: ' ' * len(m.group(0)), text)


def dezimalpunkte(text):
    """Jede Zahl im sichtbaren Text, die einen Punkt als
    Dezimaltrenner trägt. Rückgabe sind die Zahlen selbst, damit die
    Meldung zeigt, wonach man auf der Seite sucht."""
    raus = []
    for m in _ZAHLKETTE.finditer(_ohne_datumsangaben(text)):
        teile = m.group(0).split('.')
        if any(len(t) != 3 for t in teile[1:]):
            raus.append(m.group(0))
    return sorted(set(raus))


def pruefe_dezimalpunkte(text, woher='der Seite'):
    """Bricht ab, sobald auf `text` eine Zahl mit Punkt steht."""
    schlimm = dezimalpunkte(text)
    if not schlimm:
        return []
    return ['Zahl mit Punkt statt Komma auf %s: %s — eine Zahl wird '
            'über AC_KOMMA aus kern/fuellen.js zu Text '
            '(REGELN.md Abschnitt 4)'
            % (woher, ', '.join(schlimm[:8]))]


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
# Der Eingang dieser Regel ist der Text einer Seite und ändert sich
# mit jedem Chart, das sie zeichnet. Diese Zeilen laufen beim Import,
# also bevor die erste Seite gebaut wird.
#
# Was anschlagen muss — die Zahlen, die am 2026-11-26 wirklich
# dastanden.
for _t, _w in [('44.6 Tage', ['44.6']),
               ('6.7', ['6.7']),
               ('-4.9° Breite', ['4.9']),
               ('und für den Skorpion 6.7. Der Schlangenträger', ['6.7']),
               ('17.1 Grad nördlich', ['17.1']),
               ('44.0 Grad', ['44.0']),
               ('2.25 Grad', ['2.25']),
               # Mehr als drei Ziffern hinter dem Punkt ist kein
               # Tausenderpunkt, sondern eine krumme Zahl.
               ('0.12345', ['0.12345'])]:
    assert dezimalpunkte(_t) == _w, f'müsste anschlagen: {_t}'
# Was durchgehen muss.
for _t in ['44,6 Tage',                   # so ist es richtig
           'rund 25.800 Jahren',          # Tausenderpunkt, steht im Körper
           'von 1.234.567 Jahren',        # mehrere Tausendergruppen
           '1930 festgelegt',             # eine Jahreszahl hat keinen Punkt
           'etwa vom 29. November bis zum 17. Dezember',
           'Abschnitt 4. Die Zahl steht da',   # Satzende hinter einer Zahl
           'zu je 27 Grad 41 Minuten',
           '97,5 Prozent',
           '17° Krebs 19\'',
           # Ein Geburtsdatum in deutscher Schreibung ist ein Datum und
           # keine Zahl (Aufgabe 100, Nachtrag vom 2026-11-28).
           '9.3.1975',
           'geboren am 9.3.1975 in Kiel',
           '09.03.1975',
           'vom 1.1.2000 bis zum 31.12.2024',
           'Probelauf: 28.10.2026, 11 Uhr',
           # Und ein Datum deckt die Zahl daneben nicht mit zu.
           '']:
    assert dezimalpunkte(_t) == [], f'müsste durchgehen: {_t} → {dezimalpunkte(_t)}'
# Was trotz eines Datums im Satz anschlagen muss: Die Maske gilt dem
# Datum und nicht dem Rest der Zeile.
for _t, _w in [('geboren am 9.3.1975, Orbis 3.00°', ['3.00']),
               ('44.6 Tage nach dem 1.1.2000', ['44.6']),
               # Kein Datum: Tag über 31, Monat über 12, Jahr zu kurz.
               # Keines davon wird abgedeckt, also steht die ganze
               # krumme Kette in der Meldung.
               ('44.13.1975', ['44.13.1975']),
               ('9.33.1975', ['9.33.1975']),
               ('9.3.197', ['9.3.197']),
               # Die Zahl am Satzende bleibt eine Zahl (siehe oben).
               ('und für den Skorpion 6.7. Der Schlangenträger', ['6.7'])]:
    assert dezimalpunkte(_t) == _w, (f'müsste anschlagen: {_t} → '
                                     f'{dezimalpunkte(_t)}')
# Und die Meldung nennt die Zahl, nicht nur, dass es eine gibt.
assert '44.6' in pruefe_dezimalpunkte('44.6 Tage')[0]
assert pruefe_dezimalpunkte('44,6 Tage') == []
del _t, _w


# ═══════════════════════════════════════════════════════════════
#  Ein Satz fängt an einer Stelle groß an
#
#  Gefunden am 2026-11-27 auf `reading.html`, und zwar sichtbar: Auf
#  Stufe 1 begannen drei Absätze mit einem kleinen Buchstaben
#  („deine Sonne in Krebs — …"), zwei Absätze weiter unten stand
#  dieselbe Form richtig groß. Der Unterschied war nicht die Sprache,
#  sondern ob jemand `gross()` davorgeschrieben hatte.
#
#  Elf Dateien bauten sich diese Umwandlung selbst, unter sieben
#  Namen: `gross` (viermal), `gr`, `moGross`, `zGross` (zweimal),
#  `gGross`, `grossErst` — und keine davon fand den ersten Buchstaben
#  hinter einem `<b>`. Dieselbe Lage wie bei `AC_FUELL` vor Aufgabe 94
#  und bei `AC_KOMMA` vor Aufgabe 64: Elf Fassungen heißt, dass neun
#  veraltet sind, sobald eine klüger wird.
#
#  Sie steht jetzt als `AC_GROSS` in `kern/fuellen.js`. Diese Regel
#  hält, dass es dabei bleibt.
#
#  Was sie **nicht** anschlagen darf: eine Überschrift, die ganz in
#  Großbuchstaben gesetzt wird (`TI.titel.toUpperCase()` im Tiefgang,
#  `B.n.toUpperCase()` im Zeitstrahl). Das ist kein Satzanfang,
#  sondern Typografie, und eine Regel, die bei richtiger Bauart
#  meckert, wird abgeschaltet (REGELN.md 6e).
#  Was sie am 2026-12-02 **auch** nicht anschlagen darf, und das
#  war ein Fehler in ihr selbst: `profil.js` bildet aus einem Namen
#  Initialen —
#
#      t.map(function(x){ return x.slice(0,1).toUpperCase()+'.'; })
#
#  und stand deshalb acht Tage lang als „eigene Großschreibung" auf
#  der Liste. Das ist dieselbe Klasse wie `REGELN.md` 6e, Punkt 1:
#  Geprüft wurde eine Zeichenfolge, die meistens dabeisteht
#  (`slice(0,1).toUpperCase`), und nicht die Form, die gemeint ist.
#
#  Gemeint ist: **der erste Buchstabe wird groß und der Rest bleibt
#  stehen.** Eine Initiale macht das Gegenteil — sie wirft den Rest
#  weg und setzt einen Punkt dahinter. Wer sie über `AC_GROSS`
#  bildete, bekäme „Mandy." statt „M.", die Regel also falsch
#  befolgt. Deshalb zählt eine Umwandlung, deren Ergebnis mit einem
#  Textstück statt mit dem Rest weitergeht, nicht mit.
_ERSTER_GROSS = re.compile(
    r'charAt\(\s*0\s*\)\s*\.\s*toUpperCase'
    r'|\.\s*slice\(\s*0\s*,\s*1\s*\)\s*\.\s*toUpperCase'
    r'|\.\s*substr\(\s*0\s*,\s*1\s*\)\s*\.\s*toUpperCase'
    r'|\.\s*toUpperCase\(\)\s*\+\s*[A-Za-z_$][\w$.\'"()\[\]|& ]*\.\s*slice\(\s*1\s*\)')
#  „… und dahinter ein Textstück" — das ist der Punkt der Initiale,
#  nicht der Rest des Wortes.
_STATT_REST = re.compile(r'^\s*\(\s*\)\s*\+\s*[\'"`]')


def _initiale(hinter):
    """Wahr, wenn hinter der Umwandlung ein Textstück steht und der
    Rest des Wortes nirgends wieder angeklebt wird — dann ist das
    eine Abkürzung und kein Satzanfang."""
    if not _STATT_REST.match(hinter):
        return False
    rest = re.split(r'[;}]', hinter, 1)[0]
    return not re.search(r'\.\s*(?:slice|substr)\(\s*1\s*\)', rest)


def eigene_grossschreibung(code):
    """Jede Stelle, die sich den großen Satzanfang selbst baut, als
    (Zeile, Fund). Kommentare zählen nicht mit: dort darf stehen,
    warum hier keine steht."""
    code = nur_code(code)
    return [(code.count('\n', 0, m.start()) + 1, m.group(0).strip())
            for m in _ERSTER_GROSS.finditer(code)
            if not _initiale(code[m.end():m.end() + 60])]


def pruefe_grossschreibung(code, datei):
    """Bricht ab, sobald `datei` einen Satzanfang selbst großschreibt."""
    return [f'eigene Großschreibung in {datei} (Zeile {z}): „{f}" — ein '
            'deutscher Halbsatz fängt über AC_GROSS aus kern/fuellen.js '
            'groß an, an einer Stelle (REGELN.md Abschnitt 5)'
            for z, f in eigene_grossschreibung(code)]


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
# Was anschlagen muss — die elf Fassungen, die am 2026-11-27 wirklich
# dastanden, in jeder ihrer Schreibweisen.
for _c in ["function gross(s){ return s.charAt(0).toUpperCase()+s.slice(1); }",
           "return s ? s.charAt(0).toUpperCase() + s.slice(1) : s;",
           "String(s).charAt(0).toUpperCase()+String(s).slice(1)",
           "String(s||'').charAt(0).toUpperCase()+String(s||'').slice(1)",
           "v.aspekt.charAt(0).toUpperCase()+v.aspekt.slice(1)",
           "s.slice(0,1).toUpperCase()+s.slice(1)",
           "s.substr(0,1).toUpperCase()+s.slice(1)",
           "s.charAt( 0 ).toUpperCase()",
           # Ein Textstück dazwischen macht aus einem Satzanfang
           # keine Initiale, solange der Rest dahinter wieder steht.
           "s.slice(0,1).toUpperCase()+'' +s.slice(1)"]:
    assert eigene_grossschreibung(_c), f'müsste anschlagen: {_c}'
# Was durchgehen muss. Eine Überschrift ganz in Großbuchstaben ist
# kein Satzanfang, und die eine Stelle selbst darf es natürlich.
for _c in ["z.push(TI.titel.toUpperCase() + ' · ' + kopf.wer);",
           "L.push(B.n.toUpperCase());",
           "anFuell(AT.berichtTrenner,{n:AT.art[k].n.toUpperCase()})",
           "s = String(s||'').toUpperCase();",
           "// s.charAt(0).toUpperCase() stand hier bis zum 2026-11-27",
           "/* gross(s) hieß s.charAt(0).toUpperCase()+s.slice(1) */",
           "return m[1] + m[2].toUpperCase() + s.slice(m[0].length);",
           "AC_GROSS(W.pName(k, n))",
           # Initialen aus einem Namen: erster Buchstabe groß, Rest
           # weg, Punkt dahinter. Das ist eine Abkürzung und kein
           # Satzanfang — `AC_GROSS` machte daraus „Mandy." statt
           # „M." (profil.js, 2026-12-02).
           "if(t.length===1) return t[0].slice(0,1).toUpperCase()+'.';",
           '''return t.map(function(x){return x.slice(0,1).toUpperCase()+".";});''',
           "var i = n.charAt(0).toUpperCase() + '. ' + nach;",
           ""]:
    assert not eigene_grossschreibung(_c), \
        f'müsste durchgehen: {_c} → {eigene_grossschreibung(_c)}'
# Und die Meldung sagt, wo die eine Stelle liegt.
assert 'AC_GROSS' in pruefe_grossschreibung(
    "var a=s.charAt(0).toUpperCase()+s.slice(1);", 'x.js')[0]
del _c


# ═══════════════════════════════════════════════════════════════
#  Auf Stufe 0 steht kein Fachwort
#
#  `REGELN.md` Abschnitt 2 ist die Grundregel der Plattform, und
#  `REGELN.md` Abschnitt 5 verlangt sie von jedem `bau-*.py`. Die
#  Wortliste dazu stand am 2026-11-27 in acht Bauten einzeln, in acht
#  verschiedenen Fassungen: `bau-bereiche.py` führte 59 Wörter,
#  `bau-zeit.py` sechs ganz andere, `bau-reading.py` keine — und
#  genau dort stand deshalb auf Stufe 0 „Krebs-Anteil:".
#
#  Das ist dieselbe Lage wie bei `pruefe_handgriffe` vor dem 5.11.:
#  eine Regel in acht Dateien ist nach der ersten Verschärfung in
#  sieben davon veraltet (REGELN.md Abschnitt 5). Deshalb steht die
#  Liste jetzt hier. Welcher Bau sie ruft, zählt `pruefe-alles.py`
#  als `STUFE0_DURCH` nach.
#
#  Diese Liste ist die **Vereinigung** der acht, und das Zusammenlegen
#  war selbst der Befund (2026-12-04): Jede der acht kannte Wörter,
#  die den anderen sieben fehlten. „Aszendenten" stand nur in
#  `bau-monat.py`, „Rückläufig" mit großem R nur in `bau-ich.py`,
#  „Composite" nur in `bau-bez.py`, „Placidus" nur in `bau-nd.py` und
#  `bau-leitfaden.py`, die Knoten nur in dreien. Auf allen übrigen
#  Seiten durften diese Wörter auf Stufe 0 stehen — nicht weil das
#  entschieden war, sondern weil acht Listen nie gleichzeitig
#  nachgezogen werden.
#
#  Gemessen wird am **gezeichneten** Ergebnis und nicht an den Daten:
#  Ein Fachwort kann aus einer Tafel kommen, die die Seite erst beim
#  Rendern aufschlägt (REGELN.md 6e).
STUFE0_VERBOTEN = (
    ['Sonne', 'Mond', 'Merkur', 'Venus', 'Mars', 'Jupiter', 'Saturn',
     'Uranus', 'Neptun', 'Pluto', 'Lilith', 'Chiron', 'Juno', 'Vertex']
    + ['Haus', 'Häuser', 'Hauses', 'Stellium', 'Planet', 'Planeten',
       'Placement', 'Placements']
    + ['Aspekt', 'Aspekte', 'Konjunktion', 'Opposition', 'Quadrat',
       'Trigon', 'Sextil', 'Orbis', 'Orben']
    + ['Transit', 'Transite', 'Aszendent', 'Aszendenten', 'Deszendent',
       'Deszendenten', 'Medium Coeli', 'Coeli', 'Imum',
       'rückläufig', 'winkelhaft', 'Radix', 'Ekliptik', 'Dispositor',
       'Profektion', 'Firdaria', 'Aphesis', 'Whole', 'Whole Sign',
       'Whole-Sign', 'Placidus', 'tropisch', 'Herrscher']
    + ['Mondknoten', 'Nordknoten', 'Südknoten']
    + ['Synastrie', 'Composite', 'Progression', 'Progressionen']
    # „Chart" steht mit Absicht **nicht** auf dieser Liste. Es ist
    # kein Fachwort, sondern das Wort, unter dem die Zielgruppe die
    # Sache kennt — dieselbe Unterscheidung wie in `REGELN.md` 2a
    # zwischen Mechanik und Namen, und `PRODUKT.md` Abschnitt 2,
    # Punkt 1 sagt, warum: Eine Seite, die dieses Wort vermeidet,
    # wirkt nicht zugänglicher, sondern wie ein anderes Thema.
    + ['Widder', 'Stier', 'Zwillinge', 'Krebs', 'Löwe', 'Jungfrau',
       'Waage', 'Skorpion', 'Schütze', 'Steinbock', 'Wassermann', 'Fische']
)
# Was hier **nicht** hineingehört, obwohl eine der acht Listen es
# führte: ein Wort, das nur auf einer Seite Mechanik ist. „Grad" und
# „Zeichen" sind in der Ohne-Netz-Seite Fachsprache, im Satz „ein
# Zeichen setzen" aber Alltag; „Ebene 1" und „Lösung der Bindung"
# kennt nur die Zeitseite. Solche Wörter gehen als `extra` mit und
# nicht in die gemeinsame Liste — sonst schlägt die Regel irgendwo
# auf Alltagssprache an und wird dort abgeschaltet (REGELN.md 6e).


def _wortmuster(w):
    """Ein Wort steht hier als Wort und nicht als Zeichenfolge: „Haus"
    darf nicht an „Zuhause" anschlagen und „Mars" nicht an „Marsch".

    Steht der Eintrag klein, trägt er am Satzanfang einen großen
    Buchstaben — „Rückläufig" ist dasselbe Fachwort wie „rückläufig".
    `bau-ich.py` führte beide Formen deshalb einzeln; gemeint ist die
    Form und nicht die Schreibung (REGELN.md 6e, Punkt 1). Umgekehrt
    gilt es nicht: Deutsche Substantive stehen groß, und ein
    kleingeschriebenes „stier" wäre ein anderes Wort.
    """
    kopf = re.escape(w[0])
    if w[:1].islower():
        kopf = '[%s%s]' % (re.escape(w[0].upper()), re.escape(w[0]))
    return re.compile(r'(?<![A-Za-zÄÖÜäöüß])' + kopf + re.escape(w[1:])
                      + r'(?![A-Za-zÄÖÜäöüß])')


_STUFE0 = {w: _wortmuster(w) for w in STUFE0_VERBOTEN}


def fachwoerter_auf_stufe0(text, extra=()):
    """Welche Fachwörter in `text` sichtbar sind. `extra` sind die
    Wörter, die nur diese Seite kennt."""
    gefunden = [w for w in STUFE0_VERBOTEN if _STUFE0[w].search(text)]
    gefunden += [w for w in extra if _wortmuster(w).search(text)]
    return sorted(set(gefunden))


def pruefe_stufe0(text, woher='der Seite', extra=()):
    """Bricht ab, sobald auf Stufe 0 ein Fachwort sichtbar ist."""
    treffer = fachwoerter_auf_stufe0(text, extra)
    if not treffer:
        return []
    return ['Fachsprache auf Stufe 0 sichtbar auf %s: %s '
            '(REGELN.md Abschnitt 2)' % (woher, ', '.join(treffer[:10]))]


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
# Was anschlagen muss — darunter das, was am 2026-11-27 wirklich auf
# Stufe 0 stand.
for _t, _w in [('Krebs-Anteil: Du spürst zuerst', ['Krebs']),
               ('Im 11. Haus stehen bei dir 3 Planeten',
                ['Haus', 'Planeten']),
               ('Stellium im 11. Haus, 3 Faktoren.',
                ['Haus', 'Stellium']),
               ('Whole Sign, tropisch.', ['Whole', 'Whole Sign', 'tropisch']),
               ('Sonne Trigon Uranus', ['Sonne', 'Trigon', 'Uranus']),
               ('der Aszendent in Skorpion', ['Aszendent', 'Skorpion']),
               ('Stellium im 9. Haus', ['Haus', 'Stellium']),
               # Die Formen, die vorher nur je eine der acht Listen
               # kannte: die gebeugte Form und der große Satzanfang.
               ('Über den Aszendenten kommt das herein', ['Aszendenten']),
               ('Rückläufig heißt hier nicht Stillstand', ['rückläufig']),
               ('Im Composite zeigt sich die Synastrie',
                ['Composite', 'Synastrie']),
               ('Placidus oder Whole Sign — Hausspitzen nach Placidus',
                ['Placidus', 'Whole', 'Whole Sign']),
               ('Dein Nordknoten steht dem Südknoten gegenüber',
                ['Nordknoten', 'Südknoten']),
               ('Das Medium Coeli, auch Imum Coeli genannt',
                ['Coeli', 'Imum', 'Medium Coeli'])]:
    assert fachwoerter_auf_stufe0(_t) == sorted(_w), \
        f'müsste anschlagen: {_t} → {fachwoerter_auf_stufe0(_t)}'
# Was durchgehen muss. Ein Fachwort als Teil eines Alltagsworts ist
# keins — sonst schlägt die Regel auf „Zuhause" an und wird
# abgeschaltet (REGELN.md 6e).
for _t in ['Zuhause und Herkunft',
           'Du brauchst ein Zuhause im wörtlichen Sinn.',
           'ein Marschbefehl, kein Wunsch',
           'Dein Gefühl: Du beruhigst dich, indem du etwas in Ordnung bringst.',
           'Wie du auf andere wirkst',
           'Am stärksten zeigt sich das im Bereich Sinn und Ferne.',
           'Besonders viel spielt sich bei dir im Bereich Freunde ab',
           'Dein Wesenskern und dein Freiheitsdrang laufen mühelos zusammen.',
           'Was dir weniger liegt',
           # „Chart" ist ein Name und kein Fachwort (REGELN.md 2a).
           'Ein Chart sagt nicht, wie dein Leben ausgeht.',
           # Und die Wörter, die nur eine Seite als Mechanik kennt:
           # Hier sind sie Alltag und müssen durchgehen.
           'Ein Zeichen setzen, statt zu warten',
           'Ein gewisser Grad an Sicherheit reicht dir',
           'Zwei Ebenen, die nichts voneinander wissen',
           '']:
    assert fachwoerter_auf_stufe0(_t) == [], \
        f'müsste durchgehen: {_t} → {fachwoerter_auf_stufe0(_t)}'
# Und die Wörter, die nur eine Seite kennt, zählen mit — nach
# derselben Formregel wie die gemeinsame Liste.
assert fachwoerter_auf_stufe0('Los des Dämons', extra=['Los des']) == ['Los des']
assert fachwoerter_auf_stufe0('Ein Zeichen', extra=['Zeichen']) == ['Zeichen']
assert fachwoerter_auf_stufe0('hermetisch gedacht',
                              extra=['hermetisch']) == ['hermetisch']
assert fachwoerter_auf_stufe0('Hermetisch gedacht',
                              extra=['hermetisch']) == ['hermetisch']
# Die Formregel gilt nur in eine Richtung: Ein kleiner Eintrag wird
# am Satzanfang groß, ein großer wird nie klein.
assert fachwoerter_auf_stufe0('Tropisch gerechnet') == ['tropisch']
assert fachwoerter_auf_stufe0('tropisch gerechnet') == ['tropisch']
assert fachwoerter_auf_stufe0('Der Herrscher dieses Feldes') == ['Herrscher']
assert fachwoerter_auf_stufe0('wer hier herrscher spielt') == []
assert 'Krebs' in pruefe_stufe0('Krebs-Anteil')[0]
assert pruefe_stufe0('Dein Gefühl') == []
del _t, _w


# ── Dieselbe Liste für eine Rauchprobe im Browser ───────────────
#  Fünf Bauten entscheiden im Browser und nicht in Python: Sie
#  melden nur ihre Fehlerliste zurück, nicht den gelesenen Text.
#  Vor dem 2026-12-04 trugen sie deshalb eine **zweite** Fassung der
#  Wortliste, von Hand in JavaScript geschrieben — und damit war die
#  Zahl der Fassungen nicht acht, sondern dreizehn.
#
#  Diese Funktion gibt dieselbe Liste als JavaScript heraus, aus
#  demselben `_wortmuster`. Wer ein Wort hier einträgt, hat es dort
#  mit; wer die Formregel verschärft, verschärft sie dort mit.
# Die zwei Sätze, mit denen eine Rauchprobe sich selbst nachmisst.
# Keiner von beiden steht auf einer Seite: Der erste trägt eine
# gebeugte Form und einen großen Satzanfang und muss anschlagen, der
# zweite ist Alltagssprache und muss durchgehen.
_JS_PROBE = 'über den Aszendenten in Skorpion, Rückläufig gedacht'
_JS_ALLTAG = 'Du beruhigst dich, indem du etwas in Ordnung bringst.'


def _stufe0_paare(extra=()):
    """Jedes Wort mit dem Muster, das es trifft."""
    return [[w, _wortmuster(w).pattern]
            for w in list(STUFE0_VERBOTEN) + list(extra)]


def stufe0_js(extra=(), name='AC_STUFE0'):
    """Ein JS-Stück, das `name(text)` bereitstellt: die Fachwörter,
    die in `text` sichtbar sind — nach derselben Regel wie
    `fachwoerter_auf_stufe0`."""
    paare = _stufe0_paare(extra)
    # Die Gegenprobe reist mit (REGELN.md 6e): Ein Riegel, der auf der
    # Seite nichts findet, kann heißen, dass dort nichts steht — oder
    # dass er nicht mehr prüft. Beide Sätze stehen auf keiner Seite,
    # und was sie treffen müssen, rechnet Python aus derselben Regel
    # aus. Der Test läuft beim Laden der Probe und bricht sie ab,
    # bevor die erste Seite geöffnet wird.
    treffer = fachwoerter_auf_stufe0(_JS_PROBE, extra)
    return ('const %s_L=%s;\n'
            'const %s=t=>%s_L.filter(p=>new RegExp(p[1]).test(t))'
            '.map(p=>p[0]).sort();\n'
            '(function(){const g=%s(%s);\n'
            ' for(const w of %s) if(g.indexOf(w)<0)'
            " throw new Error('die Stufe-0-Regel prüft nichts mehr: '"
            "+w+' fehlt');\n"
            " if(%s(%s).length)"
            " throw new Error('die Stufe-0-Regel schlägt auf "
            "Alltagssprache an');})();\n"
            % (name, json.dumps(paare, ensure_ascii=False), name, name,
               name, json.dumps(_JS_PROBE, ensure_ascii=False),
               json.dumps(treffer, ensure_ascii=False),
               name, json.dumps(_JS_ALLTAG, ensure_ascii=False)))


# Feste Beispiele (REGELN.md 6e). Geprüft wird nicht, dass ein Text
# dasteht, sondern dass die herausgegebenen Muster dasselbe treffen
# wie die Python-Regel. Die Syntax der Vorschau ist in beiden
# Sprachen dieselbe, also lässt sich das hier nachrechnen — und
# genau daran bricht es, wenn jemand die Formregel nur auf einer
# der beiden Seiten verschärft.
for _t in ['Krebs-Anteil: Du spürst zuerst',
           'Über den Aszendenten kommt das herein',
           'Rückläufig heißt hier nicht Stillstand',
           'Das Medium Coeli, auch Imum Coeli genannt',
           'Zuhause und Herkunft',
           'ein Marschbefehl, kein Wunsch',
           'wer hier herrscher spielt',
           'Ein Zeichen setzen, statt zu warten',
           '']:
    assert sorted({w for w, m in _stufe0_paare(['Zeichen'])
                   if re.search(m, _t)}) \
        == fachwoerter_auf_stufe0(_t, extra=['Zeichen']), \
        f'JS-Muster und Python-Regel laufen auseinander: {_t}'
# Und das Stück ist eines, das ein Browser lesen kann.
assert stufe0_js().startswith('const AC_STUFE0_L=[')
assert 'const AC_STUFE0=t=>' in stufe0_js()
assert 'const EIGEN=t=>' in stufe0_js(name='EIGEN')
assert '"Zeichen"' in stufe0_js(extra=['Zeichen'])
assert '"Zeichen"' not in stufe0_js()
del _t


# ═══════════════════════════════════════════════════════════════
#  Deutscher Text wird nicht kleingeschrieben
#
#  `REGELN.md` Abschnitt 4 sagt es seit Monaten: „Niemals
#  `toLowerCase` auf deutschen Text — das ist beim Bauen verboten und
#  wird geprüft." Geprüft haben es neun von siebenundzwanzig Bauten,
#  in fünf verschiedenen Fassungen — und am 2026-11-28 stand die
#  letzte Stelle genau dort, wo keine davon hinsah:
#
#      a.download = (x.titel || 'reading').toLowerCase()…
#
#  Aus dem Reading für „Müller" wurde die Datei „reading-müller".
#  Dieselbe Lehre wie bei `AC_FUELL`, `AC_KOMMA` und `AC_GROSS`: Eine
#  Regel in fünf Fassungen ist nach der ersten Verschärfung in vier
#  davon veraltet (REGELN.md Abschnitt 5). Deshalb steht sie hier.
#
#  Geprüft wird die **Umwandlung**, nicht das Wort: `.toLowerCase(`
#  mit Punkt und Klammer. Der Name allein steht in Kommentaren und in
#  dieser Meldung, und `'toLowerCase'` als Zeichenkette ist ein Name
#  und keine Umwandlung.
#
#  Wer diese Regel ruft, übergibt die Dateien, aus denen der **Text**
#  der Seite entsteht — Anzeige, Daten, Rechner. Ein Rauchlauf, der
#  `tagName.toLowerCase()` benutzt, vergleicht Markennamen von Tags
#  und keinen deutschen Text; deutsche Großschreibung und ASCII
#  lassen sich nicht an der Form auseinanderhalten, also entscheidet
#  die Auswahl der Dateien und nicht ein Sonderfall in der Regel.
_KLEIN = re.compile(r'\.toLowerCase\s*\(')


def kleinschreibt(code):
    """Jede Stelle, an der `code` Text kleinschreibt, als Zeile."""
    t = nur_code(code)
    return [t.count('\n', 0, m.start()) + 1 for m in _KLEIN.finditer(t)]


def pruefe_kein_kleinschreiben(code, datei):
    """Bricht ab, sobald `datei` deutschen Text kleinschreibt."""
    return [f'toLowerCase in {datei} (Zeile {z}) — deutsche Substantive '
            'bleiben groß (REGELN.md Abschnitt 4); aus „Müller" wird '
            'sonst „müller"'
            for z in kleinschreibt(code)]


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
assert kleinschreibt("a.download=(x.titel||'reading').toLowerCase();") == [1]
assert kleinschreibt('var s = t\n  .toLowerCase()\n  .trim();') == [2]
assert kleinschreibt('s.toLowerCase ()') == [1]
# Der Name ohne Umwandlung ist keine Umwandlung — so steht er im
# Kommentar daneben, in dieser Datei und in der Meldung.
assert kleinschreibt('/* toLowerCase auf deutschem Text ist verboten */') == []
assert kleinschreibt('// kein .toLowerCase() hier') == []
assert kleinschreibt("var name = 'toLowerCase';") == []
assert kleinschreibt('s.toUpperCase()') == []
assert kleinschreibt('') == []
assert pruefe_kein_kleinschreiben('s.toLowerCase()', 'x-app.js')[0].startswith(
    'toLowerCase in x-app.js (Zeile 1)')
assert pruefe_kein_kleinschreiben('s.toUpperCase()', 'x-app.js') == []


# ═══════════════════════════════════════════════════════════════
#  Eine Seite gibt einem Menschen kein Geschlecht
#
#  `PRODUKT.md` Abschnitt 2: Die Zielgruppe sind überwiegend Frauen,
#  und keine Seite setzt ein männliches Gegenüber voraus. Auf der
#  Praxisseite stand bis zum 2026-11-28 trotzdem an sechs Stellen:
#
#      Wie er auf andere wirkt · Worauf er hinauswill · Was er
#      braucht · Seine öffentliche Richtung · Wo sein Leben
#      hauptsächlich stattfindet · Sein Bild
#
#  Das ist dieselbe Fehlerklasse wie „der Tag des Sonne" am
#  2026-11-19: eine deutsche Form, von Hand gesetzt, die für die
#  meisten Fälle falsch ist. Nur sitzt sie hier nicht an einem
#  Planeten, sondern an einem Menschen — und die Seite kann sein
#  Geschlecht gar nicht wissen, weil im Profil keines steht.
#
#  Geprüft wird die Form, nicht ein Wort, das meistens dabeisteht
#  (REGELN.md 6e):
#
#    · Die Pronomen stehen als eigene Wörter. „Sommer" ist nicht
#      „er", „Seinerzeit" nicht „seiner".
#    · „sein" ist auch ein Verb („das kann nicht sein"). Als
#      Besitzform steht es unmittelbar vor einem Hauptwort, und
#      deutsche Hauptwörter sind groß — geprüft wird deshalb „sein"
#      plus Leerzeichen plus Großbuchstabe, in derselben Zeile.
#
#  Was diese Regel **nicht** fängt, und zwar mit Absicht: die
#  weiblichen Formen. „sie" ist zugleich die Mehrzahl („die Teile …
#  sie lagen auf fünf Seiten"), „ihr" zugleich die Anrede an zwei
#  Menschen („Wo ihr steht"), und „ihre" zugleich der Besitz einer
#  Gruppe. Eine Regel darauf wäre genau der Fehler, vor dem
#  REGELN.md 6e warnt: ein Wort, das meistens dabeisteht, statt der
#  gemeinten Form. Gefangen wird also die Seite, in die deutscher
#  Text von allein kippt — und das ist die männliche.
#
#  Gelesen wird der gezeichnete Text, und der steht da, wo das CSS
#  Großbuchstaben setzt, in Großbuchstaben. Deshalb lesen die ersten
#  drei Muster ohne Rücksicht auf die Schreibung — sonst versteckt
#  sich „SEINE RICHTUNG" hinter einer Stilregel. Das vierte kann das
#  nicht: Es unterscheidet Besitzform und Verb genau daran, dass ein
#  Großbuchstabe folgt, und bekommt deshalb die Großform einzeln.
_GESCHLECHT = [
    re.compile(r'(?<![A-Za-zÄÖÜäöüß])er(?![A-Za-zÄÖÜäöüß])', re.I),
    re.compile(r'(?<![A-Za-zÄÖÜäöüß])ih[nm](?![A-Za-zÄÖÜäöüß])', re.I),
    re.compile(r'(?<![A-Za-zÄÖÜäöüß])seine[mnrs]?(?![A-Za-zÄÖÜäöüß])', re.I),
    # Die Besitzform vor einem Hauptwort, nicht das Verb.
    re.compile(r'(?<![A-Za-zÄÖÜäöüß])(?:[Ss]ein|SEIN) +(?=[A-ZÄÖÜ])'),
]


def geschlecht_im_text(text):
    """Jede Stelle, an der ein Text einem Menschen ein Geschlecht
    gibt, als Wort."""
    raus = []
    for muster in _GESCHLECHT:
        raus += [m.group(0).strip() for m in muster.finditer(text)]
    return sorted(set(raus))


def pruefe_ohne_geschlecht(text, woher='der Seite'):
    """Bricht ab, sobald ein Text über einen Menschen so spricht, als
    wüsste die Seite sein Geschlecht."""
    treffer = geschlecht_im_text(text)
    if not treffer:
        return []
    return ['auf %s bekommt ein Mensch ein Geschlecht: %s — im Profil '
            'steht keines (PRODUKT.md Abschnitt 2)'
            % (woher, ', '.join(treffer[:8]))]


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
# Was anschlagen muss: die sechs Stellen, die am 2026-11-28 wirklich
# auf praxis.html standen.
for _t, _w in [('Wie er auf andere wirkt', ['er']),
               ('Worauf er hinauswill', ['er']),
               ('Seine öffentliche Richtung', ['Seine']),
               ('Wo sein Leben hauptsächlich stattfindet', ['sein']),
               ('Sein Bild', ['Sein']),
               ('mit allem, was du zu ihm sammelst', ['ihm']),
               ('Du siehst ihn zum ersten Mal', ['ihn']),
               ('in seinem Bild', ['seinem']),
               ('der Herrscher seines 1. Hauses', ['seines']),
               # Was das CSS in Großbuchstaben setzt, liest innerText
               # auch so — die Regel darf daran nicht vorbeisehen.
               ('SEINE ÖFFENTLICHE RICHTUNG', ['SEINE']),
               ('WIE ER AUF ANDERE WIRKT', ['ER']),
               ('SEIN BILD', ['SEIN'])]:
    assert geschlecht_im_text(_t) == _w, \
        f'müsste anschlagen: {_t} → {geschlecht_im_text(_t)}'
# Was durchgehen muss. Ein Pronomen als Teil eines Wortes ist keins —
# sonst schlägt die Regel auf „Sommer" an und wird abgeschaltet.
for _t in ['Worauf dieser Mensch hinauswill',
           'Wie dieser Mensch auf andere wirkt',
           'Wo das Leben hauptsächlich stattfindet',
           'Das Bild · Die öffentliche Richtung',
           'Sommer, Herkunft, Erfahrung, Vermieter, Seinerzeit',
           'aber wer der Erste war, weiß keiner',
           # Das Verb „sein", in allen Stellungen, die vorkommen.
           'Das kann ein Zufall sein.',
           'Was es heißt, erwachsen zu sein',
           'Es muss nicht bequem sein',
           'Das kann nicht sein. Dein Profil steht oben.',
           # Die weiblichen Formen bleiben draußen, und zwar bewusst:
           # sie sind von Mehrzahl und Anrede nicht zu unterscheiden.
           'Wo ihr steht',
           'Die Teile lagen auf fünf Seiten, und sie lagen dort lange',
           'Schwerkraft, wie alle sie sehen',
           'Die Praxis legt ihre Klient*innen selbst an',
           '']:
    assert geschlecht_im_text(_t) == [], \
        f'müsste durchgehen: {_t} → {geschlecht_im_text(_t)}'
assert 'er' in pruefe_ohne_geschlecht('Was er braucht')[0]
assert pruefe_ohne_geschlecht('Was dieser Mensch braucht') == []
del _t, _w


# ═══════════════════════════════════════════════════════════════
#  Der gezeichnete Text einer Seite — an einer Stelle
#
#  Aufgabe 100. `pruefe_dezimalpunkte` gibt es seit dem 2026-11-26
#  und sie fängt eine Fehlerklasse, die kein Blick in den Quelltext
#  findet: Die Zahl mit dem Punkt entsteht erst beim Zeichnen. Nur
#  acht von 28 Bauten haben sie bis zum 2026-12-03 gerufen, und der
#  Grund stand im Weg: Wer seinen gezeichneten Text nicht an Python
#  meldet, hat nichts zum Nachlesen — und das Melden war je Bau ein
#  eigenes Stück Rauchprobe.
#
#  Zwanzig eigene Fassungen sind dieselbe Lage wie bei `AC_FUELL`,
#  `AC_KOMMA` und `AC_GROSS`: Neunzehn davon sind veraltet, sobald
#  eine klüger wird. Deshalb steht das Ablesen hier einmal. Ein Bau
#  ruft eine Zeile, und was dabei geprüft wird, verschärft sich für
#  alle Seiten auf einmal (REGELN.md Abschnitt 5).
#
#  Die Gegenprobe steht mit drin, nicht in jedem Bau: Ein Riegel, der
#  heute grün ist, kann auch heißen, dass sein Fall heute nicht
#  vorkam (REGELN.md 6e).

# Erfundene Probedaten. Echte Geburtsdaten stehen in keinem
# Quelltext (REGELN.md Abschnitt 6), und der Ort gehört zum Profil,
# damit keine Prüfung mit einem Ort rechnet, den die Seite nicht hat
# (Aufgabe 114).
PROBE_PROFIL = {
    'v': 1, 'eigen': 'p1', 'aktiv': 'p1', 'zeigeNamen': True,
    'liste': [{'id': 'p1', 'name': 'Probe Person', 'alias': 'Probe',
               'y': 1980, 'mo': 7, 'd': 15, 'h': 14, 'mi': 20, 'tz': 1,
               'lat': 52.52, 'lon': 13.405, 'ort': 'Berlin',
               'wlat': 52.52, 'wlon': 13.405, 'wort': 'Berlin',
               'eigen': True, 'readings': []}]}

_PROBE_JS = r"""
const {chromium}=(function(){
  const orte=[process.env.AC_PLAYWRIGHT,'playwright',
              '/opt/npm-tools/node_modules/playwright'];
  for(const o of orte){ if(!o) continue; try{ return require(o); }catch(e){} }
  throw new Error('Playwright nicht gefunden. AC_PLAYWRIGHT setzen.');
})();
const ZIEL=process.argv[2], PROFIL=process.argv[3];
const BREITE=+process.argv[4], WARTE=+process.argv[5];
const STUFEN=JSON.parse(process.argv[6]);
(async()=>{
const b=await chromium.launch(); const f=[], texte=[];
const p=await (await b.newContext({viewport:{width:BREITE,height:900}})).newPage();
p.on('pageerror',e=>f.push('JS-Fehler: '+String(e.message).slice(0,150)));
await p.addInitScript(d=>localStorage.setItem('ac_profile_v1',d), PROFIL);
await p.goto('file://'+ZIEL); await p.waitForTimeout(WARTE);
const hatNiv=await p.evaluate(()=>!!(window.AC_NIV&&window.AC_NIV.setzen));
const lies=()=>p.evaluate(()=>document.body.innerText);
if(!hatNiv){ texte.push(['ohne Stufenleiste', await lies()]); }
else for(const s of STUFEN){
  await p.evaluate(s=>window.AC_NIV.setzen(s), s);
  await p.waitForTimeout(220);
  texte.push(['Stufe '+s, await lies()]);
}
console.log(JSON.stringify({texte,hatNiv,fehler:[...new Set(f)]}));
await b.close();})().catch(e=>{ console.error(String(e&&e.message||e)); process.exit(1); });
"""


def seitentexte(ziel, breite=390, warte=800, profil=None,
                stufen=(0, 1, 2, 3, 4), zeit=240):
    """Der sichtbare Text der gebauten Seite, je Wissensstufe eine
    Lage: `[(lage, text), ...]`.

    Zweiter Rückgabewert sind die Fehler des Laufs selbst — eine
    Seite, die sich nicht zeichnen lässt, ist kein leerer Text,
    sondern ein Abbruch."""
    import pathlib
    import subprocess
    import tempfile
    # Der Pfad wandert in den Browser und muss dort absolut sein.
    ziel = pathlib.Path(ziel).resolve()
    if not ziel.exists():
        return [], ['die gebaute Seite %s gibt es nicht' % ziel.name]
    ordner = tempfile.mkdtemp(prefix='ac-text-')
    probe = pathlib.Path(ordner) / '_probe-text.js'
    probe.write_text(_PROBE_JS, encoding='utf-8')
    try:
        r = subprocess.run(
            ['node', str(probe), str(ziel),
             json.dumps(profil or PROBE_PROFIL, ensure_ascii=False),
             str(breite), str(warte), json.dumps(list(stufen))],
            capture_output=True, text=True, timeout=zeit)
        if r.returncode != 0 or not r.stdout.strip():
            letzte = ((r.stderr or r.stdout).strip().splitlines() or ['?'])[-1]
            return [], ['%s lässt sich nicht ablesen: %s'
                        % (ziel.name, letzte[:200])]
        pr = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception as e:                                # noqa: BLE001
        return [], ['%s lässt sich nicht ablesen: %s' % (ziel.name, str(e)[:200])]
    finally:
        probe.unlink(missing_ok=True)
        try:
            pathlib.Path(ordner).rmdir()
        except OSError:
            pass
    return [tuple(x) for x in pr['texte']], list(pr['fehler'])


def tadel_am_text(texte, wo='der Seite', mindestens=400):
    """Das Urteil über abgelesene Lagen — ohne Browser, damit es gegen
    feste Beispiele zu halten ist (REGELN.md 6e).

    `texte` ist `[(lage, text), ...]`. Drei Dinge schlagen an: keine
    einzige Lage; eine Lage mit (fast) keinem Text, denn eine Regel
    auf einem leeren Text prüft nichts; und eine Zahl mit Punkt."""
    if not texte:
        return ['%s hat keine einzige Lage abgelesen' % wo]
    raus = []
    for lage, text in texte:
        if len(text.strip()) < mindestens:
            raus.append('%s zeigt auf %s nur %d Zeichen Text — darauf prüft '
                        'die Zahlenregel nichts (Aufgabe 100)'
                        % (wo, lage, len(text.strip())))
            continue
        raus += pruefe_dezimalpunkte(text, '%s (%s)' % (wo, lage))
    # Die Gegenprobe: Schlägt die Regel auf dem Text dieser Seite
    # überhaupt noch an? Grün heißt sonst nur, dass heute zufällig
    # keine krumme Zahl dastand (REGELN.md 6e).
    if not pruefe_dezimalpunkte(texte[0][1] + '\nOrbis 3.00 Grad'):
        raus.append('die Zahlenregel schlägt auf dem Text von %s nicht mehr '
                    'an — dann hält sie nur, was heute zufällig nicht '
                    'dasteht' % wo)
    return raus


# ── Die festen Beispiele (REGELN.md 6e) ────────────────────────
# Der Eingang ist der Text einer gezeichneten Seite und ändert sich
# mit jedem Chart. Diese Zeilen laufen beim Import, also bevor die
# erste Seite gebaut wird.
_SATT = 'Was heute los ist, und was du damit machen kannst. ' * 12
# Was durchgehen muss: genug Text, keine krumme Zahl.
assert tadel_am_text([('Stufe 0', _SATT)]) == []
assert tadel_am_text([('Stufe 0', _SATT + ' 2,5 Grad'),
                      ('Stufe 4', _SATT + ' rund 25.800 Jahre')]) == []
# Ein Geburtsdatum in deutscher Schreibung ist ein Datum (Aufgabe 100).
assert tadel_am_text([('Stufe 0', _SATT + ' geboren am 9.3.1975')]) == []
# Was anschlagen muss: die Zahl mit Punkt — und zwar mit der Lage,
# damit die Meldung sagt, wo man nachsieht.
_z = tadel_am_text([('Stufe 0', _SATT), ('Stufe 3', _SATT + ' Orbis 1.6°')])
assert len(_z) == 1 and 'Stufe 3' in _z[0] and '1.6' in _z[0], _z
# Eine Seite, die nichts zeigt, ist kein grüner Riegel.
assert 'nur 5 Zeichen' in tadel_am_text([('Stufe 0', 'leer.')])[0]
assert tadel_am_text([]) == ['x hat keine einzige Lage abgelesen'
                             .replace('x', 'der Seite')]
# Und die Gegenprobe der Gegenprobe: Sie muss anschlagen können.
assert tadel_am_text([('Stufe 0', _SATT)], mindestens=0) == []
del _SATT, _z


def pruefe_gezeichneten_text(ziel, woher=None, mindestens=400, **kw):
    """Der eine Aufruf, den ein `bau-*.py` für Aufgabe 100 braucht:
    Seite zeichnen, Text je Wissensstufe ablesen, Urteil fällen.

    Eine Seite, die sich nicht zeichnen lässt, ist kein leerer Text,
    sondern ein Abbruch."""
    import pathlib
    wo = woher or pathlib.Path(ziel).name
    texte, raus = seitentexte(ziel, **kw)
    if raus:
        return ['%s: %s' % (wo, z) for z in raus]
    return tadel_am_text(texte, wo, mindestens)
