/* ── Start: setzt den Inhalt aus start-daten.js in die Seite ──
   Kein Rechnen, keine Profile, kein localStorage. Diese Seite ist die
   einzige, die ohne Geburtsdaten vollständig funktioniert — wer hier
   landet, hat noch nichts eingegeben und soll auch nichts müssen. */
(function(){
  'use strict';

  function el(i){ return document.getElementById(i); }
  function esc(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;')
    .replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function setz(i, t){ var e=el(i); if(e) e.textContent=t; }
  function html(i, t){ var e=el(i); if(e) e.innerHTML=t; }

  /* ── Kopf ────────────────────────────────────────────────── */
  setz('stwort', S_MARKE.wort + ' · ' + S_MARKE.zusatz);
  setz('stfrage', S_MARKE.frage);
  setz('stsatz', S_MARKE.satz);
  setz('stspoiler', S_MARKE.spoiler);
  setz('strolle', S_MARKE.rolle);
  html('stso', S_MARKE.so.map(function(x){
    return '<li><span class="st-so-n">' + esc(x[0]) + '</span><span>'
      + esc(x[1]) + '</span></li>'; }).join(''));
  setz('stfussmarke', S_MARKE.wort + ' — ' + S_MARKE.zusatz);

  /* ── Für wen ─────────────────────────────────────────────── */
  setz('stfwtitel', S_FUERWEN.titel);
  setz('stfwsatz', S_FUERWEN.satz);
  html('stfw', S_FUERWEN.punkte.map(function(p){
    return '<div class="st-fw1"><b>' + esc(p[0]) + '</b>'
      + '<span>' + esc(p[1]) + '</span></div>'; }).join(''));
  setz('stfwnach', S_FUERWEN.nachsatz);

  /* ── Die drei Linsen ─────────────────────────────────────── */
  html('stlinsen', S_LINSEN.map(function(l){
    return '<div class="st-li">'
      + '<div class="st-li-f">' + esc(l.frage) + '</div>'
      + '<div class="st-li-n">' + esc(l.n) + '</div>'
      + '<p class="st-li-d">' + esc(l.d) + '</p></div>';
  }).join(''));

  /* ── Die Angebote ────────────────────────────────────────── */
  /* ── Zum Bestellen ───────────────────────────────────────── */
  setz('stbtitel', S_PRODUKTE.titel);
  setz('stbsatz', S_PRODUKTE.satz);
  function mailLink(p){
    var zeilen = [];
    (p.mail || S_PRODUKTE.mail).forEach(function(z){
      if (z === '{zwei}') { if (p.zwei) zeilen = zeilen.concat(S_PRODUKTE.mailZwei); }
      else if (z === '{ende}') zeilen = zeilen.concat(S_PRODUKTE.mailEnde);
      else zeilen.push(z);
    });
    zeilen = zeilen.map(function(z){
      return z.replace('{strich}', S_PRODUKTE.strich).replace('{n}', p.n)
              .replace('{en}', p.en || p.n).replace('{preis}', p.preis); });
    return 'mailto:' + S_KONTAKT.mail + '?subject='
      + encodeURIComponent(S_PRODUKTE.betreff + p.n + ' / ' + (p.en || p.n))
      + '&body=' + encodeURIComponent(zeilen.join('\n'));
  }
  html('stprod', S_PRODUKTE.liste.map(function(p, i){
    return '<div class="st-p">'
      + '<div class="st-p-kopf"><div class="st-p-n">' + esc(p.n) + '</div>'
      + '<div class="st-p-preis">' + esc(p.preis) + '</div></div>'
      + '<div class="st-p-kurz">' + esc(p.kurz) + '</div>'
      + '<ul class="st-a-l">' + p.dabei.map(function(d){
          return '<li>' + esc(d) + '</li>'; }).join('') + '</ul>'
      + (p.extra ? '<p class="st-p-extra">' + esc(p.extra) + '</p>' : '')
      + '<a class="st-p-kn" href="' + esc(mailLink(p)) + '">'
      + esc(S_PRODUKTE.knopf) + '</a></div>';
  }).join(''));
  html('stbablauf', S_PRODUKTE.ablauf.map(function(x){
    return '<li><span class="st-so-n">' + esc(x[0]) + '</span><span>'
      + esc(x[1]) + '</span></li>'; }).join(''));
  setz('stbhinweis', S_PRODUKTE.hinweis);

  html('stang', S_ANGEBOT.map(function(a){
    return '<div class="st-a">'
      + '<div class="st-a-n">' + esc(a.n) + '</div>'
      + '<div class="st-a-art">' + esc(a.art) + '</div>'
      + '<p class="st-a-f">' + esc(a.fuer) + '</p>'
      + '<ul class="st-a-l">' + a.dabei.map(function(d){
          return '<li>' + esc(d) + '</li>'; }).join('') + '</ul>'
      + '<p class="st-a-nicht">' + esc(a.nicht) + '</p></div>';
  }).join(''));

  /* ── Der Ablauf ──────────────────────────────────────────── */
  setz('stabtitel', S_ABMACHEN.titel);
  html('stschritte', S_ABMACHEN.schritte.map(function(s){
    return '<li><div><div class="st-s-t">' + esc(s[0]) + '</div>'
      + '<p class="st-s-d">' + esc(s[1]) + '</p></div></li>';
  }).join(''));
  setz('stabnach', S_ABMACHEN.nachsatz);

  /* ── Die Tür, die nichts kostet ──────────────────────────── */
  setz('sttuertitel', S_TUER.titel);
  setz('sttuertext', S_TUER.text);
  html('stwege', S_TUER.wege.map(function(w){
    return '<a class="st-w" href="' + esc(w[0]) + '">'
      + '<div class="st-w-t">' + esc(w[1]) + '</div>'
      + '<div class="st-w-d">' + esc(w[2]) + '</div></a>';
  }).join(''));

  /* ── Wer ich bin ─────────────────────────────────────────── */
  setz('stichtitel', S_ICH.titel);
  function absaetze(l){ return l.map(function(p){
    return '<p>' + esc(p) + '</p>'; }).join(''); }
  html('stichtext', absaetze(S_ICH.text)
    + '<ol class="st-wege-ich">' + S_ICH.wege.map(function(w){
        return '<li><b>'
          + esc(w.titel) + '</b><span>' + esc(w.text) + '</span></li>';
      }).join('') + '</ol>'
    + absaetze(S_ICH.schluss)
    + '<blockquote class="st-zitat"><p>' + esc(S_ICH.zitat.text)
    + '</p><cite>' + esc(S_ICH.zitat.quelle) + '</cite></blockquote>');

  /* ── Was das hier nicht ist ──────────────────────────────── */
  setz('stnichttitel', S_NICHT.titel);
  setz('stnichtsub', S_NICHT.sub);
  html('stnp', S_NICHT.punkte.map(function(p){
    return '<div class="st-n1"><b>' + esc(p[0]) + '</b>'
      + '<span>' + esc(p[1]) + '</span></div>';
  }).join(''));
  var k = S_NICHT.krise;
  html('stkrise', '<b>' + esc(k.titel) + '</b>'
    + '<p>' + esc(k.text) + '</p><dl>'
    + k.stellen.map(function(s){
        return '<dt>' + esc(s[0]) + '</dt><dd>' + esc(s[1]) + '</dd>';
      }).join('') + '</dl>');

  /* ── Kontakt ─────────────────────────────────────────────────
     Solange keine Adresse eingetragen ist, steht hier eine sichtbare
     Lücke. Keine erfundene Adresse, kein Formular ins Nichts. */
  if(S_KONTAKT.mail){
    var kontaktLink = 'mailto:' + S_KONTAKT.mail
      + (S_KONTAKT.vorlage ? '?subject=' + encodeURIComponent(S_KONTAKT.betreff)
        + '&body=' + encodeURIComponent(S_KONTAKT.vorlage.join('\n')) : '');
    html('stkbox', '<div class="st-k"><a class="st-k-a" href="'
      + esc(kontaktLink) + '">' + esc(S_KONTAKT.mail) + '</a>'
      + '<p class="st-k-z">' + esc(S_KONTAKT.zusatz) + '</p></div>');
  } else {
    html('stkbox', '<div class="st-luecke"><b>'
      + esc(S_KONTAKT.lueckeTitel) + '</b><p>'
      + esc(S_KONTAKT.luecke) + '</p></div>');
  }

  /* ── Ehrlichkeit ─────────────────────────────────────────── */
  setz('stehrtitel', S_EHRLICH.titel);
  html('stehr', '<ul class="st-ehr-l">' + S_EHRLICH.punkte.map(function(p){
    return '<li>' + esc(p) + '</li>'; }).join('') + '</ul>');


  /* ── Menü fürs Telefon (2.12.) ───────────────────────────────
     Ein Knopf öffnet die Fläche, jeder Link darin schließt sie wieder.
     Escape schließt auch. Solange sie offen ist, scrollt die Seite
     dahinter nicht. */
  var knopf = el('stburger'), menue = el('stmenue');
  function menueZu(){
    if(!menue || menue.hidden) return;
    menue.hidden = true; knopf.setAttribute('aria-expanded','false');
    document.body.classList.remove('st-offen');
  }
  function menueAuf(){
    menue.hidden = false; knopf.setAttribute('aria-expanded','true');
    document.body.classList.add('st-offen');
    var erster = menue.querySelector('a'); if(erster) erster.focus();
  }
  if(knopf && menue){
    knopf.addEventListener('click', function(){
      if(menue.hidden) menueAuf(); else menueZu(); });
    menue.addEventListener('click', function(e){
      if(e.target.closest('a') || e.target === menue) menueZu(); });
    /* Zurück aus dem Verlauf: das Menü ist dann zu. */
    window.addEventListener('pageshow', menueZu);
    document.addEventListener('keydown', function(e){
      if(e.key === 'Escape'){ menueZu(); knopf.focus(); } });
  }

  /* Die Leiste bekommt einen Schatten, sobald die Seite läuft. */
  var leiste = el('stleiste');
  function schatten(){ if(leiste) leiste.classList.toggle('st-gerollt', window.scrollY > 8); }
  window.addEventListener('scroll', schatten, {passive:true}); schatten();

  /* ── Karussells: auf dem Telefon nebeneinander zum Wischen ────
     Die Punkte darunter zeigen, wo man ist, und springen per Tipp. */
  [].forEach.call(document.querySelectorAll('.st-kar'), function(k){
    var n = k.children.length; if(n < 2) return;
    var p = document.createElement('div'); p.className = 'st-punkte';
    p.setAttribute('aria-hidden','true');
    for(var i=0;i<n;i++){ var b=document.createElement('span'); p.appendChild(b); }
    k.parentNode.insertBefore(p, k.nextSibling);
    function jetzt(){
      var x = k.scrollLeft, best = 0, d = 1e9;
      for(var i=0;i<n;i++){ var dd=Math.abs(k.children[i].offsetLeft - k.offsetLeft - x);
        if(dd<d){d=dd;best=i;} }
      if(k.scrollLeft + k.clientWidth >= k.scrollWidth - 4) best = n-1;
      for(var j=0;j<n;j++) p.children[j].classList.toggle('an', j===best);
    }
    [].forEach.call(p.children, function(b,i){ b.addEventListener('click', function(){
      k.scrollTo({left:k.children[i].offsetLeft - k.offsetLeft, behavior:'smooth'}); }); });
    k.addEventListener('scroll', jetzt, {passive:true}); jetzt();
  });

})();
