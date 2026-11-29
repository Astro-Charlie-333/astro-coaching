/* Astro-Charlie · Ereignisse lesen — die Mechanik.
   Ordnet einer Mischung eine Satzfassung und eine Lautstärke zu.
   Weiß nichts vom Himmel und nichts von der Anzeige.

   Seit dem 2026-11-29 (Aufgabe 97) weiß sie auch nichts von Sätzen
   mehr. Vorher standen hier die zehn Kräfte in Alltagssprache, die
   zwölf Stile, die zwölf Lebensbereiche, die fünf Verbindungen in
   zwei Registern und die fünf Lautstärketexte — und `satz()` klebte
   daraus den Satz der Seite zusammen, mitsamt zehnmal „dein" von
   Hand. Eine dieser Tafeln stand dabei zweimal im Haus: `P0` hier
   und `punkt` in ereignis-daten.js, Wort für Wort gleich. Gedruckt
   hat die Seite beide Male dasselbe; aufgefallen wäre es erst, wenn
   eine der beiden sich ändert (REGELN.md Abschnitt 5).

   `PRODUKT.md` Abschnitt 7 verlangt, dass diese Datei ohne eine
   einzige Änderung in eine andere Umgebung umzieht. Das kann nur
   eine, in der kein deutscher Satz steht. Was hier herauskommt, sind
   Schlüssel und Zahlen; die Worte dazu stehen in ereignis-daten.js,
   eingesetzt wird in ereignis-app.js. Gehalten wird das von
   bau-ereignis.py mit denselben zwei Riegeln, die die Anzeige
   satzfrei halten. */
(function(){
'use strict';

/* Der Schlüsselraum. Ein Planet heißt nach seinem Schlüssel — das
   ist kein Satz, sondern der Name, unter dem Daten und Anzeige ihn
   nachschlagen. Zeichen, Häuser und Winkel sind Zahlen von 0 an.
   Welches Wort auf welcher Stufe dazu auf der Seite steht,
   entscheidet diese Datei nicht. */
var PLANETEN = ['Sonne','Mond','Merkur','Venus','Mars','Jupiter','Saturn','Uranus','Neptun','Pluto'];
var ZEICHEN_ZAHL = 12, HAEUSER_ZAHL = 12, WINKEL_ZAHL = 5;

/* ── Lautstärke aus dem Orbis ──────────────────────────────
   `s` ist der Schlüssel, unter dem Name und Satz dazu in EG_T.laut
   stehen. `k` ist die Rangzahl: höher heißt lauter. */
var STUFEN_ORB = [
 { bis:0.5, k:3, s:'voll' },
 { bis:1.0, k:3, s:'sehreng' },
 { bis:2.0, k:2, s:'eng' },
 { bis:3.0, k:1, s:'spuerbar' },
 { bis:99,  k:0, s:'hintergrund' }
];
function laut(orbis){
  for(var i=0;i<STUFEN_ORB.length;i++) if(orbis<=STUFEN_ORB[i].bis) return STUFEN_ORB[i];
  return STUFEN_ORB[STUFEN_ORB.length-1];
}

/* ── Abgeleitete Häuser ────────────────────────────────── */
function abgeleitet(hausDerPerson, gesuchtesHaus){
  var h = ((hausDerPerson-1 + gesuchtesHaus-1) % 12) + 1;
  return h;
}

/* ── Welche Satzfassung die Stufe verlangt ─────────────────
   Vier Fassungen für fünf Stufen: Stufe 0 bleibt in
   Alltagssprache, Stufe 1 nennt die Namen und ordnet sie ein, ab
   Stufe 2 steht die Mechanik da, ab Stufe 3 dazu der Orbis. Die
   Vorlagen dazu stehen unter diesen Schlüsseln in EG_T.satz. */
function fassung(stufe){
  if(stufe <= 0) return 'alltag';
  if(stufe === 1) return 'name';
  if(stufe < 3)   return 'fach';
  return 'fachgrad';
}

/* ── Der Satz, als Schlüssel ───────────────────────────── */
function satz(w, stufe){
  var pi = PLANETEN.indexOf(w.planet);
  if(pi < 0) pi = 0;
  return { fassung: fassung(stufe), planet: PLANETEN[pi],
           zeichen: w.zeichen, haus: w.haus, winkel: w.aspekt,
           laut: laut(w.orbis).s, orbis: w.orbis };
}

/* ── Die Zerlegung in die fünf Bausteine ───────────────────
   `art` sagt, aus welcher Tafel das Wort kommt, `fach`, in welchem
   Register. Die Beschriftung der Zeile steht nicht hier: sie ist
   die Frage der Bausteinkarte und steht dort genau einmal. */
function zerlegung(w, stufe){
  var fach = stufe >= 2;
  return [
   { nr:1, art:'planet',  fach:fach, wert:satz(w, stufe).planet },
   { nr:2, art:'zeichen', fach:fach, wert:w.zeichen },
   { nr:3, art:'haus',    fach:fach, wert:w.haus },
   { nr:4, art:'winkel',  fach:fach, wert:w.aspekt },
   { nr:5, art:'laut',    fach:fach, wert:laut(w.orbis).s, orbis:w.orbis }
  ];
}

/* Die Werte des Reglers. Der Startwert MUSS einer davon sein, sonst zeigt
   die Auswahl etwas anderes an als der Satz sagt. Geprüft in _test-ereignis.js. */
var ORBWERTE = [0.2, 0.5, 1.0, 2.0, 3.0, 4.5];
var START = { planet:'Venus', zeichen:1, haus:4, aspekt:2, orbis:1.0 };

function zufall(){
  var r = function(n){ return Math.floor(Math.random()*n); };
  return { planet: PLANETEN[r(PLANETEN.length)], zeichen: r(ZEICHEN_ZAHL),
           haus: r(HAEUSER_ZAHL), aspekt: r(WINKEL_ZAHL),
           orbis: ORBWERTE[r(ORBWERTE.length)] };
}

window.AC_EREIGR = {
  PLANETEN:PLANETEN, ZEICHEN_ZAHL:ZEICHEN_ZAHL,
  HAEUSER_ZAHL:HAEUSER_ZAHL, WINKEL_ZAHL:WINKEL_ZAHL,
  STUFEN_ORB:STUFEN_ORB, ORBWERTE:ORBWERTE, START:START,
  laut:laut, abgeleitet:abgeleitet, fassung:fassung,
  satz:satz, zerlegung:zerlegung, zufall:zufall
};
})();
