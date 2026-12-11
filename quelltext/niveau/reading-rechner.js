/* ── Was im Chart steht ───────────────────────────────────────
   Die Rechnung der Reading-Seite. Sie weiß nichts von Sätzen und
   nichts von der Anzeige: Sie liefert Schlüssel und Zahlen, die
   Worte dazu stehen in `reading-daten.js`.

   Bis zum 2026-11-27 stand das hier mitsamt den Sätzen in
   `reading-app.js`, und dazu noch dreimal verdoppelt: `nrm`,
   `chartVon` und `haus` standen Zeichen für Zeichen so auch in
   `engine.js`. Weil die Anzeige nach der Engine geladen wird, hat
   die Seite die Kopien benutzt und nicht die Engine — und sobald
   eine der beiden Fassungen sich ändert, rechnet die Seite lautlos
   anders als der Rest der Plattform. Das war Glück und keine
   Prüfung (`REGELN.md` 6f); gerechnet wird gegen die Engine
   (`REGELN.md` Abschnitt 5).

   Diese Datei zieht beim Umzug in eine andere Umgebung unverändert
   mit (`PRODUKT.md` Abschnitt 7). */
(function(){
'use strict';

/* Die Reihenfolge der Elemente und Modi über die zwölf Zeichen.
   Das sind Schlüssel, keine Worte: Wie sie auf der Seite heißen,
   steht in `R_ELEMENT[k].n` und `R_MODUS[k].n`. `bau-reading.py`
   hält beide Tafeln aneinander, damit nicht zwei Listen dieselben
   Namen führen und auseinanderlaufen. */
var ELE   = ['Feuer', 'Erde', 'Luft', 'Wasser'];
var MODUS = ['kardinal', 'fix', 'beweglich'];

/* Wie schwer ein Punkt wiegt. Die Sonne und der Mond zählen dreifach,
   die persönlichen Planeten doppelt, die langsamen einfach. */
var GEW   = {Sonne:3, Mond:3, Merkur:2, Venus:2, Mars:2, Jupiter:1.5, Saturn:1.5};
var HAUPT = ['Sonne', 'Mond', 'Merkur', 'Venus', 'Mars', 'Jupiter', 'Saturn'];
var ALLE  = HAUPT.concat(['Uranus', 'Neptun', 'Pluto']);

/* Winkel, Name und Gewicht. Konjunktion und Opposition tragen 8°
   Orbis, die übrigen 6°. */
var ASPW = [[0, 'Konjunktion', 8], [60, 'Sextil', 4], [90, 'Quadrat', 7],
            [120, 'Trigon', 6], [180, 'Opposition', 7]];

function zeichen(l){ return Math.floor(nrm(l) / 30); }

/* Die Aspekte des Charts, der stärkste zuerst. */
function aspekte(P){
  var out = [], i, j;
  for(i = 0; i < ALLE.length; i++) for(j = i + 1; j < ALLE.length; j++){
    (function(a, b){
      var d = Math.abs(((P[a] - P[b] + 540) % 360) - 180);
      ASPW.forEach(function(w){
        var max = (w[0] === 0 || w[0] === 180) ? 8 : 6;
        var orb = Math.abs(d - w[0]);
        if(orb > max) return;
        out.push({a:a, b:b, art:w[1], orb:orb,
                  s:(max - orb) / max * w[2]
                    * ((GEW[a] || 1) + (GEW[b] || 1)) / 4});
      });
    })(ALLE[i], ALLE[j]);
  }
  out.sort(function(x, y){ return y.s - x.s; });
  return out;
}

/* Wie viel Gewicht auf jedem Element und jedem Modus liegt. */
function bilanz(P){
  var e = {}, m = {}, g = 0;
  ELE.forEach(function(k){ e[k] = 0; });
  MODUS.forEach(function(k){ m[k] = 0; });
  HAUPT.concat(['ASC']).forEach(function(k){
    var w = (k === 'ASC') ? 2 : (GEW[k] || 1), z = zeichen(P[k]);
    e[ELE[z % 4]] += w; m[MODUS[z % 3]] += w; g += w;
  });
  return {e:e, m:m, g:g};
}

/* Welche Lebensbereiche mehrfach besetzt sind, der vollste zuerst.
   Die Schwelle liegt bei drei Punkten. */
var SCHWELLE = 3;
function betont(P){
  var z = {};
  HAUPT.forEach(function(k){ var h = haus(P, P[k]); z[h] = (z[h] || 0) + 1; });
  return Object.keys(z).filter(function(h){ return z[h] >= SCHWELLE; })
    .map(function(h){ return {h:+h, n:z[h]}; })
    .sort(function(a, b){ return b.n - a.n; });
}

/* ── Das Lebenskapitel, vedisch gerechnet ─────────────────────
   Mandy am 2026-12-11: Die vedische Astrologie soll als zweite Linse
   ins Reading, für das Timing. Gerechnet wird gegen die Engine
   (`REGELN.md` Abschnitt 5): Der siderische Tierkreis ist der
   tropische minus die Ayanamsa nach Lahiri, eine Zahl und keine
   zweite Himmelsrechnung.

   Zwei Dinge kommen heraus, beide als Schlüssel und Tage, ohne
   Worte:
     · die Phase nach Vimshottari, die gerade läuft, samt
       Unterphase — sie hängt am Nakshatra des Mondes bei der Geburt;
     · Sade Sati: die Jahre, in denen Saturn durch das Zeichen vor,
       auf und nach dem Geburtsmond läuft. */
var JAHR = 365.2425, NAK = 360 / 27;
/* Reihenfolge und Länge in Jahren. Die Namen sind Schlüssel; wie
   eine Phase heißt und wofür sie steht, sagt `R_DASHA`. */
var DASHA = [['Ketu', 7], ['Venus', 20], ['Sonne', 6], ['Mond', 10],
             ['Mars', 7], ['Rahu', 18], ['Jupiter', 16], ['Saturn', 19],
             ['Merkur', 17]];

function ayanamsa(jd){
  return 23.85304 + (jd - 2451545) / JAHR * 50.2788 / 3600;
}
function siderisch(l, jd){ return nrm(l - ayanamsa(jd)); }
function geburtJD(p){ return jdFromUT(p.y, p.mo, p.d, p.h + p.mi / 60 - p.tz); }

/* Die neun Hauptphasen ab der Geburt, jede mit ihren neun
   Unterphasen. Die erste ist angebrochen: Wie viel von ihr vor der
   Geburt lag, sagt der durchlaufene Teil des Nakshatras. */
function phasen(p, P){
  var jd0 = geburtJD(p), ms = siderisch(P.Mond, jd0);
  var nk = Math.floor(ms / NAK), anteil = (ms - nk * NAK) / NAK;
  var i0 = nk % 9, t = jd0 - DASHA[i0][1] * anteil * JAHR, out = [];
  for(var k = 0; k < 10; k++){
    var j = (i0 + k) % 9, ende = t + DASHA[j][1] * JAHR, a = t, unter = [];
    for(var q = 0; q < 9; q++){
      var jj = (j + q) % 9, ae = a + DASHA[j][1] * DASHA[jj][1] / 120 * JAHR;
      unter.push({k:DASHA[jj][0], von:a, bis:ae});
      a = ae;
    }
    out.push({k:DASHA[j][0], von:t, bis:ende, unter:unter});
    t = ende;
  }
  return {liste:out, nak:nk, anteil:anteil, mond:ms, ay:ayanamsa(jd0),
          start:DASHA[i0][0]};
}

/* Saturn in den drei Zeichen um den Geburtsmond. Eine Lücke unter
   einem Jahr ist eine Rückläufigkeit über die Grenze und gehört zum
   selben Durchgang. Gesucht wird neun Jahre zurück und achtzehn nach
   vorn, so dass ein laufender Durchgang immer ganz drinliegt. */
function sadeSati(p, P, jd){
  var mz = Math.floor(siderisch(P.Mond, geburtJD(p)) / 30), laeufe = [], von = null;
  for(var t = jd - 9 * JAHR; t < jd + 18 * JAHR; t += 2){
    var z = Math.floor(siderisch(geo('Saturn', (t - 2451545) / 36525), t) / 30);
    var drin = [11, 0, 1].indexOf(((z - mz) % 12 + 12) % 12) >= 0;
    if(drin && von === null) von = t;
    if(!drin && von !== null){ laeufe.push({von:von, bis:t}); von = null; }
  }
  if(von !== null) laeufe.push({von:von, bis:null});
  var zus = [];
  laeufe.forEach(function(l){
    var v = zus[zus.length - 1];
    if(v && v.bis !== null && l.von - v.bis < JAHR) v.bis = l.bis;
    else zus.push({von:l.von, bis:l.bis});
  });
  var jetzt = zus.filter(function(l){
    return l.von <= jd && (l.bis === null || jd < l.bis); })[0];
  if(jetzt){
    var zs = Math.floor(siderisch(geo('Saturn', (jd - 2451545) / 36525), jd) / 30);
    var stelle = ((zs - mz) % 12 + 12) % 12;
    return {lage:'jetzt', von:jetzt.von, bis:jetzt.bis,
            teil:(stelle === 11 ? 'aufgang' : (stelle === 0 ? 'hoehe' : 'abklang'))};
  }
  var naechst = zus.filter(function(l){ return l.von > jd; })[0];
  return naechst ? {lage:'spaeter', von:naechst.von, bis:naechst.bis}
                 : {lage:'keine'};
}

/* Was an einem Tag läuft. */
function kapitel(p, P, jd){
  var ph = phasen(p, P), haupt = null, unter = null;
  ph.liste.forEach(function(m){
    if(m.von <= jd && jd < m.bis){
      haupt = m;
      m.unter.forEach(function(u){ if(u.von <= jd && jd < u.bis) unter = u; });
    }
  });
  return {haupt:haupt, unter:unter, nak:ph.nak, anteil:ph.anteil,
          mond:ph.mond, ay:ph.ay, start:ph.start, sade:sadeSati(p, P, jd)};
}

window.AC_RDR = {
  ELE:ELE, MODUS:MODUS, HAUPT:HAUPT, SCHWELLE:SCHWELLE,
  zeichen:zeichen, aspekte:aspekte, bilanz:bilanz, betont:betont,
  DASHA:DASHA, ayanamsa:ayanamsa, kapitel:kapitel
};
})();
