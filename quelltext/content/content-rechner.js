/* ───────────────────────────────────────────────────────────────
   content-rechner.js — rechnet die Wochenlage für Beiträge.

   Läuft in node, nicht im Browser:  node content/content-rechner.js
   Gibt JSON auf die Standardausgabe. mach-content.py macht daraus
   die fertigen Entwürfe.

   Grundgedanke: Ein Beitrag darf nichts behaupten, was die Plattform
   nicht auch sagt. Deshalb kommen die Texte aus denselben Dateien —
   bereiche/bereich-daten.js — und die Rechnung aus derselben Engine.

   Ohne Geburtsdaten gibt es keine natalen Punkte. Was ohne sie geht,
   ist die Häuserlage nach Aszendent: Wer wann welchen Aszendenten
   hat, bei dem fällt ein Durchgang in ein anderes Lebensfeld. Genau
   das ist das Format „nach Aszendent" — und es ist ehrlich, weil es
   nichts über die Person behauptet, was man nicht ausrechnen kann.
   ─────────────────────────────────────────────────────────────── */
'use strict';
const fs = require('fs'), path = require('path');
const wurzel = path.join(__dirname, '..');

function laden(dateien){
  const code = dateien.map(f => fs.readFileSync(path.join(wurzel, f), 'utf8')).join('\n;\n');
  const f = new Function('window', 'console', 'document', code +
    '\n;return {window:window, lon:lon, jdFromUT:jdFromUT, datVon:datVon, rueck:rueck};');
  const fensterAttrappe = {};
  /* ritual.js und himmel.js fassen beim Laden nichts im Dokument an,
     brauchen aber ein Objekt, das es gibt. */
  const docAttrappe = { addEventListener(){}, getElementById(){ return null; },
                        querySelectorAll(){ return []; }, readyState:'complete' };
  return f(fensterAttrappe, console, docAttrappe);
}

/* lebensbereiche.js muss vor bereich-rechner.js stehen: der Rechner
   liest die Liste der Bereiche beim Laden aus window.AC_LB. Fehlt sie,
   ist AC_BER.BEREICHE leer, und jeder Bereich im Entwurf wird leer —
   ohne dass etwas abstürzt. Darum prüft `pflicht` unten nach. */
const U = laden(['rituale/engine.js', 'rituale/ritual.js',
                 'bereiche/lebensbereiche.js',
                 'bereiche/bereich-rechner.js', 'bereiche/bereich-daten.js']);
const AC   = U.window.AC_BER;
const DAT  = U.window.AC_BDAT;
const BOARD= U.window.AC_BOARD;
const { lon, jdFromUT, datVon, rueck } = U;

/* ── Pflichtvorrat ───────────────────────────────────────────
   Wenn eine der Quelldateien umgebaut wird und eine Liste
   anderswo landet, bleibt hier eine leere Liste übrig. Der
   Entwurf entsteht dann trotzdem — nur ohne Inhalt. Das ist die
   Fehlerklasse, die einmal durchgegangen ist. Also: früh und
   laut abbrechen, statt still leere Beiträge zu schreiben. */
function pflicht(name, liste){
  if(!Array.isArray(liste) || !liste.length){
    console.error(`content-rechner.js: ${name} ist leer. Wahrscheinlich ` +
      'lädt die Liste in `laden([...])` nicht mehr mit — prüfe, welche ' +
      'Datei window.AC_LB, window.AC_BER bzw. window.AC_BDAT setzt.');
    process.exit(1);
  }
}
pflicht('AC_BER.BEREICHE', AC && AC.BEREICHE);
pflicht('AC_BDAT.EHRLICH', DAT && DAT.EHRLICH);
/* Die Blockbeschriftungen der Bereichsseite. Ein Reel ist eine
   Bildschirmaufnahme: Die Anweisung „filme Block X" muss einen Block
   nennen, den es gibt, und zwar den, aus dem der Sprechtext kommt.
   Darum kommen die Namen von hier und nicht aus mach-content.py —
   sonst zeigt die Aufnahme irgendwann einen anderen Block als den,
   den die Stimme vorliest. */
pflicht('AC_BDAT.SEITE.bloecke', DAT && DAT.SEITE && DAT.SEITE.bloecke);
if(DAT && AC) for(const B of AC.BEREICHE){
  const T = DAT.BER[B.k];
  if(!T || !T.frage || !T.worum || !T.meistern){
    console.error(`content-rechner.js: zum Bereich „${B.k}" fehlen Texte in AC_BDAT.BER.`);
    process.exit(1);
  }
}

const ZEICHEN = ['Widder','Stier','Zwillinge','Krebs','Löwe','Jungfrau',
                 'Waage','Skorpion','Schütze','Steinbock','Wassermann','Fische'];
const MONAT = ['Januar','Februar','März','April','Mai','Juni','Juli',
               'August','September','Oktober','November','Dezember'];

function nrm(x){ x=x%360; return x<0?x+360:x; }
function zeichenVon(l){ return Math.floor(nrm(l)/30); }

/* Welches Haus trifft eine Länge bei gegebenem Aszendenten-Zeichen?
   Whole Sign: das Zeichen des Aszendenten ist das erste Haus. */
function hausBei(ascZeichen, l){
  return ((zeichenVon(l) - ascZeichen) % 12 + 12) % 12 + 1;
}

/* Welcher Lebensbereich gehört zu einem Haus?
   Erst der, dessen Kernhaus es ist. Sonst der, bei dem das Haus am
   weitesten vorn in der eigenen Liste steht — denn diese Reihenfolge
   ist in lebensbereiche.js Absicht: das erste Feld ist das Kernfeld.
   Vorher wurde einfach der erste Bereich der Gesamtliste genommen,
   der das Haus irgendwo führt. Das ist aber die Reihenfolge der
   Datei, keine Aussage über das Haus: Haus 12 landete damit bei
   „Gesundheit" (dort an dritter Stelle) statt bei „Umbruch" (dort an
   zweiter) — nur weil Gesundheit in der Datei weiter oben steht. */
function bereichZuHaus(h){
  const L = AC.BEREICHE;
  for(const B of L) if(B.haeuser[0] === h) return B;
  let beste = null, besterRang = 99;
  for(const B of L){
    const i = B.haeuser.indexOf(h);
    if(i >= 0 && i < besterRang){ besterRang = i; beste = B; }
  }
  return beste;
}

/* Jedes Haus muss bei einem Bereich landen — sonst steht im Karussell
   für einen Aszendenten nichts. */
for(let h = 1; h <= 12; h++){
  if(!bereichZuHaus(h)){
    console.error(`content-rechner.js: zu Haus ${h} gehört kein Lebensbereich.`);
    process.exit(1);
  }
}

function datum(jd){
  const d = datVon(jd);
  return { tag:d.getUTCDate(), monat:MONAT[d.getUTCMonth()], jahr:d.getUTCFullYear(),
           kurz:`${d.getUTCDate()}. ${MONAT[d.getUTCMonth()]}`,
           iso:d.toISOString().slice(0,10) };
}

/* ── Jetzt ──────────────────────────────────────────────────── */
const n = new Date();
const jd = jdFromUT(n.getUTCFullYear(), n.getUTCMonth()+1, n.getUTCDate(),
                    n.getUTCHours() + n.getUTCMinutes()/60);

/* ── Welche Woche dieser Entwurf ist ────────────────────────
   Der Entwurf wird sonntags erzeugt und gilt für die Woche danach.
   Also: die ISO-Woche, in der *morgen* liegt. Läuft das Skript an
   einem Werktag nachgezogen, bleibt es bei der laufenden Woche.

   Vorher stand hier eine Näherungsformel (Tage seit 1. Januar durch
   sieben). Deren Wochengrenze lag zwischen Freitag und Samstag, und
   am Jahreswechsel zählte sie das Kalenderjahr statt des ISO-Jahres.
   Für den Dateinamen ging das meistens gut aus; als Fenster für die
   Frage „liegt dieses Datum in der Woche?" ist es nicht brauchbar. */
function isoWoche(d){
  const t = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate());
  const versatz = (new Date(t).getUTCDay() + 6) % 7;      /* Mo=0 … So=6 */
  const montag = new Date(t - versatz * 86400000);
  const donnerstag = new Date(montag.getTime() + 3 * 86400000);
  const jan1 = Date.UTC(donnerstag.getUTCFullYear(), 0, 1);
  return { jahr: donnerstag.getUTCFullYear(),
           nr: Math.floor((donnerstag - jan1) / 86400000 / 7) + 1,
           montag };
}
const W = isoWoche(new Date(n.getTime() + 86400000));
const woche = `${W.jahr}-KW${String(W.nr).padStart(2, '0')}`;
const sonntag = new Date(W.montag.getTime() + 6 * 86400000);
const jdWocheAb = jdFromUT(W.montag.getUTCFullYear(), W.montag.getUTCMonth() + 1,
                           W.montag.getUTCDate(), 0);
const jdWocheBis = jdWocheAb + 7;

/* ── 1 · Wo die langsamen Wanderer stehen ───────────────────── */
const LANGSAM = ['Jupiter','Saturn','Uranus','Neptun','Pluto'];
const stand = LANGSAM.map(k => {
  const l = lon(k, jd), z = zeichenVon(l);
  /* Wann verlässt er dieses Zeichen?

     Der Schritt von fünf Tagen findet nur das Fenster, in dem der
     Wechsel liegt — nicht den Tag. Genau so stand das Datum in den
     Entwürfen: KW47 nannte für Jupiter den 28. Juli 2027, KW48 den
     30., KW49 den 27. Dreimal dasselbe Ereignis, dreimal ein anderer
     Tag, je nachdem, wo das Raster gerade hinfiel. Im Beitrag steht
     das als glatter Satz („Jupiter bleibt bis zum … im Löwen"), und
     der Entwurf behauptet von sich „gerechnet, nicht erfunden". Also
     wird das Fenster danach halbiert, bis der Tag feststeht. */
  let ende = null;
  for(let t = jd; t < jd + 8000; t += 5){
    if(zeichenVon(lon(k, t)) !== z){ ende = t; break; }
  }
  /* Wie breit das Fenster am Ende noch ist, geht als Zahl mit nach
     oben: `bisUnschaerfe` in Tagen. mach-content.py prüft sie und sagt
     im Klartext, was schiefliegt, wenn sie zu groß ist. Die Meldung
     gehört dorthin und nicht hierher — in einem Rechner steht kein
     Satz (PRODUKT.md Abschnitt 7). */
  let unschaerfe = null;
  if(ende !== null){
    let drin = ende - 5, drauss = ende;
    for(let i = 0; i < 32 && drauss - drin > 1/1440; i++){
      const m = (drin + drauss) / 2;
      if(zeichenVon(lon(k, m)) !== z) drauss = m; else drin = m;
    }
    ende = drauss;
    unschaerfe = drauss - drin;
  }
  return { planet:k, zeichen:z, zeichenName:ZEICHEN[z],
           rueck:rueck(k, jd),
           bis: ende ? datum(ende) : null,
           bisUnschaerfe: unschaerfe,
           tageNoch: ende ? Math.round(ende - jd) : null };
});

/* ── 2 · Was diese Woche ein Datum hat ──────────────────────── */
const lunationen = (BOARD.lunationen(jd, jd + 16) || []).map(l => {
  const ml = lon('Mond', l.jd), z = zeichenVon(ml);
  return { art:l.art, jd:l.jd, zeichen:z, zeichenName:ZEICHEN[z], datum:datum(l.jd) };
});
const stationen = (BOARD.stationen(jd, 16) || []).map(s => {
  const z = zeichenVon(s.lon);
  return { planet:s.planet, direkt:s.direkt, jd:s.jd,
           zeichen:z, zeichenName:ZEICHEN[z], datum:datum(s.jd) };
});

/* ── 3 · Dasselbe, für jeden Aszendenten übersetzt ───────────
   Das ist der eigentliche Inhalt: zwölf Fassungen einer Lage. */
function nachAszendent(l){
  return ZEICHEN.map((asz, i) => {
    const h = hausBei(i, l), B = bereichZuHaus(h);
    const T = B ? DAT.BER[B.k] : null;
    return { aszendent:asz, haus:h,
             /* Trifft der Durchgang das Kernfeld des Bereichs oder ein
                Nebenfeld? lebensbereiche.js sagt: das erste Haus eines
                Bereichs ist das Kernfeld und wiegt beim Rechnen doppelt.
                Zehn Bereiche auf zwölf Häuser heißt zwangsläufig, dass
                zwei Aszendenten denselben Bereich bekommen — ohne diese
                Unterscheidung stehen im Karussell zwei gleiche Bilder. */
             kern: B ? B.haeuser[0] === h : null,
             bereich: B ? B.name : null,
             bereichK: B ? B.k : null,
             worum: T ? T.worum : null,
             dauerthema: T ? T.meistern : null };
  });
}

/* Der stärkste Vorgang der Woche — nach dieser Rangfolge:
   ein Wendepunkt schlägt eine Lunation, eine Lunation schlägt
   den reinen Dauerstand.

   Gewählt wird nur aus dem, was *in dieser Woche* liegt. Die Listen
   oben reichen 16 Tage voraus, weil die Vorschau unten am Entwurf
   das braucht — als Aufhänger war diese Spanne aber zu weit: Ein
   Vollmond neun Tage später wurde zum Montagsbeitrag einer Woche,
   in der er nicht stattfindet, und eine Woche danach noch einmal.
   Derselbe Vorgang zweimal, und beide Male zu früh. Der Takt in
   CONTENT-REGELN.md sagt „was diese Woche ansteht" — also genau
   dieses Fenster. */
const inWoche = x => x.jd >= jdWocheAb && x.jd < jdWocheBis;
const wStationen = stationen.filter(inWoche);
const wLunationen = lunationen.filter(inWoche);

let aufhaenger = null;
if(wStationen.length){
  const s = wStationen[0];
  aufhaenger = {
    art:'station', planet:s.planet, datum:s.datum,
    zeichenName:s.zeichenName, direkt:s.direkt,
    was: DAT.WAND[s.planet] ? DAT.WAND[s.planet].was : '',
    /* `tempo` sagt, über welche Spanne so ein Durchgang läuft. Die
       Plattform hat den Satz zu jedem Wanderer, und er wanderte bis
       jetzt nicht mit nach oben — der Entwurf hängte die Beschreibung
       eines halben Jahres damit an ein einzelnes Datum. */
    tempo: DAT.WAND[s.planet] ? DAT.WAND[s.planet].tempo : '',
    tun: DAT.WAND[s.planet] ? DAT.WAND[s.planet].tun : '',
    nutzen: DAT.WAND[s.planet] ? DAT.WAND[s.planet].nutzen : '',
    proAszendent: nachAszendent(lon(s.planet, s.jd))
  };
} else if(wLunationen.length){
  const l = wLunationen[0];
  aufhaenger = {
    art:'lunation', mondart:l.art, datum:l.datum, zeichenName:l.zeichenName,
    proAszendent: nachAszendent(lon('Mond', l.jd))
  };
} else {
  /* Keine Woche ohne Aufhänger: dann trägt der Dauerstand. Genommen
     wird der Wanderer, dessen Zeichenwechsel am nächsten liegt — der
     einzige Dauerstand, zu dem ein Datum in Sichtweite gehört. Eine
     Rotation nach Wochennummer wäre abwechslungsreicher, holt aber
     Pluto mit einem Wechsel in siebzehn Jahren in einen Beitrag,
     der von dieser Woche handeln soll. */
  const s = stand.slice().sort((a, b) =>
    (a.tageNoch === null) - (b.tageNoch === null) ||
    (a.tageNoch || 0) - (b.tageNoch || 0))[0];
  aufhaenger = {
    art:'stand', planet:s.planet, zeichenName:s.zeichenName, bis:s.bis,
    rueck:s.rueck,
    was: DAT.WAND[s.planet] ? DAT.WAND[s.planet].was : '',
    tempo: DAT.WAND[s.planet] ? DAT.WAND[s.planet].tempo : '',
    tun: DAT.WAND[s.planet] ? DAT.WAND[s.planet].tun : '',
    nutzen: DAT.WAND[s.planet] ? DAT.WAND[s.planet].nutzen : '',
    proAszendent: nachAszendent(lon(s.planet, jd))
  };
}

/* ── 4 · Die Bereiche als Dauervorrat ────────────────────────
   Unabhängig von der Woche: zehn Themen, die immer gehen. */
const bereiche = AC.BEREICHE.map(B => {
  const T = DAT.BER[B.k];
  return { k:B.k, name:B.name, frage:T.frage, worum:T.worum,
           dauerthema:T.meistern, haeuser:B.haeuser };
});

/* ── 5 · Die ehrlichen Sätze ─────────────────────────────────
   Das Material, aus dem die stärksten Beiträge werden. */
const ehrlich = DAT.EHRLICH.map(e => ({ frage:e.f, antwort:e.a }));

console.log(JSON.stringify({
  erzeugt: n.toISOString().slice(0, 16).replace('T', ' '),
  woche,
  wocheVon: W.montag.toISOString().slice(0, 10),
  wocheBis: sonntag.toISOString().slice(0, 10),
  stand, lunationen, stationen, aufhaenger, bereiche, ehrlich,
  bloecke: DAT.SEITE.bloecke
}, null, 1));
