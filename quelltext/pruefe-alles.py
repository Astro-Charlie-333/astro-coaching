#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Baut jede Seite neu und prüft sie. Ein Kommando, eine Antwort.

    python3 pruefe-alles.py            baut alles, prüft alles
    python3 pruefe-alles.py --schnell  ohne die Rauchproben im Browser

Rückgabewert 0 heißt: alles steht. Alles andere heißt: nicht ausliefern.
Dieses Skript ist die Sicherung, auf der die tägliche Automatik aufsitzt.
"""
import pathlib, subprocess, sys, time, re, os

hier = pathlib.Path(__file__).parent.resolve()
schnell = '--schnell' in sys.argv

# Zwei Anordnungen, dasselbe Skript:
#   Arbeitsbaum — Quellordner und wiki/ liegen nebeneinander.
#   Repo        — die Quellen liegen in quelltext/, die fertigen Seiten
#                 oben, weil GitHub Pages sie dort erwartet.
# Im Repo fehlt den bau-*.py ihr Ziel. Statt jedes Skript anzufassen,
# wird quelltext/wiki auf die Repo-Wurzel gelegt — dann schreiben sie
# genau dorthin, wo die Seiten ohnehin liegen müssen.
wiki = hier / 'wiki'
if not wiki.exists() and (hier.parent / 'index.html').exists():
    try:
        os.symlink(hier.parent, wiki, target_is_directory=True)
        print(f'  (quelltext/wiki zeigt jetzt auf {hier.parent})')
    except OSError as e:
        print(f'  Konnte quelltext/wiki nicht anlegen: {e}')
        sys.exit(1)
if not wiki.exists():
    print(f'  Finde die Seiten nicht. Erwartet: {wiki}')
    sys.exit(1)

# Reihenfolge ist wichtig: die Bereiche müssen vor der Startseite
# gebaut sein, weil die Startseite deren Rechner mitnimmt.
BAUTEN = [
    ('rituale/bau.py',        'Rituale'),
    ('start/bau-start.py',    'Start'),
    ('werkstatt/bau-werkstatt.py', 'Praxis'),
    ('raeume/bau-raeume.py',  'Raeume'),
    ('mond/bau-mond.py',      'Mond'),
    ('haeuser/bau-haeuser.py', 'Haeuser'),
    ('planeten/bau-planeten.py', 'Planeten'),
    ('leitfaden/bau-leitfaden.py', 'Leitfaden'),
    ('nd/bau-nd.py',          'Verdrahtet'),
    ('baukasten/bau-baukasten.py', 'Baukasten'),
    ('rituale/bau-zauber.py', 'Zauber'),
    ('niveau/bau-reading.py', 'Reading'),
    ('karte/bau-karte.py',    'Karte'),
    ('karte/bau-tiefe.py',    'Tiefe'),
    ('bez/bau-bez.py',        'Beziehung'),
    ('oph/bau-oph.py',        'Ophiuchus'),
    ('geist/bau-geist.py',    'Geist'),
    ('dossier/bau-dossier.py','Dossier'),
    ('analyse/bau-analyse.py','Analyse'),
    ('zahlen/bau-zahlen.py',  'Zahlen'),
    ('zeit/bau-zeit.py',      'Zeiten'),
    ('bereiche/bau-bereiche.py', 'Bereiche'),
    ('monat/bau-monat.py',     'Monat'),
    ('ereignis/bau-ereignis.py', 'Ereignisse'),
    ('kern/bau-ich.py',       'Ich'),
    ('begleitung/bau-begleitung.py', 'Begleitung'),
    ('kern/bau-heute.py',     'Heute'),
    # Zuletzt: die Rauchprobe der App-Ansicht lädt die eben gebauten
    # Seiten unter einem echten Netzprotokoll und schaltet das Netz ab.
    ('app/bau-app.py',        'App'),
    # Ganz zuletzt, wenn jede Seite gebaut ist: Schriften ablegen und
    # prüfen, dass keine Seite mehr zu Google geht.
    ('schriften/bau-schriften.py', 'Schriften'),
]

print('Astro-Charlie · alles bauen und prüfen')
print('=' * 62)

fehlgeschlagen = []
t0 = time.time()
# Woran sich später erkennen lässt, welche Seite aus dem Bausystem
# kommt: Vor dem Bauen wird die Änderungszeit aller fertigen Seiten
# zurückgestellt. Was ein bau-*.py danach schreibt, ist frisch; was
# von Hand neben dem System liegt, bleibt alt. Nur die Zeitangabe
# wird angefasst, kein Inhalt.
gebaut_ab = t0 - 1.0
zeitstempel_gesetzt = True
for s in (hier / 'wiki').glob('*.html'):
    try:
        os.utime(s, (gebaut_ab - 10, gebaut_ab - 10))
    except OSError:
        zeitstempel_gesetzt = False

for pfad, name in BAUTEN:
    p = hier / pfad
    if not p.exists():
        print(f'  {name:<12} ÜBERSPRUNGEN (fehlt: {pfad})')
        continue
    t1 = time.time()
    r = subprocess.run([sys.executable, str(p)], capture_output=True,
                       text=True, cwd=str(hier))
    dauer = time.time() - t1
    if r.returncode == 0:
        print(f'  {name:<12} ok      {dauer:5.1f}s')
    else:
        print(f'  {name:<12} FEHLER  {dauer:5.1f}s')
        for zeile in (r.stdout + r.stderr).strip().splitlines():
            if zeile.strip().startswith('✗') or 'FEHLER' in zeile:
                print(f'      {zeile.strip()}')
        fehlgeschlagen.append(name)

print('-' * 62)

# ── Querprüfungen über alle fertigen Seiten ───────────────────
seiten = sorted(wiki.glob('*.html'))
print(f'  {len(seiten)} Seiten in wiki/')

# 1 · tote Verweise
vorhanden = {s.name for s in seiten}
tot = {}
for s in seiten:
    t = s.read_text(encoding='utf-8', errors='replace')
    for href in set(re.findall(r'href="([a-z0-9._-]+\.html)"', t)):
        if href not in vorhanden:
            tot.setdefault(href, []).append(s.name)
if tot:
    print(f'  {len(tot)} tote Verweise:')
    for z, von in sorted(tot.items())[:8]:
        print(f'      {z}  ←  {", ".join(von[:3])}')
    fehlgeschlagen.append('tote Verweise')
else:
    print('  keine toten Verweise')

# 2 · die vier Türen
# Schritt 2 aus ENTWURF-NEUE-SEITE.md: Start · Dein Bild · Jetzt · Wissen.
# Vorher stand hier nur ein Bericht mit dem Vermerk „Keine harte
# Fehlermeldung", weil die Navigationen tatsächlich auseinanderliefen.
# Seit dem Umbau sind alle gleich — also wird es ab jetzt geprüft. Was
# einmal aufgeräumt ist und nicht geprüft wird, läuft wieder
# auseinander (REGELN.md 6c).
#
# Bereiche und Profile sind absichtlich nicht dabei. Beide bleiben
# erreichbar: aus dem Text heraus, und wer kein Profil hat, bekommt auf
# „Jetzt" und „Dein Bild" einen eigenen Hinweis mit Link darauf. Die
# Prüfung darunter hält genau das fest.
TUEREN = (('start.html', 'Start'), ('uebersicht.html', 'Dein Bild'),
          ('index.html', 'Jetzt'), ('wissen.html', 'Wissen'))
abweichend = []
for s in seiten:
    t = s.read_text(encoding='utf-8', errors='replace')
    m = re.search(r'<nav class="ac-nav">(.*?)</nav>', t, re.S)
    if not m:
        continue
    paare = tuple(re.findall(r'href="([a-z0-9._-]+\.html)"[^>]*>([^<]*)</a>',
                             m.group(1)))
    if paare != TUEREN:
        abweichend.append((s.name, paare))
if abweichend:
    print(f'  {len(abweichend)} Seiten mit abweichender Navigation:')
    for name, paare in abweichend[:8]:
        print(f'      {name}: ' + ' · '.join(w for _, w in paare))
    fehlgeschlagen.append('Navigation weicht ab')
else:
    print('  vier Türen, überall dieselben')

# 2a · und ein Weg zum Profil, obwohl es nicht mehr im Menü steht
# Ohne Geburtsdaten ist das ganze Werkzeug leer. Solange „Profile" im
# Menü stand, war der Weg dahin selbstverständlich; jetzt hängt er an
# einem Hinweis im Text, und der muss auf den beiden Seiten stehen, auf
# denen jemand ohne Profil landet. Dass der Weg auch MIT Profil sichtbar
# ist, prüfen die Rauchproben in bau-heute.py und bau-ich.py (17.11.:
# vorher gab es ihn nur im Leerzustand, und Mandy fand keinen).
ohne_weg = []
for name in ['index.html', 'uebersicht.html']:
    p = wiki / name
    if not p.exists():
        continue
    t = p.read_text(encoding='utf-8', errors='replace')
    nav = re.search(r'<nav class="ac-nav">.*?</nav>', t, re.S)
    ohne_nav = t.replace(nav.group(0), '') if nav else t
    if 'profile.html' not in ohne_nav:
        ohne_weg.append(name)
if ohne_weg:
    print('  KEIN WEG ZUM PROFIL auf: ' + ', '.join(ohne_weg))
    print('      (Profile steht nicht mehr im Menü — der Hinweis im Text')
    print('       ist damit der einzige Weg dorthin und muss bleiben)')
    fehlgeschlagen.append('kein Weg zum Profil')
else:
    print('  der Weg zum Profil steht im Text, nicht nur im Menü')

# 2b · die Leiste sieht überall gleich aus
# Beim Umbau auf vier Türen kam heraus: Die 108 Handarbeitsseiten
# tragen jede eine eingefrorene Kopie von basis.css. Eine Änderung dort
# erreicht nur die gebauten Seiten — die Leiste lief deshalb auf den
# alten Seiten anders um als auf den neuen, und das fiel niemandem auf,
# weil es niemand verglichen hat. Geprüft wird an der schmalsten
# Regel, weil genau die zuletzt dazukam.
MARKE = '.ac-nav{margin-left:0;width:100%'
alte_leiste = [s.name for s in seiten
               if '.ac-leiste{' in s.read_text(encoding='utf-8', errors='replace')
               and MARKE not in s.read_text(encoding='utf-8', errors='replace')]
if alte_leiste:
    print(f'  {len(alte_leiste)} SEITEN MIT ALTER LEISTE:')
    for z in alte_leiste[:8]:
        print(f'      {z}')
    print('      (jede Handarbeitsseite hat ihre eigene Kopie von basis.css —')
    print('       eine Änderung dort muss bei allen nachgezogen werden)')
    fehlgeschlagen.append('Leiste läuft auseinander')
else:
    print('  die Leiste ist auf allen Seiten dieselbe')

# 2c · „Mein Profil" steht fest in der Leiste
# Mandy am 17.11.: „finde es noch zu krass unübersichtlich mit wo das
# profil ist." Seit dem 18.11. steht es auf jeder Seite mit Leiste an
# derselben Stelle, direkt nach den vier Türen — keine fünfte Tür,
# sondern das eigene Profil. Geprüft wird Markup und Regel, weil die
# Handarbeitsseiten ihre eigene Kopie von basis.css tragen.
ohne_ich = []
for s in seiten:
    t = s.read_text(encoding='utf-8', errors='replace')
    if '<nav class="ac-nav">' not in t:
        continue
    if not re.search(r'</nav><a class="ac-ich( ist)?" href="profile\.html"[^>]*>Mein Profil</a>', t) \
            or '.ac-ich{flex:none' not in t or '.ac-ich{order:2' not in t:
        ohne_ich.append(s.name)
if ohne_ich:
    print(f'  {len(ohne_ich)} Seiten ohne „Mein Profil" in der Leiste: ' + ', '.join(ohne_ich[:8]))
    fehlgeschlagen.append('„Mein Profil" fehlt in der Leiste')
else:
    print('  „Mein Profil" steht auf jeder Seite an derselben Stelle')

# 2b · die Startseite heißt „Jetzt"
# Am 28.10. umbenannt: Sie hieß „Heute" und zeigte zehn Tage — der Name
# hat gelogen (ENTWURF-JETZT.md Abschnitt 1). Weil die Navigation in
# jeder Seite von Hand steht, wäre „überall oder gar nicht" sonst eine
# Sache des Erinnerns. REGELN.md Abschnitt 6c: Was verlässlich sein
# soll, gehört in die Maschine.
falsch_benannt = []
for s in seiten:
    t = s.read_text(encoding='utf-8', errors='replace')
    m = re.search(r'<nav class="ac-nav">(.*?)</nav>', t, re.S)
    if not m:
        continue
    b = re.search(r'href="index\.html"[^>]*>([^<]*)</a>', m.group(1))
    if b and b.group(1).strip() != 'Jetzt':
        falsch_benannt.append(f'{s.name}: „{b.group(1).strip()}"')
if falsch_benannt:
    print(f'  {len(falsch_benannt)} Seiten nennen die Startseite anders als „Jetzt":')
    for z in falsch_benannt[:8]:
        print(f'      {z}')
    fehlgeschlagen.append('Startseite heißt nicht überall „Jetzt"')
else:
    print('  die Startseite heißt überall „Jetzt"')

# 3 · nichts Privates ist ausgeliefert
#     Keine nackten Zahlen prüfen: "1180" ist auch eine CSS-Breite, und ein
#     Wächter, der täglich grundlos anschlägt, wird nach einer Woche ignoriert.
#     Geprüft wird auf Dinge, die nur in privaten Dateien vorkommen können.
PRIVAT = ['saat.json', 'orga/', 'strategie/', 'schuss.js',
          'Nettoeinkommen', 'Vertragsnummer', 'Vermieter']
durchgesickert = []
for s in seiten:
    if s.name in ('niko-reading.html',):      # liegt bewusst nur lokal
        continue
    t = s.read_text(encoding='utf-8', errors='replace')
    for g in PRIVAT:
        if g in t:
            durchgesickert.append(f'{s.name}: {g}')
    # Mandys Geburtsdaten dürfen nirgends fest im Quelltext stehen
    if re.search(r'\b1987\b', t) and re.search(r'08:58|8:58', t):
        durchgesickert.append(f'{s.name}: Geburtsdaten fest verdrahtet')
if durchgesickert:
    print('  PRIVATES IN AUSGELIEFERTEN SEITEN:')
    for d in durchgesickert[:6]:
        print(f'      {d}')
    fehlgeschlagen.append('Privates durchgesickert')
else:
    print('  nichts Privates in wiki/')

# 4 · keine festverdrahteten Pfade in den Quellen
#     Fehlerklasse: ein Skript, das den Ort der Arbeitskopie kennt, läuft
#     nur auf dem Rechner, auf dem es geschrieben wurde. Verschiebt jemand
#     die Kopie oder klont sie neu, bricht die Prüfung — und sie bricht an
#     einer Stelle, die nichts mit der Änderung zu tun hat.
#     Erlaubt bleiben Orte, die zur Maschine und nicht zur Arbeitskopie
#     gehören: /opt (das mitgelieferte Werkzeug), /tmp, /usr.
#     Die Namen werden zusammengesetzt, damit diese Prüfung nicht sich
#     selbst meldet.
#     Nur die Orte, an denen eine Arbeitskopie wirklich liegt. Nach
#     Laufwerksbuchstaben wird nicht gesucht: "r:\s" ist in einem
#     Python-Muster alltäglich, und ein Wächter, der grundlos
#     anschlägt, wird nach einer Woche ignoriert.
HEIMATORTE = ['home', 'Users', 'root', 'mnt', 'media', 'var/folders']
HEIMATPFAD = re.compile('|'.join('/' + o + '/' for o in HEIMATORTE))
ENDUNGEN = ('.py', '.js', '.html', '.css')
verdrahtet = []
for q in sorted(hier.rglob('*')):
    if q.is_symlink() or not q.is_file() or q.suffix not in ENDUNGEN:
        continue
    if wiki in q.parents or q.name.startswith('_probe-'):
        continue
    for nr, zeile in enumerate(q.read_text(encoding='utf-8', errors='replace').splitlines(), 1):
        m = HEIMATPFAD.search(zeile)
        if m:
            verdrahtet.append(f'{q.relative_to(hier)}:{nr}  {m.group(0)}…')
if verdrahtet:
    print('  FESTVERDRAHTETE PFADE IM QUELLTEXT:')
    for d in verdrahtet[:8]:
        print(f'      {d}')
    print('      (ein Pfad zur Arbeitskopie gehört nicht in den Quelltext —')
    print('       stattdessen __dirname bzw. pathlib.Path(__file__).parent)')
    fehlgeschlagen.append('festverdrahtete Pfade')
else:
    print('  keine festverdrahteten Pfade')

# 5 · jede ausgelieferte Seite hat einen Ursprung
#     Fehlerklasse: eine Seite, die neben dem Bausystem von Hand
#     gepflegt wird. Genau so ist der Monatsbericht dünn geblieben —
#     kein Bauskript erzeugte ihn, also verbesserte ihn auch niemand,
#     und er trug eine eigene Himmelsrechnung mit sich herum.
#     Ab jetzt muss jede Seite in wiki/ entweder gerade neu gebaut
#     worden sein oder unten als bekannte Handarbeit stehen. Eine
#     neue Seite von Hand kommt nicht mehr unbemerkt herein.
#     Die Liste soll schrumpfen: wandert eine Seite ins Bausystem,
#     wird ihr Eintrag gestrichen — das erzwingt die zweite Prüfung
#     darunter von selbst.
HANDARBEIT = {
    'achsen.html', 'angebote-struktur.html', 'ankommen.html',
    'aspekt-muster.html', 'aspekte-lesen.html', 'aspekte.html',
    'asteroiden.html', 'astrokartographie.html',
    'bausteine.html', 'bazi.html', 'berufe.html', 'briefing.html',
    'chart-lesen.html', 'chart-rechner.html', 'coaching-verbinden.html',
    'coaching.html', 'dating-muster.html',
    'element-mix.html', 'erinnerung.html', 'faden.html',
    'finsternisse.html', 'fragen-schatzkiste.html', 'glossar.html',
    'grade.html', 'grenzen.html', 'grundlagen.html',
    'haltung-ethik.html', 'haltung.html',
    'herrscher.html', 'kleine-punkte.html', 'klientinnen-fragen.html',
    'konzept-plattform.html', 'learning-seite.html',
    'lebens-kompass.html', 'lilith-arbeit.html',
    'linien-lesen.html', 'mein-chart.html',
    'menschen-lesen.html', 'methoden.html', 'mondknoten-coaching.html',
    'mondknoten.html', 'orbis-gewichtung.html',
    'organizer.html',
    'profektionen.html', 'profil-ansicht.html', 'profile.html',
    'quiz.html', 'raeume.html',                         'reading-ablauf.html', 'reading-gespraech.html', 'retrograde.html',
    'ruhe-schlaf.html', 'sekte.html', 'siderisch.html',
    'solar-return-light.html', 'solar-return-vertiefung.html',
    'spannungskarte.html', 'timing.html', 'tool.html',
    'ueber-mich-vorlage.html', 'uebungscharts.html', 'vorschau.html',
    'weg.html', 'werkzeuge.html', 'wissen.html', 'zeichen.html',
    'zeitqualitaet.html',
}
frisch    = {s.name for s in seiten if s.stat().st_mtime > gebaut_ab}
herrenlos = sorted({s.name for s in seiten} - frisch - HANDARBEIT)
veraltet  = sorted(HANDARBEIT & frisch)
print(f'  {len(frisch)} Seiten gebaut, {len(HANDARBEIT)} noch Handarbeit')
if not zeitstempel_gesetzt:
    print('  Änderungszeiten nicht setzbar — der Ursprung der Seiten')
    print('  ist hier nicht prüfbar.')
    fehlgeschlagen.append('Ursprung nicht prüfbar')
if herrenlos:
    print('  SEITEN OHNE URSPRUNG:')
    for s in herrenlos[:8]:
        print(f'      {s}')
    print('      (eine Seite gehört in ein bau-*.py — oder, wenn sie')
    print('       vorerst von Hand bleibt, in HANDARBEIT in dieser Datei)')
    fehlgeschlagen.append('Seiten ohne Ursprung')
if veraltet:
    print('  IN HANDARBEIT, OBWOHL GEBAUT: ' + ', '.join(veraltet[:8]))
    print('      (die Seite kommt jetzt aus dem Bausystem — Eintrag streichen)')
    fehlgeschlagen.append('HANDARBEIT veraltet')

# 6 · es gibt genau eine Himmelsrechnung
#     Fehlerklasse: eine zweite Kopie der Engine. Solange sie gleich
#     ist, fällt sie nicht auf; sobald eine davon gepflegt wird,
#     rechnen zwei Seiten verschieden und niemand sieht, warum.
#     Erlaubt ist deshalb nur, was Zeichen für Zeichen mit
#     rituale/engine.js übereinstimmt.
ENGINE = hier / 'rituale' / 'engine.js'
engine_text = ENGINE.read_text(encoding='utf-8')
#     Die Namen werden zusammengesetzt, damit diese Prüfung nicht
#     sich selbst meldet.
KERN = tuple('function ' + n for n in
             ('helio', 'sunLon', 'moonLon', 'placidus'))
zweite = []
for q in sorted(hier.rglob('*')):
    if q.is_symlink() or not q.is_file() or q.suffix not in ('.js', '.html', '.py'):
        continue
    if wiki in q.parents or q == ENGINE or q.name.startswith('_probe-'):
        continue
    t_ = q.read_text(encoding='utf-8', errors='replace')
    if all(k in t_ for k in KERN) and t_ != engine_text:
        zweite.append(str(q.relative_to(hier)))
if zweite:
    print('  ZWEITE HIMMELSRECHNUNG:')
    for z in zweite[:8]:
        print(f'      {z}')
    print('      (gerechnet wird gegen rituale/engine.js — eine Kopie,')
    print('       die abweicht, lässt zwei Seiten verschieden rechnen)')
    fehlgeschlagen.append('zweite Himmelsrechnung')
else:
    print('  eine Himmelsrechnung, keine abweichende Kopie')

# 6b · die Bausteine am Wurzelort aus ihrer Quelle erneuern
#      Am 28.10. hat Prüfung 7 genau das gefunden, wofür sie
#      geschrieben wurde: himmel.js war in quelltext/ geändert und
#      oben alt. Die Prüfung war richtig — nur ist „daran denken,
#      die Datei zu kopieren" keine Automatik (REGELN.md 6c).
#      Also kopiert der Bau sie jetzt, und Prüfung 7 bleibt als
#      Netz für den Fall, dass jemand oben von Hand ändert.
erneuert = []
for oben_js in sorted(wiki.glob('*.js')):
    if oben_js.is_symlink():
        continue
    quellen = [q for q in hier.rglob(oben_js.name)
               if q.is_file() and not q.is_symlink() and wiki not in q.parents]
    if len(quellen) == 1 and quellen[0].read_bytes() != oben_js.read_bytes():
        oben_js.write_bytes(quellen[0].read_bytes())
        erneuert.append(oben_js.name)
if erneuert:
    print('  aus der Quelle erneuert: ' + ', '.join(erneuert))

# 7 · die Bausteine am Wurzelort und ihre Quelle sind gleich
#     Fehlerklasse: eine Datei liegt zweimal — einmal in quelltext/
#     als Quelle, einmal oben, wo die Seiten sie wirklich laden.
#     Niemand kopiert sie, also wird eine Änderung an der Quelle
#     stillschweigend nicht ausgeliefert, und umgekehrt überlebt
#     eine Änderung oben den nächsten Blick in die Quelle nicht.
#     Heute aufgefallen an niveau.js und wortwahl.js: beide liegen
#     doppelt, beide sind noch gleich.
doppelt = []
for oben_js in sorted(wiki.glob('*.js')):
    if oben_js.is_symlink():
        continue
    quellen = [q for q in hier.rglob(oben_js.name)
               if q.is_file() and not q.is_symlink() and wiki not in q.parents]
    for q in quellen:
        if q.read_bytes() != oben_js.read_bytes():
            doppelt.append(f'{oben_js.name}  ≠  {q.relative_to(hier)}')
if doppelt:
    print('  ZWEI FASSUNGEN DERSELBEN DATEI:')
    for d in doppelt[:8]:
        print(f'      {d}')
    print('      (die Seiten laden die Fassung oben; eine abweichende')
    print('       Quelle in quelltext/ wird nie ausgeliefert)')
    fehlgeschlagen.append('zwei Fassungen derselben Datei')
else:
    print('  keine abweichende Zweitfassung am Wurzelort')

# 8 · es gibt genau eine Liste der zehn Lebensbereiche
#     Fehlerklasse wie bei der Himmelsrechnung: solange zwei Kopien
#     gleich sind, fällt nichts auf; sobald eine gepflegt wird,
#     zeigen zwei Seiten verschiedene Bereiche.
LISTE = hier / 'bereiche' / 'lebensbereiche.js'
zuordnung = re.compile(r"name:'[^']*',\s*haeuser:\s*\[")
zweite_liste = []
for q in sorted(hier.rglob('*')):
    if q.is_symlink() or not q.is_file() or q.suffix not in ('.js', '.py'):
        continue
    if wiki in q.parents or q == LISTE or q.name.startswith('_probe-'):
        continue
    if zuordnung.search(q.read_text(encoding='utf-8', errors='replace')):
        zweite_liste.append(str(q.relative_to(hier)))
if not LISTE.exists():
    print('  bereiche/lebensbereiche.js fehlt — die zehn Bereiche haben')
    print('  keine gemeinsame Quelle mehr')
    fehlgeschlagen.append('Bereichsliste fehlt')
elif zweite_liste:
    print('  ZWEITE LISTE DER LEBENSBEREICHE:')
    for z in zweite_liste[:8]:
        print(f'      {z}')
    print('      (die zehn Bereiche stehen allein in')
    print('       bereiche/lebensbereiche.js)')
    fehlgeschlagen.append('zweite Bereichsliste')
else:
    print('  eine Liste der Lebensbereiche')

# 9 · wer die Bereiche zeigt, lässt sie auch wählen
#     Fehlerklasse: eine Seite nimmt die zehn Bereiche, zeigt aber
#     keine Auswahl — dann gilt die Auswahl eben doch nur für
#     manche Seiten, und das ist genau die Zersplitterung, die
#     PRODUKT.md Abschnitt 4 ausschließt.
ohne_wahl = []
for s in seiten:
    t = s.read_text(encoding='utf-8', errors='replace')
    if 'AC_LB' not in t:
        continue
    if 'id="berwahl"' not in t or 'AC_WAHL' not in t:
        ohne_wahl.append(s.name)
if ohne_wahl:
    print('  SEITEN MIT BEREICHEN, ABER OHNE AUSWAHL:')
    for s in ohne_wahl[:8]:
        print(f'      {s}')
    print('      (die Auswahl gilt plattformweit — eine Seite, die die')
    print('       Bereiche zeigt, muss sie auch wählen lassen)')
    fehlgeschlagen.append('Bereiche ohne Auswahl')
else:
    print('  jede Seite mit Bereichen lässt sie auch wählen')

# 10 · jede gebaute Seite bindet die App-Ansicht ein
#      Fehlerklasse: eine Seite, die das Manifest nicht nennt. Auf dem
#      Telefon fällt das nicht auf — die Seite sieht aus wie immer, nur
#      lässt sie sich von dort aus nicht installieren und bleibt nach
#      einem Verbindungsabbruch leer. Geprüft wird am Ergebnis, nicht in
#      den sechzehn Bauskripten: die Zeilen stehen in app/app-kopf.html,
#      und jede gebaute Seite muss genau diesen Block tragen. Wer eine
#      neue Seite baut und ihn vergisst, kommt hier nicht durch.
#      Die Handarbeitsseiten haben keine Quelle, in die er gehörte — sie
#      sind so lange ausgenommen, wie sie auf der Liste oben stehen, und
#      die Liste soll schrumpfen.
APP_KOPF = hier / 'app' / 'app-kopf.html'
if not APP_KOPF.exists():
    print('  app/app-kopf.html fehlt — die Seiten haben keine gemeinsame')
    print('  Quelle für Manifest und Zwischenspeicher mehr')
    fehlgeschlagen.append('app-kopf.html fehlt')
else:
    block = APP_KOPF.read_text(encoding='utf-8').strip()
    ohne_app, halb = [], []
    for s in seiten:
        if s.name in HANDARBEIT:
            continue
        t = s.read_text(encoding='utf-8', errors='replace')
        if block in t:
            continue
        (halb if 'rel="manifest"' in t else ohne_app).append(s.name)
    # Jede Datei, auf die der gemeinsame Kopf und das Manifest zeigen,
    # muss oben liegen. Ein Symbol, das fehlt, bleibt sonst still.
    gebraucht = set(re.findall(r'(?:href|src)="([a-z0-9._-]+)"', block))
    man = wiki / 'manifest.webmanifest'
    if man.exists():
        import json as _json
        try:
            mm = _json.loads(man.read_text(encoding='utf-8'))
            gebraucht |= {i.get('src', '') for i in mm.get('icons', [])}
            gebraucht |= {mm.get('start_url', '')}
        except ValueError:
            fehlgeschlagen.append('Manifest ist kein lesbares JSON')
    gebraucht |= {'manifest.webmanifest', 'sw.js', 'app-start.js', 'offline.html'}
    fehlende = sorted(n for n in gebraucht if n and not (wiki / n).exists())
    if ohne_app:
        print(f'  {len(ohne_app)} GEBAUTE SEITEN OHNE APP-ANSICHT:')
        for s in ohne_app[:8]:
            print(f'      {s}')
        print('      (die Zeilen stehen in app/app-kopf.html — ein bau-*.py')
        print('       setzt sie mit einer Zeile vor dem Schreiben ein)')
        fehlgeschlagen.append('Seiten ohne App-Ansicht')
    if halb:
        print('  SEITEN MIT HALBEM APP-KOPF: ' + ', '.join(halb[:8]))
        print('      (der Block in app/app-kopf.html gilt ganz oder nicht —')
        print('       eine eigene Fassung je Seite läuft wieder auseinander)')
        fehlgeschlagen.append('halber App-Kopf')
    if fehlende:
        print('  DIE APP-ANSICHT VERWEIST INS LEERE: ' + ', '.join(fehlende[:8]))
        fehlgeschlagen.append('App-Ansicht verweist ins Leere')
    if not ohne_app and not halb and not fehlende:
        anzahl = len([s for s in seiten if s.name not in HANDARBEIT])
        print(f'  alle {anzahl} gebauten Seiten binden die App-Ansicht ein')

# 11 · kein Maschinenraum im Titel einer Raumseite
#     Fehlerklasse: Eine Seite nennt oben, woraus sie gerechnet ist,
#     statt wovon sie handelt. Auf den Karten der Räume stand bis
#     heute "2. Haus, Venus, Saturn, Lilith" unter dem Namen — genau
#     das, was REGELN.md Abschnitt 2 verbietet: Eine Seite spricht
#     darüber, WAS passiert, nicht darüber, woran man es abliest.
#     Die Räume sind Handarbeit, haben also kein bau-*.py, das das
#     prüfen könnte. Deshalb steht die Prüfung hier.
#     Geprüft wird nur, was im Markup wirklich oben steht: Titel,
#     Überschriften und die Titelzeilen einer Raumkarte. Was in
#     ac-tech wartet, darf die Mechanik nennen — es ist ja der Ort
#     dafür. Skripte und Stil bleiben außen vor: dort entstehen die
#     Fachbegriffe für die Wartemarken.
#     Die Wortliste liegt bewusst klein und nur hier. Dieselbe Liste
#     steht heute in sechs bau-*.py je für ihren Ordner — das
#     zusammenzulegen ist eine eigene Aufgabe und steht in AUFGABEN.md.
MASCHINE = (
    ['Sonne', 'Mond', 'Merkur', 'Venus', 'Mars', 'Jupiter', 'Saturn',
     'Uranus', 'Neptun', 'Pluto', 'Lilith', 'Chiron', 'Mondknoten']
    + ['Haus', 'Häuser', 'Hauses', 'Aszendent', 'Deszendent', 'Radix',
       'MC', 'IC', 'Orbis', 'Orben', 'rückläufig', 'winkelhaft']
    + ['Aspekt', 'Aspekte', 'Konjunktion', 'Opposition', 'Quadrat',
       'Trigon', 'Sextil']
    + ['Widder', 'Stier', 'Zwillinge', 'Krebs', 'Löwe', 'Jungfrau',
       'Waage', 'Skorpion', 'Schütze', 'Steinbock', 'Wassermann', 'Fische']
)
# Zwei Stellen werden angesehen, und nur diese zwei: die
# Überschriften einer Seite und alles, was auf einer Raumkarte steht.
# Ein Fließtext weiter unten darf Fachbegriffe erklären, das ist sein
# Zweck. Die Karte wird als Ganzes geprüft und nicht nach
# Klassennamen: Sonst heißt die nächste Zeile anders und ist wieder
# ungeprüft — genau so kam „2. Haus, Venus, Saturn, Lilith" dorthin.
UEBERSCHRIFT = re.compile(r'<(h1|h2|h3|title)\b([^>]*)>(.*?)</\1>'
                          r'|<div\b([^>]*\bclass="rm-frage[^"]*"[^>]*)>(.*?)</div>',
                          re.S)
RAUMKARTE = re.compile(r'<a\b[^>]*class="rk\b[^"]*"[^>]*>(.*?)</a>', re.S)
WARTET = re.compile(r'<([a-z]+)\b[^>]*\bclass="[^"]*\bac-tech\b[^"]*"[^>]*>.*?</\1>', re.S)

def klartext(roh):
    """Was ein Mensch von diesem Stück Markup wirklich zu sehen bekommt."""
    s = re.sub(r'<[^>]*>', ' ', roh or '')
    for ent, zeichen in (('&amp;', '&'), ('&nbsp;', ' '), ('&bdquo;', '„'),
                         ('&ldquo;', '"'), ('&middot;', '·'), ('&uuml;', 'ü'),
                         ('&auml;', 'ä'), ('&ouml;', 'ö'), ('&mdash;', '—'),
                         ('&amp;rarr;', '→'), ('&rarr;', '→')):
        s = s.replace(ent, zeichen)
    return re.sub(r'\s+', ' ', s).strip()

def maschinenwort(text):
    for w in MASCHINE:
        if re.search(r'(?<![A-Za-zÄÖÜäöüß])' + re.escape(w)
                     + r'(?![A-Za-zÄÖÜäöüß])', text):
            return w
    return None

raumseiten = [s for s in seiten
              if s.name == 'raeume.html' or s.name.startswith('raum-')]
maschinentitel, ohne_marke = [], []
for s in raumseiten:
    roh = s.read_text(encoding='utf-8', errors='replace')
    ohne = re.sub(r'<(script|style)\b.*?</\1>', ' ', roh, flags=re.S)
    stellen = []
    for m in UEBERSCHRIFT.finditer(ohne):
        attr = (m.group(2) or '') + (m.group(4) or '')
        if 'ac-tech' in attr:          # wartet an der richtigen Stelle
            continue
        stellen.append(m.group(3) if m.group(3) is not None else m.group(5))
    # Auf einer Karte zählt alles, was nicht wartet.
    for m in RAUMKARTE.finditer(ohne):
        stellen.append(WARTET.sub(' ', m.group(1)))
    for stelle in stellen:
        klar = klartext(stelle)
        w = maschinenwort(klar)
        if w:
            maschinentitel.append(f'{s.name}: „{klar[:60]}" ({w})')
    # Und was wartet, muss auch wirklich warten. Zwei Wege, auf denen
    # eine Wartemarke nichts bewirkt: ohne data-ab hängt sie an einer
    # einzigen Stilregel, und ohne niveau.js gibt es gar keine Regel —
    # dann steht die Mechanik wieder offen da, obwohl im Markup alles
    # richtig aussieht.
    for m in re.finditer(r'<[a-z]+\b([^>]*\bclass="[^"]*\bac-tech\b[^"]*"[^>]*)>', ohne):
        if 'data-ab' not in m.group(1):
            ohne_marke.append(f'{s.name}: ac-tech ohne data-ab')
    if 'ac-tech' in ohne and 'niveau.js' not in roh:
        ohne_marke.append(f'{s.name}: Wartemarken, aber niveau.js fehlt')
if maschinentitel:
    print('  MASCHINENRAUM IM TITEL EINER RAUMSEITE:')
    for d in maschinentitel[:8]:
        print(f'      {d}')
    print('      (eine Seite sagt oben, WAS passiert — woran man es')
    print('       abliest, wartet in ac-tech mit data-ab="2")')
    fehlgeschlagen.append('Maschinenraum im Titel')
elif ohne_marke:
    print('  WARTEMARKE OHNE STUFE:')
    for d in sorted(set(ohne_marke))[:8]:
        print(f'      {d}')
    print('      (ac-tech verbirgt sich nur über eine einzige Stilregel —')
    print('       data-ab="2" sagt, ab welcher Stufe es erscheint)')
    fehlgeschlagen.append('ac-tech ohne data-ab')
else:
    print(f'  {len(raumseiten)} Raumseiten ohne Maschinenraum im Titel')

# 12 · die Tafel der fünf Aspekte steht nur an den eingetragenen Stellen
# Aufgabe 5 vom 29.10.: Zwei Seiten erklärten dieselben fünf Winkel,
# mit verschiedenen Worten und verschiedenen Beispielen. Wer beide
# liest, lernt nicht mehr, sondern zweifelt — und beim nächsten
# Umschreiben wandert nur eine der beiden mit.
#
# Ob zwei Texte dasselbe sagen, kann keine Prüfung entscheiden. Was
# sie kann: die Stellen festhalten, an denen die fünf Winkel
# überhaupt ausgelegt werden dürfen, und jede weitere auffallen
# lassen. Dieselbe Bauart wie HANDARBEIT oben: die Liste bricht in
# beide Richtungen — eine neue Seite mit der Tafel ist ein Fehler,
# und eine eingetragene Seite, die sie verloren hat, auch. Dann
# steht hier nie eine Liste, die nichts mehr beschreibt.
ASPEKTNAMEN = ['Konjunktion', 'Sextil', 'Quadrat', 'Trigon', 'Opposition']
ASPEKTGRADE = ['0°', '60°', '90°', '120°', '180°']
TAFEL_ERLAUBT = {
    # die Lektion: was die fünf Winkel sind, mit Beispielen und Spielraum
    'aspekte.html',
    # das Nachschlagewerk: nur Winkel und Farbe, damit man die Linien
    # im Chart zuordnen kann — die Bedeutung steht auf aspekte.html
    'aspekte-lesen.html',
    # das Wörterbuch: eine Zeile je Begriff, wie für jeden anderen auch
    'glossar.html',
}
mit_tafel = set()
for s_ in seiten:
    t = s_.read_text(encoding='utf-8', errors='replace')
    t = re.sub(r'<(script|style)\b.*?</\1>', ' ', t, flags=re.S)
    klar = re.sub(r'<[^>]+>', ' ', t)
    if (all(n in klar for n in ASPEKTNAMEN)
            and all(g in klar for g in ASPEKTGRADE)):
        mit_tafel.add(s_.name)
neu_tafel = sorted(mit_tafel - TAFEL_ERLAUBT)
weg_tafel = sorted(TAFEL_ERLAUBT - mit_tafel)
if neu_tafel:
    print('  NOCH EINE SEITE LEGT DIE FÜNF WINKEL AUS:')
    for d in neu_tafel[:8]:
        print(f'      {d}')
    print('      (die Winkel werden einmal erklärt — auf aspekte.html.')
    print('       Soll es wirklich eine weitere Stelle sein, gehört sie')
    print('       mit einem Satz Begründung in TAFEL_ERLAUBT)')
    fehlgeschlagen.append('zweite Aspekttafel')
elif weg_tafel:
    print('  EINGETRAGENE ASPEKTTAFEL FEHLT:')
    for d in weg_tafel:
        print(f'      {d}')
    print('      (steht in TAFEL_ERLAUBT, trägt die Tafel aber nicht mehr —')
    print('       dann gehört der Eintrag heraus)')
    fehlgeschlagen.append('Aspekttafel verschwunden')
else:
    print(f'  die fünf Winkel an {len(mit_tafel)} eingetragenen Stellen')

# 13 · wie weit die Anzeigen aus dem Satzgeschäft heraus sind
# Aufgabe 43 vom 7.11.: Aufgabe 34 („in dieser Anzeige steht kein
# Satz") und Aufgabe 38 („die Anzeige schreibt ‚dein' nicht selbst")
# verlangen beide, dass *jede* der zweiundzwanzig Anzeigen eine
# Prüfung besteht. Zusammen sind das über 1300 Zeichenketten — kein
# Tageswerk, und eine halb umgezogene Anzeige liefert nicht aus.
# Deshalb sind beide Aufgaben je Anzeige zerlegt (AUFGABEN.md).
#
# Diese Prüfung ist die Liste dazu, und sie steht hier statt in
# AUFGABEN.md, weil eine Liste in einem Dokument driftet
# (REGELN.md 6c: was verlässlich sein soll, gehört in die Maschine).
# Sie bricht in beide Richtungen, dieselbe Bauart wie HANDARBEIT:
#
#   mehr als eingetragen → eine Anzeige hat Text dazubekommen,
#                          den niemand gesehen hat
#   weniger             → eine Anzeige ist weitergekommen, der
#                          Eintrag beschreibt sie nicht mehr
#
# So kann die Liste nur schrumpfen, und wie weit es ist, steht nicht
# in einem Satz, sondern wird bei jedem Lauf nachgezählt. Ist eine
# Zeile auf (0, 0), gehört in das `bau-*.py` dieser Anzeige der
# dauerhafte Riegel (`pruefwerk.pruefe_anzeige_satzfrei` und
# `pruefwerk.pruefe_anzeige_ohne_dein`) — danach fällt die Zeile hier
# weg. `bereich-app.js` hat ihn seit dem 7.11.
sys.path.insert(0, str(hier / 'rituale'))
import pruefwerk
ANZEIGEN = {
    # Anzeige                      (Sätze, „dein" von Hand)
    # haeuser ist am 2026-11-11 von allein gesunken, ohne dass es
    # jemand angefasst hat: Die Regel hat gelernt, dass
    # (prefers-reduced-motion: reduce) eine Medienabfrage ist und
    # kein Satz (Aufgabe 50). zeit und karte ebenso am 2026-11-12:
    # „zt-bt zt-gly" ist eine Klassenliste (Aufgabe 51) — und danach
    # ganz heruntergezogen, zeit am 2026-11-14 (Aufgabe 53), karte am
    # 2026-11-15 (Aufgabe 54), mond am 2026-11-16 (Aufgabe 55),
    # zahlen am 2026-11-17 (Aufgabe 56) — die größte der Anzeigen,
    # 194 Sätze und 13 mal „dein". haeuser am 2026-11-18 (Aufgabe 57):
    # die ersten vier ihrer vierzig Zeichenketten waren Schriftnamen
    # und eine Farbe aus dem Rad — die gehören nicht in eine
    # Datendatei, sondern in haeuser-stil.css.
    # zauber am 2026-11-19 (Aufgabe 58): Dabei kamen zwei Formen
    # heraus, die am Planeten hängen und von Hand gebildet wurden —
    # „der Tag des Sonne" (sonntags, montags und freitags falsch) und
    # „Sonnestunde". Beide stehen jetzt als Tabelle in
    # zauber-texte.js, und bau-zauber.py lässt keinen Artikel und
    # keine Endung mehr an eine Lücke heran.
    # geist am 2026-11-20 (Aufgabe 59): die größte der Anzeigen, 174
    # Sätze und 31 mal „dein" — und die, an der sich gezeigt hat, dass
    # B_DEIN nicht für alle Fälle reichte. „Der Herrscher deines 12.
    # Hauses" braucht einen Genitiv, den die Tabelle nicht hatte;
    # dieselbe Fehlerklasse wie REGELN.md 6f, eine Tabelle deckt den
    # Fall, den sie kennt. Der Genitiv steht jetzt in B_DEIN und die
    # Form des Hauptworts in GT_T.haus.beugt.
    # dossier am 2026-11-21 (Aufgabe 60): Dabei ist eine Fehlerklasse
    # aufgefallen, die keiner der Vorgänger hatte. Der Winkelname der
    # Belege kommt aus AC_RAUM („Sextil"), nachgeschlagen wurde in der
    # eigenen Sprachtafel („sextil") — und weil die Füllfunktion
    # `undefined` zu '' machte, wurde aus „Saturn Sextil Sonne"
    # lautlos „Saturn  Sonne". Eine Lücke ohne Wert bricht jetzt ab
    # statt zu verschwinden. Dieselbe Klasse wie REGELN.md 6f, nur
    # eine Ebene tiefer: Nicht die Tabelle kannte den Fall nicht,
    # sondern der Notbehelf hat ihn zugedeckt.
    # analyse am 2026-11-23 (Aufgabe 61). Auch hier kam eine
    # Fehlerklasse mit heraus, die keiner der Vorgänger hatte: Die
    # Waage des Ergebnisses klebte ihre Beschriftung an die Zahl
    # davor — „1 gemeinsame Nenner" und „4 trägt". Eine Form, die
    # von der Zahl abhängt, braucht ihre eigene Vorlage; Einzahl und
    # Mehrzahl stehen jetzt in AN_T.waage, die Rechnung liefert nur
    # Schlüssel und Zahl. Dieselbe Klasse wie REGELN.md 6f, eine
    # Ebene weiter: Nicht der Satz hing am falschen Schlüssel,
    # sondern die Beugung am Wert.
    # begleitung am 2026-11-24 (Aufgabe 62). Zwei Fehlerklassen kamen
    # mit heraus. Die erste: An vier Stellen ging „x.ab.toFixed(1)"
    # ohne Umweg in den Text, und auf der Seite stand „4.2°" —
    # deutsche Zahlen tragen ein Komma (REGELN.md Abschnitt 4). Die
    # Seite hatte `kommaZahl` seit dem ersten Tag und benutzte es nur
    # in der Mechanik der Stellungen; die Sperre saß also am Aufruf,
    # den jemand im Kopf hatte, und nicht an der Form, die im Text
    # landet (REGELN.md 6f). Die zweite: Der Spickzettel schnitt mit
    # `replace(' Min','')` die Einheit aus den Daten heraus. Die
    # Einheit gehört in die Vorlage, nicht an den Wert — dieselbe
    # Klasse wie AN_T.waage am 2026-11-23; `ablauf` trägt jetzt
    # Minuten als Zahl.
    # ereignis am 2026-11-25 (Aufgabe 63). Hier stand die Tafel der
    # zehn Kräfte in Alltagssprache zweimal von Hand: einmal als
    # `mundart` in der Anzeige, einmal als `P0` im Rechner, Wort für
    # Wort gleich. Gedruckt hat die Seite beide Male dasselbe, und
    # gemerkt hätte es niemand, sobald eine der beiden sich ändert.
    # Dazu kam ein Fehler, den man auf der Seite sehen konnte: Der
    # Lautstärkeregler bot auf Stufe 0 zwei Rungen namens
    # „Volltreffer" an, weil der Wert der Orbis ist und die
    # Beschriftung an der Lautstärkeklasse hängt — 0,2° und 0,5°
    # fallen in dieselbe. Dieselbe Klasse wie REGELN.md 6f, nur an
    # einem Bedienelement statt in einem Satz.
    # oph am 2026-11-26 (Aufgabe 64), die letzte des Zuges, der am
    # 2026-11-07 mit bereich-app.js begann. Zwei Fehlerklassen kamen
    # mit heraus, und beide waren auf der Seite zu sehen.
    #
    # Die erste: Jede Zahl der Seite trug einen Punkt statt eines
    # Kommas — „44.6 Tage", „-4.9° Breite", „für den Skorpion 6.7."
    # Das ist derselbe Fehler wie auf der Begleitungsseite am
    # 2026-11-24, nur vollständig statt an vier Stellen, und der
    # Grund ist derselbe wie bei AC_FUELL vor Aufgabe 94: Die
    # Umwandlung gab es dreimal, unter drei Namen (`kommaZahl`,
    # zweimal `komma`) — und eine vierte Seite, die keine davon
    # kannte, lieferte einfach Punkte aus. Sie steht jetzt als
    # AC_KOMMA an einer Stelle, neben AC_FUELL.
    #
    # Die zweite: Die Anzeige vergab `nrm` und `gewaehlt` im
    # globalen Namensraum — genau die zwei Namen, die `engine.js`
    # dort schon führt. Die Seite lief, weil der Rumpf von `nrm`
    # Zeichen für Zeichen derselbe war und `gewaehlt` auch dort
    # `null` sein sollte. Glück, keine Prüfung (REGELN.md 6f).
    # reading am 2026-11-27 (Aufgabe 65). Vier Fehlerklassen kamen
    # mit heraus, und drei davon konnte man auf der Seite lesen.
    #
    # Die erste: Auf Stufe 0 stand „Krebs-Anteil:" — ein Zeichenname
    # auf der Stufe, die keinen kennt (REGELN.md Abschnitt 2). Der
    # Grund war, dass dieser Bau als einziger keine Rauchprobe hatte
    # und die Grundregel der Plattform deshalb nie gemessen wurde.
    # Die Wortliste dazu stand in acht Bauten einzeln; sie steht
    # jetzt als `pruefwerk.STUFE0_VERBOTEN` an einer Stelle.
    #
    # Die zweite: Auf Stufe 1 fingen drei Absätze klein an („deine
    # Sonne in Krebs — …"), zwei Absätze weiter unten stand dieselbe
    # Form groß. Elf Dateien bauten sich den großen Satzanfang selbst,
    # unter sieben Namen, und keine davon fand den ersten Buchstaben
    # hinter einem `<b>`. Er steht jetzt als AC_GROSS neben AC_FUELL
    # und AC_KOMMA — dieselbe Lehre zum dritten Mal.
    #
    # Die dritte: Ab Stufe 3 trug jede Gradzahl einen Punkt statt
    # eines Kommas („(1.6°)", „Feuer 0.0 · Erde 6.0"), dieselbe
    # Klasse wie auf ophiuchus.html am 2026-11-26. Die Regel dagegen
    # gab es schon; gerufen hat sie nur ein Bau.
    #
    # Die vierte, nicht sichtbar, aber die gefährlichste: Die Anzeige
    # führte `nrm`, `chartVon`, `haus` und `gewaehlt` im globalen
    # Namensraum — die vier Namen, die `engine.js` dort schon
    # vergibt. Die drei Funktionen standen Zeichen für Zeichen
    # gleich, die Seite lief also. Glück, keine Prüfung
    # (REGELN.md 6f); die Rechnung steht jetzt in
    # reading-rechner.js und gegen die Engine.
    # werkstatt am 28.11. (Aufgabe 66) — die letzte. Dieser Zug begann
    # am 7.11. mit bereich-app.js und ist mit dieser Zeile zu Ende:
    # ANZEIGEN ist leer, und jede Anzeige steht unter FERTIG mit
    # beiden Riegeln. Die Liste bricht ab hier in nur noch eine
    # Richtung — jeder Satz, der in eine Anzeige zurückkommt, ist
    # einer zu viel.
    #
    # Drei Fehlerklassen kamen mit heraus, und zwei davon konnte man
    # auf der Seite sehen.
    #
    # Die erste: Die Praxisseite gab jedem Menschen, mit dem Mandy
    # arbeitet, dasselbe Geschlecht — „Wie er auf andere wirkt",
    # „Worauf er hinauswill", „Was er braucht", „Seine öffentliche
    # Richtung", „Wo sein Leben hauptsächlich stattfindet", „Sein
    # Bild". Sechs Stellen, auf einer Seite, die ihre Menschen selbst
    # „Klient*innen" nennt und deren Zielgruppe überwiegend Frauen
    # sind (PRODUKT.md Abschnitt 2). Im Profil steht kein Geschlecht;
    # die Seite konnte es also nie wissen. Dieselbe Fehlerklasse wie
    # „der Tag des Sonne" am 19.11. — eine deutsche Form von Hand,
    # die für die meisten Fälle falsch ist —, nur an einem Menschen
    # statt an einem Planeten. Die Sätze nennen jetzt keines, und
    # pruefwerk.pruefe_ohne_geschlecht hält das am gezeichneten Text
    # fest.
    #
    # Die zweite: Der Dateiname eines heruntergeladenen Readings lief
    # durch toLowerCase — aus „Reading Müller" wurde
    # „reading-müller". REGELN.md Abschnitt 4 verbietet das seit
    # Monaten und sagt, es werde geprüft; geprüft haben es neun von
    # siebenundzwanzig Bauten, in fünf Fassungen, und dieser nicht.
    # Genau dort stand die letzte Stelle im ganzen Quelltext. Die
    # Regel steht jetzt als pruefwerk.pruefe_kein_kleinschreiben an
    # einer Stelle; welcher Bau sie ruft, zählt KLEIN_OFFEN unten
    # nach.
    #
    # Die dritte, nicht sichtbar: Prüfung 1 dieses Baus — „kein
    # echtes Geburtsdatum im Quelltext", die schärfste Sperre des
    # Projekts, weil hier fremde Daten liegen — las eine Liste von
    # zwei Dateinamen. Die neue werkstatt-daten.js, in die alle Texte
    # wandern, stand nicht darin und wäre ungeprüft gewesen. Sie holt
    # die Quellen jetzt aus dem Ordner. Dieselbe Lehre wie REGELN.md
    # 6f: Die Sperre saß an den Namen, die jemand im Kopf hatte, und
    # nicht an der Form.
}
# Diese sind durch und werden von ihrem eigenen bau-*.py gehalten;
# sie stehen hier nur, damit auffällt, wenn eine davon zurückfällt und
# keinen Riegel hat. Wie viele es sind, zählt die Zeile unten nach —
# eine Zahl in einem Satz driftet (REGELN.md 6c).
FERTIG = {'bereiche/bereich-app.js', 'bereiche/wahl-app.js',
          'start/start-app.js', 'app/offline-app.js',
          'kern/heute-app.js', 'kern/ich-app.js',
          'monat/monat-app.js', 'planeten/planeten-app.js',
          'leitfaden/leitfaden-app.js', 'nd/nd-app.js',
          'baukasten/bk-app.js',
          'bez/beziehung-app.js', 'zeit/zeit-app.js',
          'karte/karte-app.js', 'mond/mond-app.js',
          'zahlen/zahlen-app.js', 'haeuser/haeuser-app.js',
          'rituale/zauber-app.js', 'geist/geist-app.js',
          'dossier/dossier-app.js', 'analyse/analyse-app.js',
          'begleitung/begleit-app.js', 'ereignis/ereignis-app.js',
          'oph/oph-app.js', 'niveau/reading-app.js',
          'werkstatt/werkstatt-app.js'}

# Die Sperre bricht in beide Richtungen. Welche Richtung es ist,
# entscheidet diese Regel — und sie steht in einer eigenen Funktion
# mit festen Beispielen darunter (REGELN.md 6e), damit aus der Sperre
# nicht beim nächsten Umbau lautlos eine halbe wird, die nur noch
# Zuwachs sieht.
def _steht_anders(ist, eingetragen):
    if ist > eingetragen:
        return 'gewachsen'
    if ist < eingetragen:
        return 'ueberholt'
    return None


assert _steht_anders((2, 0), (2, 0)) is None
assert _steht_anders((3, 0), (2, 0)) == 'gewachsen'
assert _steht_anders((2, 1), (2, 0)) == 'gewachsen'
assert _steht_anders((1, 0), (2, 0)) == 'ueberholt'
assert _steht_anders((2, 0), (2, 1)) == 'ueberholt'
assert _steht_anders((0, 0), (1, 0)) == 'ueberholt'

gezaehlt, offen_s, offen_d = {}, 0, 0
for a in sorted(hier.glob('*/*-app.js')):
    name = a.relative_to(hier).as_posix()
    quell = a.read_text(encoding='utf-8')
    s = len(pruefwerk.saetze_in_anzeige(quell))
    d = len(pruefwerk.deins_in_anzeige(quell))
    gezaehlt[name] = (s, d)
    offen_s += s
    offen_d += d
fehlt_liste = sorted(set(gezaehlt) - set(ANZEIGEN) - FERTIG)
gibt_nicht  = sorted((set(ANZEIGEN) | FERTIG) - set(gezaehlt))
gewachsen = sorted(n for n, z in gezaehlt.items()
                   if _steht_anders(z, ANZEIGEN.get(n, (0, 0))) == 'gewachsen')
geschrumpft = sorted(n for n, z in gezaehlt.items()
                     if n in ANZEIGEN
                     and _steht_anders(z, ANZEIGEN[n]) == 'ueberholt')
durch = sorted(n for n, z in gezaehlt.items() if z == (0, 0))
print(f'  {len(durch)} von {len(gezaehlt)} Anzeigen ohne eigenen Satz, '
      f'{offen_s} Sätze und {offen_d} mal „dein" offen')
if fehlt_liste:
    print('  ANZEIGE NICHT IN DER LISTE: ' + ', '.join(fehlt_liste))
    print('      (jede *-app.js steht in ANZEIGEN mit ihrem Stand oder,')
    print('       wenn sie durch ist und einen Riegel hat, in FERTIG)')
    fehlgeschlagen.append('Anzeige nicht in der Liste')
if gibt_nicht:
    print('  EINGETRAGENE ANZEIGE FEHLT: ' + ', '.join(gibt_nicht))
    fehlgeschlagen.append('eingetragene Anzeige fehlt')
if gewachsen:
    print('  ANZEIGE HAT TEXT DAZUBEKOMMEN:')
    for n in gewachsen[:8]:
        print(f'      {n}: {gezaehlt[n]} statt {ANZEIGEN.get(n, (0, 0))}')
    print('      (ein Satz gehört in die Datendatei der Seite, nicht in')
    print('       die Anzeige — PRODUKT.md Abschnitt 7)')
    fehlgeschlagen.append('Anzeige hat Text dazubekommen')
# Und „fertig" heißt: ein bau-*.py hält sie. Ohne diese Zeile wäre
# FERTIG eine Behauptung — eine Anzeige könnte dort stehen und beim
# nächsten Umbau wieder Sätze bekommen, ohne dass etwas abbricht.
# Dieselbe Lehre wie REGELN.md 6c: eine Zusage, an die sich jemand
# erinnern muss, ist keine Automatik.
#
# Und zwar *beide* Riegel. Bis zum 2026-11-11 suchte diese Prüfung nur
# nach pruefe_anzeige_satzfrei — damit war sie selbst die halbe Sperre,
# vor der REGELN.md 6f warnt: „fertig" heißt zwei Zusagen (kein Satz,
# kein „dein" von Hand), und gehalten wurde nur die erste. Aufgefallen
# ist es beim Erledigen von Aufgabe 50: bereich-app.js stand seit dem
# 7.11. in FERTIG und hatte den „dein"-Riegel nie.
_RIEGEL = {
    'satzfrei': re.compile(r"pruefe_anzeige_satzfrei\(\s*[^,]+,\s*'([^']+)'"),
    'ohne_dein': re.compile(r"pruefe_anzeige_ohne_dein\(\s*[^,]+,\s*'([^']+)'"),
}
verriegelt = {art: set() for art in _RIEGEL}
for b in sorted(hier.glob('*/bau-*.py')):
    quell = b.read_text(encoding='utf-8')
    for art, muster in _RIEGEL.items():
        verriegelt[art].update(muster.findall(quell))
ohne_riegel = sorted(
    f'{n} (ohne {art})'
    for n in FERTIG for art in sorted(_RIEGEL)
    if n.rsplit('/', 1)[-1] not in verriegelt[art])
if ohne_riegel:
    print('  ALS FERTIG GEFÜHRT, ABER OHNE RIEGEL: ' + ', '.join(ohne_riegel))
    print('      (das bau-*.py dieser Anzeige ruft')
    print('       pruefwerk.pruefe_anzeige_satzfrei und')
    print('       pruefwerk.pruefe_anzeige_ohne_dein nicht beide auf —')
    print('       dann hält die Anzeige nur die Absicht)')
    fehlgeschlagen.append('Anzeige ohne Riegel')
if geschrumpft:
    print('  EINTRAG ÜBERHOLT:')
    for n in geschrumpft[:8]:
        print(f'      {n}: {gezaehlt[n]} statt {ANZEIGEN[n]}')
    print('      (die Anzeige ist weiter als die Liste — Zahl nachziehen,')
    print('       und bei (0, 0) den Riegel ins bau-*.py und die Zeile')
    print('       nach FERTIG)')
    fehlgeschlagen.append('Eintrag überholt')

# 14 · Mandys Arbeitsseiten stehen nur in der Werkstatt
# Am 12.11. aus der Bibliothek genommen (Schritt 5 aus
# ENTWURF-NEUE-SEITE.md): Material für die Coachin, nicht für
# Besucherinnen. Ohne diese Prüfung kommt beim nächsten Umbau ein
# Weiter-Pfeil oder ein Regal zurück, und die Seite steht wieder im
# Schaufenster. Erlaubt ist ein Verweis nur aus der Werkstatt und von
# einer Arbeitsseite auf die andere.
WERKSTATT_SEITEN = {'angebote-struktur.html', 'ueber-mich-vorlage.html',
                    'learning-seite.html', 'konzept-plattform.html',
                    'baukasten.html',
                    # Seit dem 18.11. auch das Handbuch und die Coach-Werkzeuge
                    # (Mandy: „ein bereich in dem ich alleine arbeiten kann").
                    # haltung, grenzen und methoden bleiben draußen: Sie
                    # erklären auch Nutzerinnen, wie die Seite arbeitet.
                    'coaching.html', 'coaching-verbinden.html', 'haltung-ethik.html',
                    'reading-ablauf.html', 'reading-gespraech.html',
                    'fragen-schatzkiste.html', 'klientinnen-fragen.html',
                    'werkzeuge.html', 'begleitung.html', 'dossier.html',
                    'faden.html', 'monatsbericht.html', 'briefing.html',
                    'profil-ansicht.html',
                    # Die Lebensbereiche ausführlich (18.11.); öffentlich steht die Kurzfassung.
                    'praxis-bereiche.html'}
_quell_ok = WERKSTATT_SEITEN | {'werkstatt.html', 'praxis.html'}


def _arbeitsseiten_offen(seite, text):
    """Welche Arbeitsseiten `seite` verlinkt, obwohl sie es nicht darf."""
    if seite in _quell_ok:
        return set()
    return {z for z in re.findall(r'''["']([a-z0-9-]+\.html)''', text)
            if z in WERKSTATT_SEITEN}


assert _arbeitsseiten_offen('wissen.html', '<a href="learning-seite.html">') == {'learning-seite.html'}
assert _arbeitsseiten_offen('uebersicht.html', "{s:'angebote-struktur.html'}") == {'angebote-struktur.html'}
assert _arbeitsseiten_offen('werkstatt.html', '<a href="learning-seite.html">') == set()
assert _arbeitsseiten_offen('angebote-struktur.html', '<a href="ueber-mich-vorlage.html">') == set()
assert _arbeitsseiten_offen('wissen.html', '<a href="organizer.html">') == set()

offen = {}
for s in seiten:
    for z in _arbeitsseiten_offen(s.name, s.read_text(encoding='utf-8', errors='replace')):
        offen.setdefault(z, []).append(s.name)
fehlt_werkstatt = sorted(z for z in WERKSTATT_SEITEN
                         if z not in (wiki / 'praxis.html').read_text(encoding='utf-8'))
if offen or fehlt_werkstatt:
    for z, von in sorted(offen.items()):
        print(f'  ARBEITSSEITE IM SCHAUFENSTER: {z}  ←  {", ".join(von[:3])}')
    for z in fehlt_werkstatt:
        print(f'  ARBEITSSEITE NICHT IN DER PRAXIS: {z}')
    fehlgeschlagen.append('Arbeitsseite außerhalb der Praxis')
else:
    print(f'  {len(WERKSTATT_SEITEN)} Arbeitsseiten nur in der Praxis')

# Die Leiste der Praxis tragen genau die Seiten der Praxis — keine
# Arbeitsseite mit den vier Türen, keine öffentliche Seite mit der Praxis-Leiste.
sk_falsch = []
for s in seiten:
    t_ = s.read_text(encoding='utf-8', errors='replace')
    hat = 'class="sk-leiste"' in t_
    soll = s.name in WERKSTATT_SEITEN or s.name == 'praxis.html'
    if hat != soll and '<meta http-equiv="refresh"' not in t_:
        sk_falsch.append(s.name + (' (ohne Praxis-Leiste)' if soll else ' (Praxis-Leiste außerhalb)'))
if sk_falsch:
    print('  LEISTE FALSCH: ' + ', '.join(sk_falsch[:8]))
    fehlgeschlagen.append('Praxis-Leiste an der falschen Stelle')
else:
    print('  die Praxis-Leiste steht genau auf den Seiten der Praxis')

# ── Eine Lücke wird an einer Stelle gefüllt (Aufgabe 94) ──────
# Die Riegel in den bau-*.py halten jede Anzeige, die heute gebaut
# wird. Diese Querprüfung hält zweierlei, das keiner davon sieht:
# dass AC_FUELL **einmal** im Quelltext steht — zwei Fassungen
# derselben Funktion wären wieder die Lage, aus der Aufgabe 94
# entstand —, und dass auch eine Datei, die noch kein bau-*.py
# verriegelt, sich keine eigene baut. So kann eine neue Anzeige nicht
# an der Prüfung vorbei entstehen (REGELN.md 6c: was verlässlich sein
# soll, gehört in die Maschine).
DIE_STELLE = 'kern/fuellen.js'
quellen = sorted(hier.glob('*/*.js'))
fassungen = sorted(q.relative_to(hier).as_posix() for q in quellen
                   if 'function AC_FUELL(' in q.read_text(encoding='utf-8'))
eigene = []
for q in quellen:
    name = q.relative_to(hier).as_posix()
    if name == DIE_STELLE:
        continue
    for z, art in pruefwerk.eigene_fueller(q.read_text(encoding='utf-8')):
        eigene.append(f'{name}:{z} ({art})')
if fassungen != [DIE_STELLE] or eigene:
    if fassungen != [DIE_STELLE]:
        print(f'  AC_FUELL steht in: {", ".join(fassungen) or "keiner Datei"}'
              f' — es gehört genau in {DIE_STELLE}')
    for e in eigene:
        print(f'  EIGENER FÜLLER: {e}')
    fehlgeschlagen.append('eine Lücke wird nicht an einer Stelle gefüllt')
# Und: Wer AC_FUELL aufruft, muss es auch auf der Seite haben. Beim
# Umzug am 2026-11-22 ist genau das einmal passiert — die Rechenprüfung
# der Bereiche lud tief-bauer.js ohne fuellen.js und brach mit
# „AC_FUELL is not defined" ab. Der Bau hat es gefunden, aber nur, weil
# diese Rechnung wirklich lief; eine Anzeige, deren Zweig heute nicht
# gerendert wird, käme damit durch (REGELN.md 6e). Deshalb wird hier
# die Seite selbst gefragt und nicht der Weg dorthin.
ohne_stelle = sorted(
    (s.name, pruefwerk.ruft_ohne_stelle(
        s.read_text(encoding='utf-8', errors='replace')))
    for s in seiten
    if pruefwerk.ruft_ohne_stelle(
        s.read_text(encoding='utf-8', errors='replace')))
if ohne_stelle:
    for s, welche in ohne_stelle:
        print(f'  RUFT {", ".join(welche)}, HAT ES ABER NICHT: {s}')
    fehlgeschlagen.append('eine Seite ruft eine Stelle ohne fuellen.js')
elif fassungen == [DIE_STELLE] and not eigene:
    seiten_mit = sum(1 for s in seiten
                     if 'function AC_FUELL(' in s.read_text(encoding='utf-8',
                                                            errors='replace'))
    print(f'  {len(quellen)} Quelldateien, eine Stelle, die eine Lücke füllt'
          f' — auf {seiten_mit} Seiten')

# ── Eine Zahl wird an einer Stelle zu Text (Aufgabe 64) ──────
# Gefunden am 2026-11-26 auf `ophiuchus.html`: jede Zahl der Seite mit
# Punkt statt Komma, gegen REGELN.md Abschnitt 4. Zwei Tage vorher
# derselbe Fehler auf der Begleitungsseite, an vier Stellen.
#
# Der Grund ist nicht Unachtsamkeit, sondern die Bauart: Die
# Umwandlung gab es dreimal, unter drei Namen — `kommaZahl` in
# `begleit-app.js`, `komma` in `ereignis-rechner.js`, `komma` in
# `tief-bauer.js`. Drei Fassungen heißt: Wer eine verschärft, hat zwei
# veraltete; und eine vierte Seite, die keine davon kennt, liefert
# Punkte aus. Genau wie bei AC_FUELL vor Aufgabe 94.
#
# Sie steht jetzt als `AC_KOMMA` in `kern/fuellen.js`. Diese
# Querprüfung hält, was kein bau-*.py sieht: dass es bei einer Stelle
# bleibt. Die drei eigenen Fassungen sind eingetragen und können nur
# schrumpfen — eine Liste in einem Dokument driftet, diese Liste
# bricht in beide Richtungen (REGELN.md 6c).
#
# Eingetragen ist, was diese Prüfung bei ihrem ersten Lauf wirklich
# gefunden hat, und das waren mehr als die drei, die oben nach ihrem
# Namen gesucht wurden: zwölf Dateien bauen sich die Umwandlung
# selbst. Deshalb steht hier keine Zahl in einem Satz, sondern die
# Liste — gezählt wird bei jedem Lauf.
KOMMA_OFFEN = {
    'analyse/engine.js':            'replace in der Rechnung',
    'begleitung/begleit-app.js':    'kommaZahl',
    'bereiche/tief-bauer.js':       'komma',
    'bez/beziehung-app.js':         'zwei Stellen',
    'dossier/dossier-app.js':       'eigene Fassung',
    'geist/geist-app.js':           'eigene Fassung',
    'kern/ich-app.js':              'eigene Fassung',
    'monat/monat-app.js':           'eigene Fassung',
    'mond/mond-app.js':             'eigene Fassung',
    'zahlen/zahlen-app.js':         'eigene Fassung',
    'zeit/zeit-app.js':             'eigene Fassung'}
_KOMMA_STELLE = 'kern/fuellen.js'
_EIGENES_KOMMA = re.compile(r"replace\(\s*['\"]\.['\"]\s*,\s*['\"],['\"]\s*\)"
                           r"|split\(\s*['\"]\.['\"]\s*\)\s*\.join\("
                           r"\s*['\"],['\"]\s*\)")
# Feste Beispiele, damit aus der Sperre nicht lautlos eine halbe wird
# (REGELN.md 6e).
assert _EIGENES_KOMMA.search("String(x).replace('.', ',')")
assert _EIGENES_KOMMA.search('s.split(".").join(",")')
assert not _EIGENES_KOMMA.search("s.split('.').join('')")
assert not _EIGENES_KOMMA.search("t.replace(',', '.')")

komma_fassungen = sorted(q.relative_to(hier).as_posix() for q in quellen
                         if 'function AC_KOMMA(' in q.read_text(encoding='utf-8'))
komma_eigene = {}
for q in quellen:
    name = q.relative_to(hier).as_posix()
    if name == _KOMMA_STELLE:
        continue
    quell = pruefwerk.nur_code(q.read_text(encoding='utf-8'))
    if _EIGENES_KOMMA.search(quell):
        komma_eigene[name] = True
neu_eigen = sorted(set(komma_eigene) - set(KOMMA_OFFEN))
weg_eigen = sorted(set(KOMMA_OFFEN) - set(komma_eigene))
if komma_fassungen != [_KOMMA_STELLE]:
    print(f'  AC_KOMMA steht in: {", ".join(komma_fassungen) or "keiner Datei"}'
          f' — es gehört genau in {_KOMMA_STELLE}')
    fehlgeschlagen.append('AC_KOMMA steht nicht an einer Stelle')
if neu_eigen:
    print('  EIGENE KOMMAZAHL: ' + ', '.join(neu_eigen))
    print('      (eine Zahl wird über AC_KOMMA aus kern/fuellen.js zu Text —')
    print('       REGELN.md Abschnitt 4, Aufgabe 64)')
    fehlgeschlagen.append('eine Datei baut sich ihre eigene Kommazahl')
if weg_eigen:
    print('  EINTRAG ÜBERHOLT: ' + ', '.join(weg_eigen) + ' braucht keine')
    print('      eigene Kommazahl mehr — Zeile aus KOMMA_OFFEN nehmen')
    fehlgeschlagen.append('KOMMA_OFFEN ist überholt')
if not neu_eigen and not weg_eigen and komma_fassungen == [_KOMMA_STELLE]:
    print(f'  eine Stelle, an der eine Zahl zu Text wird'
          f' — noch {len(KOMMA_OFFEN)} Dateien mit eigener Fassung')

# ── Wer einen Regler hat, prüft seine Beschriftungen (Aufgabe 63) ──
# Gefunden am 2026-11-25 auf `ereignisse-lesen.html`: zwei Rungen des
# Lautstärkereglers hießen auf Stufe 0 beide „Volltreffer". Die Regel
# dagegen steht seit heute in `rituale/pruefwerk.py`
# (`doppelte_beschriftung`), und `bau-ereignis.py` ruft sie am
# gezeichneten Ergebnis auf, auf jeder Stufe.
#
# Eine Regel, die nur eine Seite ruft, ist für die anderen keine
# (Aufgabe 95). Hier wird deshalb nachgezählt, welcher Bau mit einem
# Regler im Körper sie aufruft — und welcher nicht. Die Liste kann nur
# schrumpfen: Eine Seite, die einen Regler bekommt und die Regel nicht
# ruft, fällt auf; eine Seite, die sie ruft und hier noch unter
# OFFEN steht, ebenso. Eine Zahl in einem Satz driftet (REGELN.md 6c).
#
# Seit dem 2026-11-30 ist OFFEN leer (Aufgabe 98): Alle drei gebauten
# Seiten mit Regler lesen ihre Regler auf jeder Stufe ab, und die
# Ablesung dafür steht an einer Stelle — `pruefwerk.REGLER_ABLESEN`.
# Die leere Menge bleibt stehen, weil sie etwas prüft: Wer der
# Plattform eine gebaute Seite mit Regler hinzufügt und die Regel
# nicht ruft, findet seinen Bau hier wieder.
REGLER_OFFEN = set()
REGLER_DURCH = {'ereignis/bau-ereignis.py',     # ereignisse-lesen.html
                'baukasten/bau-baukasten.py',   # baukasten.html
                'mond/bau-mond.py'}             # mond.html


# Gesucht wird der **Aufruf**, nicht das Wort. Die erste Fassung
# dieser Prüfung fragte, ob der Name der Regel irgendwo in der
# Datei steht — und war damit sofort grün, weil er auch in einem
# Kommentar daneben vorkam, der erklärt, was die Regel tut.
# Das ist genau `REGELN.md` 6e: Geprüft wird die Form, die gemeint
# ist, nicht ein Wort, das meistens dabeisteht. Also: Kommentarzeilen
# weg, und danach der Name mit einer offenen Klammer dahinter.
#
# Seit dem 2026-11-30 heißt der Aufruf `pruefwerk.regler_tadel`:
# Er liest die ganze Tafel — jeden Regler auf jeder Stufe — und
# hält sie gegen `doppelte_beschriftung`. Wer nur die alte Regel
# ruft, prüft eine Stufe und nicht die Seite.
_REGLERAUFRUF = re.compile(r'\bpruefwerk\.regler_tadel\s*\(')


def _ruft_regel(quelle):
    ohne = re.sub(r'(?m)^[ \t]*#.*$', '', quelle)
    return bool(_REGLERAUFRUF.search(ohne))


assert _ruft_regel('fehler += pruefwerk.regler_tadel(tafel, erwartet=5)')
assert _ruft_regel('    for m in pruefwerk.regler_tadel( x ):')
# Der Fall, an dem die erste Fassung gescheitert ist.
assert not _ruft_regel('# beurteilt in (pruefwerk.regler_tadel)')
assert not _ruft_regel('   # ruft pruefwerk.regler_tadel(x) auf')
assert not _ruft_regel('fehler += []  # statt regler_tadel')
assert not _ruft_regel('x = regler_tadel')
assert not _ruft_regel('')
# Ein Kommentar hinter dem Aufruf macht ihn nicht unsichtbar.
assert _ruft_regel('f += pruefwerk.regler_tadel(t)  # je Stufe')
# Und die alte Regel allein genügt nicht mehr: sie beurteilt eine
# Stufe, nicht die Seite.
assert not _ruft_regel('f += pruefwerk.doppelte_beschriftung(l)')

mit_regler, ruft = set(), set()
for k in sorted(hier.glob('*/*-koerper.html')):
    if '<select' not in k.read_text(encoding='utf-8', errors='replace'):
        continue
    bauten = sorted(k.parent.glob('bau-*.py'))
    if not bauten:
        continue
    name = bauten[0].relative_to(hier).as_posix()
    mit_regler.add(name)
    if _ruft_regel(bauten[0].read_text(encoding='utf-8')):
        ruft.add(name)

reglerfehler = []
if mit_regler != REGLER_OFFEN | REGLER_DURCH:
    reglerfehler.append(
        'die Liste der Bauten mit Regler stimmt nicht: '
        + ', '.join(sorted(mit_regler ^ (REGLER_OFFEN | REGLER_DURCH))))
if ruft - REGLER_DURCH:
    reglerfehler.append('ruft die Regel, steht aber unter OFFEN: '
                        + ', '.join(sorted(ruft - REGLER_DURCH))
                        + ' — nach REGLER_DURCH verschieben')
if REGLER_DURCH - ruft:
    reglerfehler.append('steht unter DURCH, ruft die Regel aber nicht: '
                        + ', '.join(sorted(REGLER_DURCH - ruft)))
if reglerfehler:
    for r in reglerfehler:
        print('  REGLER: ' + r)
    fehlgeschlagen.append('die Reglerprüfung wird nicht überall gerufen')
else:
    print(f'  {len(ruft)} von {len(mit_regler)} gebauten Seiten mit Regler'
          ' prüfen, dass keine zwei Rungen gleich heißen')

# ── Und die handgemachten Seiten mit Regler (Aufgabe 98) ──────
# Acht der elf ausgelieferten Seiten mit Regler sind Handarbeit
# ohne `bau-*.py`. Für sie gibt es keine Rauchprobe, in die die
# Regel hineinpasst — und solange niemand sie zeichnet, gibt es
# auch keine Beschriftung zum Nachlesen: Ob zwei Rungen in
# dieselbe Klasse fallen, entscheidet die Rechnung und steht im
# Quelltext nicht (`REGELN.md` 6f). Also werden sie hier
# gezeichnet, mit derselben Ablesung und derselben Regel wie die
# drei gebauten.
#
# Die Liste wird **gerechnet, nicht geschrieben**: Jede Seite in
# HANDARBEIT, in deren ausgelieferter Fassung ein `<select` steht,
# gehört dazu. Eine neunte handgemachte Seite mit Regler fällt
# damit von selbst in die Prüfung, statt auf einen Eintrag zu
# warten, an den jemand denken muss (`REGELN.md` 6c, Nachsatz).
#
# Und eine Falle steckt darin, die beim Bauen dieser Prüfung
# zugeschlagen hat: Ohne Profil zeichnet `briefing.html` seinen
# Regler überhaupt nicht erst. Die erste Fassung las dort null
# Regler ab und war grün, weil ihr Fall nicht vorkam
# (`REGELN.md` 6e). Deshalb wird ein erfundenes Profil gesetzt —
# und `pruefwerk.regler_tadel` wertet eine Tafel ohne Regler als
# Fehler, nicht als Freispruch.
regler_hand = sorted(s for s in seiten
                     if s.name in HANDARBEIT
                     and '<select' in s.read_text(encoding='utf-8',
                                                  errors='replace'))
if schnell:
    print(f'  ({len(regler_hand)} handgemachte Seiten mit Regler:'
          ' ohne Rauchprobe nicht nachmessbar)')
elif not regler_hand:
    print('  REGLER: keine handgemachte Seite mit Regler gefunden —'
          ' dann prüft diese Stelle nichts')
    fehlgeschlagen.append('die Reglerprüfung der Handarbeit prüft nichts')
else:
    probe = hier / '_probe-regler.js'
    probe.write_text("""
const {chromium}=(function(){const orte=[process.env.AC_PLAYWRIGHT,'playwright',
'/opt/npm-tools/node_modules/playwright'];for(const o of orte){if(!o)continue;
try{return require(o);}catch(e){}}
throw new Error('Playwright nicht gefunden.');})();
/*REGLERABLESEN*/
/* Erfundene Profile (REGELN.md Abschnitt 6): Ohne Profil zeichnen
   mehrere dieser Seiten ihre Regler nicht. */
const SAAT={v:1,eigen:'pa',aktiv:'pa',zeigeNamen:true,liste:[
 {id:'pa',name:'Alma Probe',alias:'',y:1994,mo:7,d:21,h:14,mi:35,tz:2,
  lat:52.52,lon:13.40,ort:'Berlin',eigen:true,readings:[]},
 {id:'pb',name:'Bo Probe',alias:'',y:1999,mo:11,d:3,h:6,mi:5,tz:1,
  lat:48.14,lon:11.58,ort:'M\\u00fcnchen',eigen:false,readings:[]}]};
(async()=>{
const b=await chromium.launch(); const aus={};
for(const datei of process.argv.slice(2)){
  const c=await b.newContext({viewport:{width:390,height:900}});
  await c.addInitScript(d=>{ try{
    localStorage.setItem('ac_profile_v1',JSON.stringify(d)); }catch(e){} }, SAAT);
  const pg=await c.newPage(); const f=[];
  pg.on('pageerror',e=>f.push(String(e.message).slice(0,140)));
  await pg.goto('file://'+datei); await pg.waitForTimeout(900);
  aus[datei.split('/').pop()]={tafel:await acReglerTafel(pg),fehler:f};
  await c.close();
}
console.log(JSON.stringify(aus)); await b.close();})();
""".replace('/*REGLERABLESEN*/', pruefwerk.REGLER_ABLESEN), encoding='utf-8')
    handfehler = []
    try:
        r = subprocess.run(['node', str(probe)] + [str(s) for s in regler_hand],
                           capture_output=True, text=True, timeout=600)
        if r.returncode != 0:
            letzte = (r.stderr.strip().splitlines() or ['ohne Meldung'])[-1]
            handfehler.append('Rauchprobe: ' + letzte[:200])
        else:
            import json as _j
            gelesen = _j.loads(r.stdout.strip().splitlines()[-1])
            fehlt = sorted({s.name for s in regler_hand} - set(gelesen))
            if fehlt:
                handfehler.append('nicht gezeichnet: ' + ', '.join(fehlt))
            for name in sorted(gelesen):
                tafel = gelesen[name]['tafel']
                handfehler += pruefwerk.regler_tadel(tafel, name)
                #   Und die Gegenprobe je Seite: ein grüner Lauf
                #   heißt nur dann etwas, wenn derselbe Weg bei
                #   einer Dopplung rot wird (REGELN.md 6e).
                schmutzig = pruefwerk.mit_dopplung(tafel)
                if tafel and not schmutzig:
                    handfehler.append(
                        f'{name}: keine Beschriftung zum Vergiften — '
                        'die Gegenprobe prüft nichts')
                elif schmutzig and not pruefwerk.regler_tadel(schmutzig,
                                                              name):
                    handfehler.append(
                        f'{name}: eine doppelte Beschriftung fällt nicht '
                        'auf — die Prüfung hängt hier nicht dran')
    except subprocess.TimeoutExpired:
        handfehler.append('Rauchprobe: Zeitüberschreitung')
    finally:
        probe.unlink(missing_ok=True)
    if handfehler:
        print('  REGLER (Handarbeit):')
        for h in handfehler[:10]:
            print(f'      {h}')
        fehlgeschlagen.append('Regler auf einer handgemachten Seite')
    else:
        print(f'  {len(regler_hand)} handgemachte Seiten mit Regler'
              ' nachgemessen, auf jeder Stufe')

# ── Auch ein Rechner schreibt keinen Satz (Aufgabe 97) ──────
# Die Anzeigen sind durch: sechsundzwanzig von sechsundzwanzig
# satzfrei, jede von ihrem eigenen bau-*.py gehalten. Die Rechner
# daneben waren es nicht, und bei `ereignis-rechner.js` hat das am
# 2026-11-25 genau die Datei getroffen, die keinen Riegel hatte:
# Die Anzeige zog um, der Rechner behielt die zehn Kräfte, die zwölf
# Stile, die zwölf Lebensbereiche und die fünf Lautstärketexte — und
# klebte daraus weiter den Satz der Seite zusammen, mitsamt zehnmal
# „dein" von Hand. Eine Tafel stand dabei zweimal im Haus, hier und
# in den Daten, Wort für Wort gleich; dass beide dasselbe sagten,
# war Glück und keine Prüfung.
#
# `PRODUKT.md` Abschnitt 7 verlangt von `*-rechner.js` mehr als von
# einer Anzeige: Diese Dateien müssen **ohne eine einzige Änderung**
# in eine andere Umgebung umziehen. Das kann nur eine, in der kein
# deutscher Satz steht.
#
# Gezählt wird mit denselben zwei Regeln wie bei den Anzeigen, damit
# es nicht eine zweite Fassung davon gibt. Die Liste kann nur
# schrumpfen und bricht in beide Richtungen (REGELN.md 6c): Ein
# Rechner, in den ein Satz zurückkommt, fällt auf; einer, der unter
# OFFEN steht und keinen mehr hat, ebenso.
RECHNER = {
    # Rechner                       (Sätze, „dein" von Hand)
    'content/content-rechner.js':   (11, 0),
    'zeit/zeit-rechner.js':         (4, 0),
    # Diese zwölf sind heute satzfrei, aber ihr bau-*.py hält es
    # nicht: Dort fehlen die beiden Riegel. Satzfrei und verriegelt
    # ist zweierlei — das ist die Lehre aus REGELN.md 6e,
    # Nachsatz: Dass eine Regel grün ist, heißt nicht, dass sie
    # etwas prüft. Jede dieser Zeilen wandert nach RECHNER_RIEGEL,
    # sobald ihr Bau beide Regeln auf sie legt.
    'baukasten/bk-rechner.js':      (0, 0),
    'begleitung/begleit-rechner.js': (0, 0),
    'bereiche/bereich-rechner.js':  (0, 0),
    'bez/beziehung-rechner.js':     (0, 0),
    'kern/bahn-rechner.js':         (0, 0),
    'kern/ich-rechner.js':          (0, 0),
    'leitfaden/leitfaden-rechner.js': (0, 0),
    'monat/monat-rechner.js':       (0, 0),
    'nd/nd-rechner.js':             (0, 0),
    'planeten/planeten-rechner.js': (0, 0),
    'zahlen/zahlen-rechner.js':     (0, 0),
}
# Diese sind satzfrei **und** von ihrem eigenen bau-*.py gehalten.
# `reading-rechner.js` war es schon seit dem 2026-11-27 (Aufgabe 65)
# — diese Querprüfung hat es nur bisher niemandem gesagt.
RECHNER_RIEGEL = {'ereignis/ereignis-rechner.js',
                  'niveau/reading-rechner.js'}

# Gelesen werden die **Klammern** des Aufrufs und nicht die
# nächsten Zeilen danach: Die erste Fassung dieser Regel sah 200
# Zeichen hinter dem Aufruf nach und fand dort den Namen des
# Rechners auch dann, wenn er zwei Zeilen weiter bloß geladen wurde.
# Das ist REGELN.md 6e, Punkt 1 — geprüft wird die Form, die gemeint
# ist, und gemeint ist: dieser Rechner steht in diesem Aufruf.
_RECHNERRIEGEL = (
    re.compile(r'\bpruefwerk\.pruefe_anzeige_satzfrei\s*\(([^)]*)\)'),
    re.compile(r'\bpruefwerk\.pruefe_anzeige_ohne_dein\s*\(([^)]*)\)'))


def _riegelt_rechner(bau_quelle, rechner_name):
    """Ob dieses bau-*.py beide Riegel auf **diesen** Rechner legt.
    Ein Aufruf auf die Anzeige ist für den Rechner keiner
    (REGELN.md 6f: die Sperre sitzt am Schlüssel, der gemeint ist)."""
    ohne = re.sub(r'(?m)^[ \t]*#.*$', '', bau_quelle)
    return all(any(rechner_name in m.group(1) for m in muster.finditer(ohne))
               for muster in _RECHNERRIEGEL)


# Feste Beispiele (REGELN.md 6e), damit aus der Sperre nicht lautlos
# eine halbe wird: Ein Aufruf allein auf die Anzeige zählt nicht.
_BEIDE = ("fehler += pruefwerk.pruefe_anzeige_satzfrei(rechner, 'x-rechner.js', 'd')\n"
          "fehler += pruefwerk.pruefe_anzeige_ohne_dein(rechner, 'x-rechner.js')\n")
assert _riegelt_rechner(_BEIDE, 'x-rechner.js')
assert not _riegelt_rechner(
    "fehler += pruefwerk.pruefe_anzeige_satzfrei(app, 'x-app.js', 'd')\n"
    "fehler += pruefwerk.pruefe_anzeige_ohne_dein(app, 'x-app.js')\n"
    "rechner = T('x-rechner.js')\n", 'x-rechner.js')
assert not _riegelt_rechner(
    "fehler += pruefwerk.pruefe_anzeige_satzfrei(rechner, 'x-rechner.js', 'd')\n",
    'x-rechner.js')
assert not _riegelt_rechner("# pruefe_anzeige_satzfrei(rechner, 'x-rechner.js')",
                            'x-rechner.js')
assert not _riegelt_rechner('', 'x-rechner.js')

r_gezaehlt, r_offen_s, r_offen_d, r_riegel = {}, 0, 0, set()
for r in sorted(hier.glob('*/*-rechner.js')):
    if r.name.startswith('_'):
        continue
    name = r.relative_to(hier).as_posix()
    quell = r.read_text(encoding='utf-8')
    s = len(pruefwerk.saetze_in_anzeige(quell))
    d = len(pruefwerk.deins_in_anzeige(quell))
    r_gezaehlt[name] = (s, d)
    r_offen_s += s
    r_offen_d += d
    for b in sorted(r.parent.glob('bau-*.py')):
        if _riegelt_rechner(b.read_text(encoding='utf-8'), r.name):
            r_riegel.add(name)

r_fehlt = sorted(set(r_gezaehlt) - set(RECHNER) - RECHNER_RIEGEL)
r_gibtnicht = sorted((set(RECHNER) | RECHNER_RIEGEL) - set(r_gezaehlt))
r_gewachsen = sorted(n for n, z in r_gezaehlt.items()
                     if _steht_anders(z, RECHNER.get(n, (0, 0))) == 'gewachsen')
r_ueberholt = sorted(n for n, z in r_gezaehlt.items()
                     if n in RECHNER
                     and _steht_anders(z, RECHNER[n]) == 'ueberholt')
r_durch = sorted(n for n, z in r_gezaehlt.items() if z == (0, 0))
print(f'  {len(r_durch)} von {len(r_gezaehlt)} Rechnern ohne eigenen Satz, '
      f'{len(r_riegel)} davon verriegelt, '
      f'{r_offen_s} Sätze und {r_offen_d} mal „dein" offen')
if r_fehlt:
    print('  RECHNER NICHT IN DER LISTE: ' + ', '.join(r_fehlt))
    print('      (jede *-rechner.js steht in RECHNER mit ihrem Stand oder,')
    print('       wenn sie satzfrei ist und einen Riegel hat, in RECHNER_RIEGEL)')
    fehlgeschlagen.append('Rechner nicht in der Liste')
if r_gibtnicht:
    print('  EINGETRAGENER RECHNER FEHLT: ' + ', '.join(r_gibtnicht))
    fehlgeschlagen.append('eingetragener Rechner fehlt')
if r_gewachsen:
    print('  SATZ IM RECHNER: ' + ', '.join(r_gewachsen))
    print('      (ein Satz gehört in die *-daten.js — PRODUKT.md Abschnitt 7)')
    fehlgeschlagen.append('in einem Rechner steht ein Satz mehr als eingetragen')
if r_ueberholt:
    print('  EINTRAG ÜBERHOLT: ' + ', '.join(r_ueberholt) + ' trägt weniger')
    print('      als eingetragen — Zahl in RECHNER nachziehen oder, bei (0, 0),')
    print('      den Riegel in das bau-*.py legen und nach RECHNER_RIEGEL rücken')
    fehlgeschlagen.append('RECHNER ist überholt')
if RECHNER_RIEGEL - set(r_durch):
    print('  RIEGEL OHNE DECKUNG: ' + ', '.join(sorted(RECHNER_RIEGEL - set(r_durch))))
    fehlgeschlagen.append('ein Rechner unter RECHNER_RIEGEL trägt wieder einen Satz')
if RECHNER_RIEGEL - r_riegel:
    print('  OHNE RIEGEL: ' + ', '.join(sorted(RECHNER_RIEGEL - r_riegel))
          + ' steht unter RECHNER_RIEGEL, aber sein bau-*.py legt nicht')
    print('      beide Regeln auf ihn — dann hält nur, was heute dasteht')
    fehlgeschlagen.append('ein Rechner unter RECHNER_RIEGEL hat keinen Riegel')
if r_riegel - RECHNER_RIEGEL:
    print('  SCHON VERRIEGELT: ' + ', '.join(sorted(r_riegel - RECHNER_RIEGEL))
          + ' — nach RECHNER_RIEGEL verschieben')
    fehlgeschlagen.append('ein verriegelter Rechner steht noch unter RECHNER')

# ── Ein Satzanfang wird an einer Stelle groß (Aufgabe 65) ────
# Gefunden am 2026-11-27 auf `reading.html`, auf Stufe 1 und mit
# bloßem Auge: Drei Absätze fingen mit einem kleinen Buchstaben an
# („deine Sonne in Krebs — …"), zwei Absätze weiter unten stand
# dieselbe Form groß — dort hatte jemand `gross()` davorgeschrieben.
#
# Der Grund ist derselbe wie bei AC_FUELL vor Aufgabe 94 und bei
# AC_KOMMA vor Aufgabe 64: Die Umwandlung gab es elfmal, unter sieben
# Namen (`gross` viermal, `gr`, `moGross`, `zGross` zweimal,
# `gGross`, `grossErst`) — und keine der elf fand den ersten
# Buchstaben hinter einem `<b>`. Elf Fassungen heißt: Wer eine klüger
# macht, hat zehn veraltete, und eine zwölfte Stelle, die keine davon
# kennt, liefert einen kleinen Buchstaben aus.
#
# Sie steht jetzt als `AC_GROSS` in `kern/fuellen.js`. Eingetragen
# ist, was diese Prüfung bei ihrem ersten Lauf wirklich gefunden
# hat; die Liste kann nur schrumpfen und bricht in beide Richtungen
# (REGELN.md 6c).
GROSS_OFFEN = {
    # Sieben Anzeigen sind am 2026-12-02 gewandert: bereiche, bez,
    # geist, kern/heute, mond, zauber, zahlen rufen `AC_GROSS`, und
    # ihre sieben `bau-*.py` halten das jetzt mit
    # `pruefwerk.pruefe_grossschreibung` und einer Gegenprobe fest.
    #
    # `wiki/profil.js` stand hier zu Unrecht: Die Datei bildet aus
    # einem Namen Initialen — erster Buchstabe groß, Rest weg, Punkt
    # dahinter. Über `AC_GROSS` gebildet wäre daraus „Mandy." statt
    # „M." geworden. Die Regel hat eine Zeichenfolge geprüft und
    # nicht die Form, die sie meint (`REGELN.md` 6e, Punkt 1); sie
    # steht seit heute geschärft in `pruefwerk` samt Beispielen für
    # beide Richtungen.
    #
    # Bleibt der harte Fall, und zwar aus einem Grund, der nicht in
    # dieser Datei liegt: `niveau.js` wird als eigene Datei geladen,
    # auf allen 134 Seiten — auch auf den 67 handgemachten, die
    # `kern/fuellen.js` nirgends mit darauf haben. Solange das so
    # ist, hätte ein Aufruf von `AC_GROSS` dort keine Funktion
    # hinter sich. Und eine zweite Fassung „für den Fall" wäre
    # genau das, was diese Aufgabe abschafft. Die Zeile wandert
    # erst, wenn AC_GROSS auf jeder Seite liegt.
    'niveau/niveau.js':             'gr in formelText'}
_GROSS_STELLE = 'kern/fuellen.js'

# Eine Datei, die oben **und** in `quelltext/` liegt, wird hier nur
# einmal gezählt: Oben steht die Kopie, die Prüfung 7 aus der Quelle
# erneuert. Stünde sie auch in dieser Liste, müsste sie im selben
# Atemzug mit ihrer Quelle wandern — und eine Liste, deren Einträge
# aneinanderhängen, driftet (REGELN.md 6c). Was oben liegt und keine
# Quelle hat, ist dagegen selbst eine Quelle und zählt mit.
def _ist_kopie(q):
    return (wiki in q.parents
            and any(a.name == q.name and wiki not in a.parents
                    for a in hier.glob('*/*.js')))


gross_fassungen = sorted(q.relative_to(hier).as_posix() for q in quellen
                         if 'function AC_GROSS(' in q.read_text(encoding='utf-8'))
gross_eigene = set()
for q in quellen:
    name = q.relative_to(hier).as_posix()
    if name == _GROSS_STELLE or _ist_kopie(q):
        continue
    if pruefwerk.eigene_grossschreibung(q.read_text(encoding='utf-8')):
        gross_eigene.add(name)
neu_gross = sorted(gross_eigene - set(GROSS_OFFEN))
weg_gross = sorted(set(GROSS_OFFEN) - gross_eigene)
if gross_fassungen != [_GROSS_STELLE]:
    print(f'  AC_GROSS steht in: {", ".join(gross_fassungen) or "keiner Datei"}'
          f' — es gehört genau in {_GROSS_STELLE}')
    fehlgeschlagen.append('AC_GROSS steht nicht an einer Stelle')
if neu_gross:
    print('  EIGENE GROSSSCHREIBUNG: ' + ', '.join(neu_gross))
    print('      (ein Halbsatz fängt über AC_GROSS aus kern/fuellen.js groß an —')
    print('       REGELN.md Abschnitt 5, Aufgabe 65)')
    fehlgeschlagen.append('eine Datei baut sich ihre eigene Großschreibung')
if weg_gross:
    print('  EINTRAG ÜBERHOLT: ' + ', '.join(weg_gross) + ' braucht keine')
    print('      eigene Großschreibung mehr — Zeile aus GROSS_OFFEN nehmen')
    fehlgeschlagen.append('GROSS_OFFEN ist überholt')
if not neu_gross and not weg_gross and gross_fassungen == [_GROSS_STELLE]:
    print(f'  eine Stelle, an der ein Satz groß anfängt'
          f' — noch {len(GROSS_OFFEN)} Dateien mit eigener Fassung')

# ── Keine Rauchprobe führt ihren eigenen Ort (Aufgabe 114) ───────
# Am 2026-12-01 war `main` rot und eine halbe Stunde später von
# selbst wieder grün: `bau-zauber.py` rechnete die Planetenstunde
# mit Berlin nach, während das Probeprofil in Hamburg wohnt. An 330
# von 1440 Minuten des Tages nennen die beiden Orte einen anderen
# Stundenherrscher — so oft hatte die Prüfung unrecht, und sie ging
# nur durch, weil der Bau meist in den anderen Minuten lief.
#
# Die Regel steht als `pruefwerk.ort_aus_zweiter_hand` mit festen
# Beispielen darunter. Hier wird sie auf **jedes** Bauskript
# angewandt, denn eine Regel, die nur ihr eigener Ordner ruft, ist
# nach der ersten neuen Rauchprobe veraltet (REGELN.md Abschnitt 5).
ort_zweiter_hand = []
for b in sorted(hier.glob('*/bau-*.py')) + sorted(hier.glob('*/mach-*.py')):
    ort_zweiter_hand += pruefwerk.pruefe_ort_aus_zweiter_hand(
        b.read_text(encoding='utf-8'), b.relative_to(hier).as_posix())
if ort_zweiter_hand:
    for _z in ort_zweiter_hand[:6]:
        print('  ' + _z)
    fehlgeschlagen.append('eine Rauchprobe rechnet den Ort aus zweiter Hand')
else:
    print('  keine Rauchprobe rechnet mit einem Ort, den die Seite nicht hat')

# ── Wer eine Seite zeichnet, liest ihre Zahlen nach (Aufgabe 65) ──
# `pruefwerk.pruefe_dezimalpunkte` gibt es seit dem 2026-11-26, und
# sie fängt eine Fehlerklasse, die kein Blick in den Quelltext findet:
# Die Zahl entsteht erst beim Rendern. Gerufen hat sie lange genau
# ein Bau — und auf `reading.html` stand deshalb weiter „(1.6°)" und
# „Feuer 0.0 · Erde 6.0".
#
# Das ist dieselbe Lehre wie bei Aufgabe 95 und beim Regler darüber:
# **Eine Prüfung, die nicht aufgerufen wird, ist keine.** Hier wird
# nachgezählt, welcher Bau mit einer Rauchprobe sie am gezeichneten
# Text aufruft. Die Liste kann nur schrumpfen.
#
# Stand vom 2026-12-03: sechs Bauten dazu, und der erste davon hat
# gleich etwas gefunden — auf der **Startseite** stand „1.1°", „2.6°"
# und „Orbis 3.00°", also auf der Seite, die jede Besucherin zuerst
# sieht. `heute-app.js` hat die Zahl mit `toFixed` selbst zu Text
# gemacht, statt über `AC_KOMMA`; die Balkenbreite im `style` bleibt
# beim Punkt, weil CSS ihn verlangt.
#
# Was den Zuwachs vorher aufgehalten hat, lag in der Regel selbst:
# Sie las ein Geburtsdatum in deutscher Schreibung („9.3.1975") als
# krumme Zahl, und damit konnte keine Seite sie rufen, die Daten
# zeigt — die meisten Arbeitsseiten der Praxis also. Seit dem
# 2026-12-03 erkennt `pruefwerk` ein Datum an seiner Form
# (REGELN.md 6e, Punkt 1), und `praxis.html` ruft die Regel.
#
# Stand vom 2026-12-08: Das Ablesen selbst steht jetzt an einer
# Stelle. `pruefwerk.pruefe_gezeichneten_text(ziel)` zeichnet die
# gebaute Seite, liest ihren Text auf jeder Wissensstufe ab und hält
# ihn gegen die Zahlenregel — samt Gegenprobe. Damit ist aus „je Bau
# ein eigenes Stück Rauchprobe" eine Zeile geworden, und 17 Bauten
# sind an einem Tag dazugekommen. Was eine Seite dort künftig
# strenger prüft, prüft sie für alle auf einmal (REGELN.md 5).
#
# Zwei Bauten bleiben offen, und bei beiden liegt der Grund auf der
# Seite und nicht im Aufruf:
#   `rituale/bau-zauber.py` — „Vorbei ist es So, 22.11., 08:23 Uhr".
#     Das Datum ohne Jahr liest die Regel als krumme Zahl. Aufgabe 120
#     entscheidet, welcher der beiden Wege es wird.
#   `raeume/bau-raeume.py` — auf allen 13 Raumseiten steht der Orbis
#     als „1.4°", und zwar auf jeder Stufe. 63 mal `toFixed(1)` in
#     `raum-daten.js` und `raum-motor.js`, und `kern/fuellen.js` liegt
#     auf diesen Seiten nicht mit — also auch kein `AC_KOMMA`.
#     Aufgabe 126.
PUNKT_OFFEN = {'raeume/bau-raeume.py', 'rituale/bau-zauber.py'}
PUNKT_DURCH = {'oph/bau-oph.py', 'niveau/bau-reading.py',
               'bereiche/bau-bereiche.py', 'kern/bau-heute.py',
               'kern/bau-ich.py', 'mond/bau-mond.py',
               'werkstatt/bau-werkstatt.py', 'zahlen/bau-zahlen.py',
               'analyse/bau-analyse.py', 'begleitung/bau-begleitung.py',
               'bez/bau-bez.py', 'dossier/bau-dossier.py',
               'ereignis/bau-ereignis.py', 'geist/bau-geist.py',
               'haeuser/bau-haeuser.py', 'karte/bau-karte.py',
               'karte/bau-tiefe.py', 'leitfaden/bau-leitfaden.py',
               'monat/bau-monat.py', 'nd/bau-nd.py',
               'planeten/bau-planeten.py', 'start/bau-start.py',
               'zeit/bau-zeit.py', 'app/bau-app.py',
               'baukasten/bau-baukasten.py'}
# Ein Bau ohne eigene Seite kann keinen gezeichneten Text nachlesen.
# Das ist keine offene Aufgabe, sondern eine Begründung — sonst steht
# die Zeile für immer auf OFFEN und sagt jeden Morgen etwas Falsches.
PUNKT_OHNE_SEITE = {'schriften/bau-schriften.py': 'legt Schriftdateien ab,'
                                                  ' zeichnet keine Seite'}

_PUNKTAUFRUF = re.compile(r'\bpruefwerk\.(?:pruefe_dezimalpunkte'
                          r'|pruefe_gezeichneten_text)\s*\(')


def _ruft_punkt(quelle):
    return bool(_PUNKTAUFRUF.search(re.sub(r'(?m)^[ \t]*#.*$', '', quelle)))


# Feste Beispiele (REGELN.md 6e), dieselbe Falle wie beim Regler: Der
# Name steht auch im Kommentar daneben.
assert _ruft_punkt('fehler += pruefwerk.pruefe_dezimalpunkte(t, "x")')
assert _ruft_punkt('  for m in pruefwerk.pruefe_dezimalpunkte( t ):  # je Stufe')
assert not _ruft_punkt('# ruft pruefwerk.pruefe_dezimalpunkte(t) auf')
assert not _ruft_punkt('x = pruefe_dezimalpunkte')
assert not _ruft_punkt('')
# Seit dem 2026-12-08 zählt auch der gemeinsame Aufruf, der das
# Ablesen gleich mitbringt — er ruft die Zahlenregel in sich.
assert _ruft_punkt('fehler += pruefwerk.pruefe_gezeichneten_text(ziel)')
assert _ruft_punkt('raus = pruefwerk.pruefe_gezeichneten_text( z, breite=360 )')
assert not _ruft_punkt('# pruefwerk.pruefe_gezeichneten_text(ziel) kommt noch')
assert not _ruft_punkt('pruefe_gezeichneten_text(ziel)')

alle_bauten = {b.relative_to(hier).as_posix() for b in hier.glob('*/bau-*.py')}
punkt_ruft = {b for b in alle_bauten
              if _ruft_punkt((hier / b).read_text(encoding='utf-8'))}
punktfehler = []
if alle_bauten != PUNKT_OFFEN | PUNKT_DURCH | set(PUNKT_OHNE_SEITE):
    punktfehler.append('die Liste der Bauten stimmt nicht: '
                       + ', '.join(sorted(alle_bauten
                                          ^ (PUNKT_OFFEN | PUNKT_DURCH
                                             | set(PUNKT_OHNE_SEITE)))))
if set(PUNKT_OHNE_SEITE) & punkt_ruft:
    punktfehler.append('steht als „ohne Seite", liest aber nach: '
                       + ', '.join(sorted(set(PUNKT_OHNE_SEITE) & punkt_ruft))
                       + ' — die Begründung ist überholt')
if punkt_ruft - PUNKT_DURCH:
    punktfehler.append('liest die Zahlen nach, steht aber unter OFFEN: '
                       + ', '.join(sorted(punkt_ruft - PUNKT_DURCH))
                       + ' — nach PUNKT_DURCH verschieben')
if PUNKT_DURCH - punkt_ruft:
    punktfehler.append('steht unter DURCH, liest aber nicht nach: '
                       + ', '.join(sorted(PUNKT_DURCH - punkt_ruft)))
if punktfehler:
    for r in punktfehler:
        print('  ZAHLEN: ' + r)
    fehlgeschlagen.append('die Zahlenprüfung wird nicht überall gerufen')
else:
    print(f'  {len(punkt_ruft)} von'
          f' {len(alle_bauten) - len(PUNKT_OHNE_SEITE)} Bauten mit eigener'
          ' Seite lesen die Zahlen der gezeichneten Seite nach'
          + (f' — noch {len(PUNKT_OFFEN)} offen' if PUNKT_OFFEN else ''))

# ── Wer deutschen Text baut, lässt ihn groß (Aufgabe 66) ──────
# `REGELN.md` Abschnitt 4 sagt seit Monaten: „Niemals `toLowerCase`
# auf deutschen Text — das ist beim Bauen verboten und wird geprüft."
# Geprüft haben es am 28.11. neun von siebenundzwanzig Bauten, in
# fünf verschiedenen Fassungen — und die letzte Stelle im ganzen
# Quelltext stand in `werkstatt-app.js`, also genau dort, wo keine
# davon hinsah: Aus dem Reading für „Müller" wurde die Datei
# „reading-müller".
#
# Dieselbe Lehre wie bei AC_FUELL, AC_KOMMA und AC_GROSS: Fünf
# Fassungen heißt, dass vier veraltet sind, sobald eine klüger wird.
# Die Regel steht jetzt als `pruefwerk.pruefe_kein_kleinschreiben` an
# einer Stelle. Hier wird nachgezählt, wer sie ruft; wer eine eigene
# Fassung führt, steht unter OFFEN. Die Liste kann nur schrumpfen und
# bricht in beide Richtungen.
KLEIN_DURCH = {'werkstatt/bau-werkstatt.py'}
_KLEINAUFRUF = re.compile(r'\bpruefwerk\.pruefe_kein_kleinschreiben\s*\(')


def _ruft_klein(quelle):
    return bool(_KLEINAUFRUF.search(re.sub(r'(?m)^[ \t]*#.*$', '', quelle)))


# Feste Beispiele (REGELN.md 6e), dieselbe Falle wie bei den Zahlen:
# Der Name steht auch im Kommentar daneben.
assert _ruft_klein('fehler += pruefwerk.pruefe_kein_kleinschreiben(q, d)')
assert _ruft_klein('  for m in pruefwerk.pruefe_kein_kleinschreiben( q, d ):')
assert not _ruft_klein('# ruft pruefwerk.pruefe_kein_kleinschreiben(q, d) auf')
assert not _ruft_klein('x = pruefe_kein_kleinschreiben')
assert not _ruft_klein('')

KLEIN_OFFEN = alle_bauten - KLEIN_DURCH
klein_ruft = {b for b in alle_bauten
              if _ruft_klein((hier / b).read_text(encoding='utf-8'))}
kleinfehler = []
if klein_ruft - KLEIN_DURCH:
    kleinfehler.append('ruft die gemeinsame Regel, steht aber unter OFFEN: '
                       + ', '.join(sorted(klein_ruft - KLEIN_DURCH))
                       + ' — nach KLEIN_DURCH verschieben')
if KLEIN_DURCH - klein_ruft:
    kleinfehler.append('steht unter DURCH, ruft die Regel aber nicht: '
                       + ', '.join(sorted(KLEIN_DURCH - klein_ruft)))
if kleinfehler:
    for r in kleinfehler:
        print('  KLEINSCHREIBUNG: ' + r)
    fehlgeschlagen.append('die Kleinschreibregel wird nicht überall gerufen')
else:
    print(f'  {len(klein_ruft)} von {len(alle_bauten)} Bauten halten die '
          f'deutsche Großschreibung über die gemeinsame Regel'
          f' — noch {len(KLEIN_OFFEN)} mit eigener Fassung oder ohne')

# ── Wer den großen Satzanfang ruft, hält ihn fest (Aufgabe 99) ──
# `GROSS_OFFEN` weiter oben zählt die Dateien, die sich die
# Umwandlung noch selbst bauen. Es zählt aber nicht, welcher **Bau**
# dagegen verriegelt ist — und das ist die Lücke, an der diese
# Fehlerklasse zurückkommt: Eine Anzeige, die heute `AC_GROSS` ruft,
# darf morgen wieder `charAt(0).toUpperCase()` schreiben, solange
# ihr Bau nicht hinsieht. Dieselbe Lehre wie bei Aufgabe 100 und 95:
# **Eine Prüfung, die nicht aufgerufen wird, ist keine.**
#
# Deshalb steht hier, wer `pruefwerk.pruefe_grossschreibung` ruft.
# Die Liste kann nur wachsen und bricht in beide Richtungen: Wer
# aufhört zu rufen, wird rot; wer anfängt, ohne hier zu stehen,
# ebenso.
GROSSBAU_DURCH = {
    'bereiche/bau-bereiche.py', 'bez/bau-bez.py', 'ereignis/bau-ereignis.py',
    'geist/bau-geist.py', 'kern/bau-heute.py', 'mond/bau-mond.py',
    'niveau/bau-reading.py', 'rituale/bau-zauber.py',
    'werkstatt/bau-werkstatt.py', 'zahlen/bau-zahlen.py'}
_GROSSAUFRUF = re.compile(r'\bpruefwerk\.pruefe_grossschreibung\s*\(')


def _ruft_gross(quelle):
    return bool(_GROSSAUFRUF.search(re.sub(r'(?m)^[ \t]*#.*$', '', quelle)))


# Feste Beispiele (REGELN.md 6e): derselbe Name steht auch im
# Kommentar daneben und in der Meldung.
assert _ruft_gross("fehler += pruefwerk.pruefe_grossschreibung(app, 'a.js')")
assert _ruft_gross("  if not pruefwerk.pruefe_grossschreibung( _mit, 'a.js' ):")
assert not _ruft_gross('# ruft pruefwerk.pruefe_grossschreibung(app, d) auf')
assert not _ruft_gross('x = pruefe_grossschreibung')
assert not _ruft_gross('')

gross_ruft = {b for b in alle_bauten
              if _ruft_gross((hier / b).read_text(encoding='utf-8'))}
grossfehler = []
if GROSSBAU_DURCH - alle_bauten:
    grossfehler.append('steht unter DURCH, ist aber kein Bau: '
                       + ', '.join(sorted(GROSSBAU_DURCH - alle_bauten)))
if gross_ruft - GROSSBAU_DURCH:
    grossfehler.append('ruft die gemeinsame Regel, steht aber nicht unter '
                       'DURCH: ' + ', '.join(sorted(gross_ruft - GROSSBAU_DURCH))
                       + ' — nach GROSSBAU_DURCH aufnehmen')
if GROSSBAU_DURCH - gross_ruft:
    grossfehler.append('steht unter DURCH, ruft die Regel aber nicht: '
                       + ', '.join(sorted(GROSSBAU_DURCH - gross_ruft))
                       + ' — der Riegel ist aus dem Bau gefallen')
if grossfehler:
    for r in grossfehler:
        print('  GROSSER ANFANG: ' + r)
    fehlgeschlagen.append('der Riegel gegen die eigene Großschreibung wird '
                          'nicht überall gerufen')
else:
    print(f'  {len(gross_ruft)} von {len(alle_bauten)} Bauten verriegeln den'
          f' großen Satzanfang gegen eine eigene Fassung')

# ── Auf Stufe 0 kein Fachwort — eine Liste, nicht acht (Aufgabe 101)
# `REGELN.md` Abschnitt 2 ist die Grundregel der Plattform, und
# Abschnitt 5 verlangt sie von jedem `bau-*.py`. Die Wortliste dazu
# stand bis zum 2026-12-04 in acht Bauten einzeln, in acht
# verschiedenen Fassungen — fünf davon noch ein zweites Mal als
# JS-Kopie in der Rauchprobe, also dreizehn Fassungen für eine Regel.
# Das ist die Lage von `pruefe_handgriffe` vor dem 5.11.: Nach der
# ersten Verschärfung sind zwölf davon veraltet.
#
# Dieselbe Lehre wie bei den Zahlen und beim großen Satzanfang: Eine
# Prüfung, die nicht aufgerufen wird, ist keine. Wer sie ruft, wird
# hier nachgezählt, und die Liste kann nur schrumpfen.
#
# Die Vereinigung der acht war selbst der Befund: Jede kannte Wörter,
# die den anderen sieben fehlten, und beim ersten Aufruf fiel sofort
# etwas auf — auf `ereignisse-lesen.html` stand auf Stufe 0 „ein
# Planet dreht" und die Liste fremder Rechner mit „Progressionen"
# darin. Beides ist repariert.
STUFE0_OFFEN = {
    'analyse/bau-analyse.py', 'baukasten/bau-baukasten.py',
    'begleitung/bau-begleitung.py', 'dossier/bau-dossier.py',
    'geist/bau-geist.py', 'haeuser/bau-haeuser.py',
    'karte/bau-karte.py', 'karte/bau-tiefe.py',
    'kern/bau-heute.py', 'mond/bau-mond.py', 'oph/bau-oph.py',
    'planeten/bau-planeten.py', 'raeume/bau-raeume.py',
    'rituale/bau-zauber.py', 'schriften/bau-schriften.py',
    'start/bau-start.py', 'werkstatt/bau-werkstatt.py',
    'zahlen/bau-zahlen.py', 'zeit/bau-zeit.py'}
STUFE0_DURCH = {'app/bau-app.py', 'bereiche/bau-bereiche.py',
                'bez/bau-bez.py', 'ereignis/bau-ereignis.py',
                'kern/bau-ich.py', 'leitfaden/bau-leitfaden.py',
                'monat/bau-monat.py', 'nd/bau-nd.py',
                'niveau/bau-reading.py'}

# Gerufen wird auf zwei Wegen, und beide zählen: `pruefe_stufe0` liest
# den Text in Python, `stufe0_js` gibt dieselbe Liste samt Gegenprobe
# an eine Rauchprobe heraus, die im Browser entscheidet.
_STUFE0AUFRUF = re.compile(r'\bpruefwerk\.(?:pruefe_stufe0|stufe0_js)\s*\(')


def _ruft_stufe0(quelle):
    return bool(_STUFE0AUFRUF.search(re.sub(r'(?m)^[ \t]*#.*$', '', quelle)))


# Feste Beispiele (REGELN.md 6e), dieselbe Falle wie bei den Zahlen:
# Der Name steht auch im Kommentar daneben.
assert _ruft_stufe0('fehler += pruefwerk.pruefe_stufe0(t, "x")')
assert _ruft_stufe0("probe.replace('/*S*/', pruefwerk.stufe0_js(extra=('MC',)))")
assert _ruft_stufe0('  for m in pruefwerk.pruefe_stufe0( t ):  # je Stufe')
assert not _ruft_stufe0('# ruft pruefwerk.pruefe_stufe0(t) auf')
assert not _ruft_stufe0('x = pruefe_stufe0')
assert not _ruft_stufe0('')

stufe0_ruft = {b for b in alle_bauten
               if _ruft_stufe0((hier / b).read_text(encoding='utf-8'))}
stufe0fehler = []
if alle_bauten != STUFE0_OFFEN | STUFE0_DURCH:
    stufe0fehler.append('die Liste der Bauten stimmt nicht: '
                        + ', '.join(sorted(alle_bauten
                                           ^ (STUFE0_OFFEN | STUFE0_DURCH))))
if stufe0_ruft - STUFE0_DURCH:
    stufe0fehler.append('ruft die gemeinsame Liste, steht aber unter OFFEN: '
                        + ', '.join(sorted(stufe0_ruft - STUFE0_DURCH))
                        + ' — nach STUFE0_DURCH verschieben')
if STUFE0_DURCH - stufe0_ruft:
    stufe0fehler.append('steht unter DURCH, ruft die Liste aber nicht: '
                        + ', '.join(sorted(STUFE0_DURCH - stufe0_ruft))
                        + ' — der Riegel ist aus dem Bau gefallen')
if stufe0fehler:
    for r in stufe0fehler:
        print('  STUFE 0: ' + r)
    fehlgeschlagen.append('die Stufe-0-Regel wird nicht überall gerufen')
else:
    print(f'  {len(stufe0_ruft)} von {len(alle_bauten)} Bauten halten Stufe 0'
          f' über die gemeinsame Wortliste frei von Fachsprache'
          f' — noch {len(STUFE0_OFFEN)} mit eigener Fassung oder ohne')

print('=' * 62)
print(f'  {time.time() - t0:.0f} Sekunden')
if fehlgeschlagen:
    print(f'  FEHLGESCHLAGEN: {", ".join(fehlgeschlagen)}')
    print('  → nicht ausliefern')
    sys.exit(1)
print('  alles steht')
