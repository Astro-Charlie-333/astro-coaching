/* Astro-Charlie · Textbausteine für das Reading
   Die Deutung selbst ist auf jeder Stufe dieselbe — was sich ändert, ist,
   wie sie eingerahmt wird. Deshalb steht hier je Stellung ein Kern in
   klarer Sprache; die Fachschicht kommt in reading.html darum herum. */

var R_SONNE=[
 'Du kommst in Gang, bevor andere fertig überlegt haben. Anfangen fällt dir leicht, Dranbleiben weniger — und beides gehört zusammen.',
 'Du brauchst Boden unter den Füßen. Was du einmal angefangen hast, ziehst du durch, und du lässt dich dabei nicht hetzen.',
 'Du lebst über Austausch. Ein Tag ohne ein gutes Gespräch fühlt sich leer an, und du verstehst dich selbst am besten, während du redest.',
 'Du spürst zuerst und denkst danach. Menschen, denen du gehörst, sind für dich keine Nebensache, sondern der Kern.',
 'Du willst gesehen werden, und das ist kein Makel. Wo du dich zeigen darfst, blühst du; wo du dich klein machen musst, wirst du müde.',
 'Du willst, dass es stimmt. Genauigkeit ist bei dir keine Pedanterie, sondern eine Form von Fürsorge — und sie richtet sich am härtesten gegen dich selbst.',
 'Du denkst in Beziehungen. Entscheidungen fällst du selten allein, und du merkst schnell, was im Raum nicht ausgeglichen ist.',
 'Du gehst in die Tiefe oder gar nicht. Halbe Sachen langweilen dich, und du erkennst, was andere verbergen.',
 'Du brauchst Horizont. Ohne eine große Frage dahinter wird dir jede Aufgabe zu eng.',
 'Du baust, was hält. Dein Maßstab ist lang, deine Geduld ebenfalls, und Anerkennung nimmst du erst, wenn sie verdient ist.',
 'Du willst nicht dazugehören um jeden Preis. Deine Freiheit ist dir wichtiger als Zustimmung, und das kostet dich manchmal Nähe.',
 'Du nimmst mehr auf als andere. Das macht dich durchlässig und mitfühlend — und es macht Abgrenzung zur Lebensaufgabe.'];

var R_MOND=[
 'Du beruhigst dich über Bewegung, nicht über Gespräche. Ärger geht bei dir schnell hoch und schnell wieder weg.',
 'Du brauchst Verlässlichkeit und etwas Schönes zum Anfassen. Veränderungen gehen dir langsamer ein, als du zugibst.',
 'Du musst reden, um zu fühlen. Was unausgesprochen bleibt, hält dich nachts wach.',
 'Du brauchst ein Zuhause im wörtlichen Sinn. Ohne einen Ort, der dir gehört, kommst du nicht zur Ruhe.',
 'Du brauchst Zugewandtheit. Wenn dich jemand übersieht, trifft es dich tiefer, als es von außen aussieht.',
 'Du beruhigst dich, indem du etwas in Ordnung bringst. Erst dann kannst du ausruhen — nicht umgekehrt.',
 'Du brauchst Frieden im Raum. Spannung zwischen anderen kostet dich Kraft, auch wenn sie dich gar nicht betrifft.',
 'Du brauchst Sicherheit, bevor du dich öffnest. Vertrauen gibst du langsam und ziehst es schnell zurück.',
 'Du brauchst das Gefühl, gehen zu können. Enge macht dich unruhig, lange bevor du sie benennst.',
 'Du nimmst dich selbst in die Pflicht, auch beim Gefühl. Weichheit erlaubst du dir erst, wenn alles erledigt ist — also selten.',
 'Du brauchst Abstand, um Nähe aushalten zu können. Das ist kein Widerspruch, sondern dein Rhythmus.',
 'Du nimmst Stimmungen auf wie ein Schwamm. Ein Teil dessen, was du fühlst, gehört gar nicht dir.'];

var R_ASC=[
 'Du wirkst direkt und wach. Menschen trauen dir schnell zu, dass du etwas anpackst.',
 'Du wirkst ruhig und belastbar. Andere lehnen sich an dich an, oft ungefragt.',
 'Du wirkst aufgeweckt und zugewandt. Mit dir ins Gespräch zu kommen, ist leicht.',
 'Du wirkst vorsichtig und warm. Es dauert, bis jemand sieht, wie viel bei dir los ist.',
 'Du wirkst präsent. Du fällst auf, auch wenn du es nicht darauf anlegst.',
 'Du wirkst zurückhaltend und genau. Viele unterschätzen, wie viel du bemerkst.',
 'Du wirkst freundlich und ausgleichend. Menschen entspannen sich in deiner Nähe.',
 'Du wirkst undurchsichtig, auch wenn du offen bist. Das zieht an und hält zugleich auf Abstand.',
 'Du wirkst offen und zuversichtlich. Dir wird zugetraut, dass es schon gutgeht.',
 'Du wirkst ernst und zuverlässig. Man hält dich oft für älter oder zuständiger, als du bist.',
 'Du wirkst eigen und ein bisschen auf Abstand. Das macht neugierig.',
 'Du wirkst weich und schwer greifbar. Menschen erzählen dir Dinge, die sie sonst niemandem erzählen.'];

var R_MERKUR=[
 'Du denkst schnell und sagst es sofort. Diplomatie kommt bei dir im zweiten Schritt.',
 'Du denkst langsam und gründlich. Hast du dich entschieden, bringt dich so leicht nichts mehr davon ab.',
 'Du denkst in viele Richtungen gleichzeitig. Das macht dich schnell — und schwer bei einer Sache zu halten.',
 'Du denkst mit dem Gefühl mit. Sachlichkeit auf Kommando funktioniert bei dir nicht.',
 'Du denkst in Bildern und sprichst gern vor Publikum. Kleinkram langweilt dich.',
 'Du denkst in Details und siehst Fehler, bevor du sie suchst. Das ist eine Gabe und eine Last.',
 'Du wägst beim Reden ab und willst niemanden vor den Kopf stoßen. Das kostet dich manchmal die klare Ansage.',
 'Du sagst nicht alles, was du denkst, und du denkst mehr, als du sagst. Oberflächliches Gerede hältst du schlecht aus.',
 'Du denkst groß und redest gern überzeugt. Details holst du dir später nach.',
 'Du sagst, was belegbar ist. Ins Blaue reden ist nicht deine Art.',
 'Du denkst quer und kommst auf Dinge, auf die sonst niemand kommt. Erklären musst du sie trotzdem.',
 'Du denkst in Stimmungen und Bildern. Was du meinst, lässt sich oft schwer in gerade Sätze bringen.'];

var R_VENUS=[
 'Du magst es direkt. Wer zu lange um dich herumschleicht, verliert dich.',
 'Du magst Beständigkeit und etwas Schönes zum Anfassen. Billig funktioniert bei dir nicht.',
 'Du verliebst dich über Worte. Jemand, der gut erzählt, hat bei dir viel gewonnen.',
 'Du bindest dich über Fürsorge. Du gibst viel — und erwartest leise, dass es jemand bemerkt.',
 'Du willst, dass es schön ist und dass es gezeigt wird. Heimliches wird dir zu klein.',
 'Du zeigst Zuneigung über praktische Dinge. Große Worte sind dir unangenehm.',
 'Du willst Ausgleich und Stil. Streit vermeidest du länger, als dir guttut.',
 'Du liebst ganz oder gar nicht. Oberflächlichkeit ist bei dir kein Vorwurf, sondern ein Ausschlusskriterium.',
 'Du brauchst Luft in einer Beziehung. Jemand, der mitwachsen will, passt besser als jemand, der dich hält.',
 'Du bindest dich über Verlässlichkeit. Was du zusagst, gilt — und das erwartest du zurück.',
 'Du brauchst Freiheit und Eigenart. Besitzansprüche vertreiben dich schneller als Streit.',
 'Du liebst mit viel Hingabe und siehst Menschen manchmal, wie sie sein könnten, statt wie sie sind.'];

var R_MARS=[
 'Du gehst direkt drauf zu. Das ist deine Stärke und gelegentlich dein Problem.',
 'Du setzt dich über Ausdauer durch, nicht über Lautstärke. Wenn du wirklich wütend wirst, ist es ernst.',
 'Du setzt dich mit Worten durch. Diskussionen gewinnst du öfter, als du Kämpfe führst.',
 'Du wirst stark, wenn es um jemanden geht, den du schützt. Für dich selbst fällt es dir schwerer.',
 'Du gehst mit Schwung und Stolz voran. Zurückstecken fällt dir spürbar schwer.',
 'Du arbeitest dich präzise vor. Dein Ärger kommt als Kritik heraus, nicht als Ausbruch.',
 'Du setzt dich ungern frontal durch und suchst den Umweg über Verständigung. Das funktioniert — bis es nicht mehr funktioniert.',
 'Du setzt dich leise und ausdauernd durch. Wer dich unterschätzt, merkt es spät.',
 'Du gehst mit Überzeugung ran. Ohne guten Grund bewegst du dich nicht.',
 'Du arbeitest strategisch und in langen Linien. Tempo ist dir weniger wichtig als Richtung.',
 'Du setzt dich über das Unerwartete durch. Vorhersehbar bist du nie.',
 'Du weichst aus, statt zu kämpfen — und bist genau darin schwer zu fassen. Direkte Wut liegt dir nicht.'];

/* Die vier Elemente. `n` ist der Name, der auf der Seite steht,
   `text` die Deutung. Bis zum 2026-11-27 war das eine Liste, und
   `[0]` hieß bei R_ELEMENT „der Name" und bei R_MODUS „das
   Alltagswort" — zwei Bedeutungen an derselben Stelle. */
var R_ELEMENT={
 Feuer:{n:'Feuer', text:'Du gehst in Vorlage. Begeisterung ist bei dir keine Laune, sondern der Antrieb — und wenn sie ausgeht, geht gar nichts.'},
 Erde:{n:'Erde',  text:'Du willst, dass sich etwas anfassen lässt. Pläne ohne Umsetzung machen dich unruhig.'},
 Luft:{n:'Luft',  text:'Du brauchst den Überblick und den Austausch. Ohne jemanden zum Denken wird es dir eng.'},
 Wasser:{n:'Wasser', text:'Du nimmst wahr, was unausgesprochen bleibt. Das ist deine beste Information und deine größte Belastung.'}};
var R_ELEMENT_FEHLT={
 Feuer:'Dir fehlt das Element, das einfach mal losgeht. Du wartest eher ab, als dich zu begeistern — und bewunderst Menschen, die loslaufen.',
 Erde:'Dir fehlt das Element, das Dinge festmacht. Ideen hast du reichlich; was ihnen fehlt, ist ein Montagmorgen.',
 Luft:'Dir fehlt das Element, das Abstand nimmt. Du steckst in Dingen drin, statt sie von außen anzuschauen.',
 Wasser:'Dir fehlt das Element, das Stimmungen liest. Du bemerkst spät, wenn bei jemandem etwas nicht stimmt — auch bei dir selbst.'};
/* Die drei Modi. `n` ist das Wort, das ab Stufe 1 auf der Seite
   steht; auf Stufe 0 steht dort „Dein Tempo" und gar kein Modusname. */
var R_MODUS={
 kardinal:{n:'kardinal',  text:'Du bringst Dinge ins Rollen. Was läuft, übergibst du gern.'},
 fix:{n:'fix',            text:'Du bleibst dran, auch wenn es längst unbequem ist. Loslassen ist dein Thema, nicht Durchhalten.'},
 beweglich:{n:'beweglich', text:'Du stellst dich um, wenn sich etwas ändert. Festlegen fällt dir schwerer als mitgehen.'}};

/* ── Die Worte der Seite ──────────────────────────────────────
   Aufgabe 65, aus dem Zug von Aufgabe 34. Bis zum 2026-11-27
   standen siebzig Sätze und vierzehnmal „dein" in
   `reading-app.js`; eine Anzeige, die selbst formuliert, zieht beim
   Umzug in eine andere Umgebung nicht mit (`PRODUKT.md` Abschnitt 7).

   Jede Liste hat fünf Stellen, eine je Wissensstufe, und `RD_REG`
   greift kürzere nach oben auf — dieselbe Bauart wie `stufig` in
   `wortwahl.js`. So entscheidet diese Datei, was auf welcher Stufe
   steht, und nicht eine Kette von `if(n===0)` in der Anzeige.

   Kein Fachwort an Stelle 0: Das ist die Grundregel (`REGELN.md`
   Abschnitt 2) und wird am gezeichneten Ergebnis geprüft, nicht
   hier. Bis heute stand dort „Krebs-Anteil:" — ein Zeichenname auf
   der Stufe, die keinen kennt. */
function RD_REG(liste, n){ return liste[Math.min(n, liste.length - 1)]; }

/* ── Das Lebenskapitel, vedisch gerechnet ─────────────────────
   Wofür jede Phase steht. Der Schlüssel ist der Name, den
   `AC_RDR.DASHA` führt; `bau-reading.py` hält beide Listen
   aneinander. Die Worte stehen ohne Fall, damit sie hinter „ein
   Kapitel von" und hinter einem Doppelpunkt gleich gut stehen. */
var R_DASHA={
 Ketu:'Rückzug, Loslassen und innerer Klärung',
 Venus:'Liebe, Schönheit, Genuss und Beziehungen',
 Sonne:'Selbstbild, Richtung und eigener Kraft',
 Mond:'Gefühl, Fürsorge und Zugehörigkeit',
 Mars:'Mut, Kraft und Durchsetzung',
 Rahu:'Ehrgeiz, Sehnsucht und Neuland',
 Jupiter:'Wachstum, Sinn und Weitergeben',
 Saturn:'Aufbau, Verantwortung und Reife',
 Merkur:'Lernen, Sprache und Austausch'};

/* Die 27 Mondhäuser, in ihrer Reihenfolge ab null Grad. */
var R_NAK=['Ashwini','Bharani','Krittika','Rohini','Mrigashira','Ardra',
 'Punarvasu','Pushya','Ashlesha','Magha','Purva Phalguni','Uttara Phalguni',
 'Hasta','Chitra','Swati','Vishakha','Anuradha','Jyeshtha','Mula',
 'Purva Ashadha','Uttara Ashadha','Shravana','Dhanishta','Shatabhisha',
 'Purva Bhadrapada','Uttara Bhadrapada','Revati'];

var RD_T = {

 /* Kopf */
 kopfFuer: 'Reading für {name}',
 ohneName: 'du',
 titel: ['Drei Dinge über dich', 'Dein Chart in Worten', 'Dein Chart',
         'Dein Chart', 'Chartanalyse'],
 einstieg: [
  'Was hier steht, kommt aus dem Himmelsbild von deinem Geburtstag. '
  + 'Du musst nichts über Astrologie wissen, um es zu lesen — es steht alles '
  + 'in normalen Worten da. Nimm mit, was dich trifft, und lass liegen, was '
  + 'nicht passt.',
  'Ein Geburtschart ist eine Momentaufnahme des Himmels zu deiner Geburt. '
  + 'Jeder Planet steht für eine Grundfunktion — die Sonne für deinen '
  + 'Wesenskern, der Mond für dein Gefühl, der Aszendent für dein Auftreten. '
  + 'Fachbegriffe stehen in Klammern dabei.',
  'Die drei Grundlagen zuerst, danach die einzelnen Funktionen, die '
  + 'stärksten Verbindungen und die Gewichtung.',
  'Whole Sign, tropisch.',
  'Whole Sign, tropisch. Orbis bis 8° für Konjunktion und Opposition, '
  + '6° sonst, nach Gewicht sortiert.'],

 /* Die drei Grundlagen */
 dreiTitel: ['Die drei wichtigsten Sachen', 'Die drei wichtigsten Sachen',
             'Die drei Grundlagen'],
 /* Auf Stufe 0 heißt der Punkt nach seiner Aufgabe im Leben, nicht
    nach dem Gestirn. „Krebs-Anteil" stand hier bis zum 2026-11-27
    und war ein Zeichenname auf Stufe 0. */
 dreiLaie: {Sonne: 'Dein Wesenskern', Mond: 'Dein Gefühl',
            ASC: 'Wie du auf andere wirkst'},
 dreiZeileLaie: '<p><b>{punkt}:</b> {text}</p>',
 dreiZeile:     '<p><b>{punkt} in {zeichen}</b> — {text}</p>',
 dreiTech:      '{sonne} · {mond} · {asc} · {mc}',

 /* Die einzelnen Funktionen */
 funkTitel: '{punkt} in {zeichen}',
 ortLaie:   ' Am stärksten zeigt sich das im Bereich <b>{bereich}</b>.',
 /* Bis zum 2026-11-27 stand hier „ — im 9. Haus (…)." und damit ein
    Gedankenstrich hinter einem Satzpunkt. */
 ort:       ' Am stärksten zeigt sich das im <b>{haus}. Haus</b> ({lang}).',
 funkTech:  '{punkt} {grad}, {haus}. Haus',

 /* Wo am meisten los ist */
 betontTitel: ['Wo bei dir am meisten los ist', 'Wo bei dir am meisten los ist',
               'Betonter Lebensbereich'],
 betontLaie:  'Besonders viel spielt sich bei dir im Bereich <b>{bereich}</b> ab — ',
 /* Einzahl und Mehrzahl stehen getrennt. Die Schwelle liegt heute
    bei drei Punkten, der Einzahlfall kommt also nicht vor — eine
    Form, die von der Zahl abhängt, braucht trotzdem ihre eigene
    Vorlage (dieselbe Lehre wie AN_T.waage am 2026-11-23). */
 betontEin:   'Im <b>{haus}. Haus</b> ({lang}) steht bei dir {zahl} Planet — ',
 betontViele: 'Im <b>{haus}. Haus</b> ({lang}) stehen bei dir {zahl} Planeten — ',
 betontFolge: 'das ist der Teil deines Lebens, der am lautesten mitredet, '
              + 'ob du willst oder nicht.',
 betontTech:  'Stellium im {haus}. Haus, {zahl} Faktoren.',

 /* Die stärksten Verbindungen */
 aspTitel: ['Was bei dir zusammenhängt', 'Die stärksten Verbindungen',
            'Die stärksten Verbindungen', 'Aspekte, nach Gewicht'],
 aspVor:   'Manche Anteile von dir arbeiten zusammen, andere reiben sich. '
           + 'Das sind die auffälligsten:',
 aspZeile: '<p>{zeile}</p>',
 aspMitDeutung: '<p>{zeile} {deutung}</p>',

 /* Woraus jemand gemischt ist */
 mischTitel:  ['Woraus du gemischt bist', 'Woraus du gemischt bist',
               'Element- und Modusbilanz'],
 mischZeile:  '<p><b>{marke}</b> — {text}</p>',
 starkLaie:   'Dein Grundton',
 stark:       'Betont: {was}',
 fehltLaie:   'Was dir weniger liegt',
 fehlt:       'Schwach: {was}',
 fehltUnd:    ' und ',
 tempoLaie:   'Dein Tempo',
 tempo:       'Modus: {was}',
 /* Hier stand bis zum ersten Lauf dieser Prüfung `'{name} {zahl}'`
    — eine Vorlage, die nichts als ihre zwei Lücken ist. Dann gehört
    der Wert direkt an seine Stelle und nicht durch AC_FUELL
    (dieselbe Regel wie in `bau-oph.py`); der Abstand dazwischen ist
    ein Trenner und steht als solcher hier. */
 waageRaum:   ' ',
 waageTrenn:  ' · ',
 waageZeile:  '{elemente} — {modi}',

 /* Wo es kippen kann */
 kippTitel: 'Wo es kippen kann',
 kippTech:  '{punkt} im {haus}. Haus — Schattenmechanik, nicht Diagnose.',

 /* Welches Kapitel gerade läuft (vedisch). Ein Name wie „Dasha"
    oder „Sade Sati" steht erst ab Stufe 1 und wird im selben Absatz
    erklärt, bevor etwas über seine Wirkung dasteht, mitsamt dem,
    was oft zu groß erzählt wird (`REGELN.md` 2a). */
 kapTitel: ['Welches Kapitel gerade läuft', 'Dein Lebenskapitel gerade',
            'Lebensphase, vedisch gerechnet', 'Vimshottari-Dasha und Sade Sati'],
 kapEin: [
  'Eine zweite, sehr alte Rechenart aus Indien teilt das Leben in lange '
  + 'Kapitel. Jedes hat ein eigenes Grundthema. Das erklärt oft, warum sich '
  + 'das Leben irgendwann anders anfühlt als vorher, obwohl sich außen wenig '
  + 'geändert hat. ',
  'Die vedische Astrologie aus Indien teilt das Leben in lange Kapitel, die '
  + 'Dashas. Jede steht unter einem Planeten und trägt dessen Thema. Sie '
  + 'rechnet mit einem um etwa 24 Grad verschobenen Tierkreis, deshalb können '
  + 'dort andere Zeichen stehen als in deinem übrigen Reading. ',
  'Vedisch gerechnet, also im siderischen Tierkreis, läuft das Leben in '
  + 'Planetenphasen, den Dashas, jede mit Unterphasen. ',
  'Vimshottari, Unterphasen im Verhältnis der Hauptphase. '],
 kapJetzt0: 'Seit {von} läuft bei dir ein Kapitel von {thema}. Es dauert bis {bis}. ',
 kapJetzt:  'Seit {von} läuft bei dir die {pl}-Phase, ein Kapitel von {thema}. Sie dauert bis {bis}. ',
 kapUnter0: 'Darin läuft bis {bis} ein kürzerer Abschnitt, in dem es um {thema} geht.',
 kapUnter:  'Darin läuft bis {bis} die Unterphase {pl}: {thema}.',
 kapGleich0: 'Gerade läuft der Anfang davon, in dem dieses Thema am reinsten zu spüren ist, bis {bis}.',
 kapGleich:  'Gerade läuft die erste Unterphase, die dasselbe Thema in reiner Form trägt, bis {bis}.',
 sadeJetzt0: 'Außerdem steckst du von {von} bis {bis} in einer bekannten '
  + 'Prüfungszeit von etwa siebeneinhalb Jahren. Sie fragt, was in deinem '
  + 'Leben trägt: Was nicht trägt, geht, und was trägt, wird fester. ',
 sadeJetzt: 'Außerdem läuft bei dir von {von} bis {bis} Sade Sati. So heißen '
  + 'die etwa siebeneinhalb Jahre, in denen Saturn durch das Zeichen vor '
  + 'deinem Mond, über ihn und durch das Zeichen danach wandert. Es ist eine '
  + 'Zeit der Prüfung: Was nicht trägt, geht, und was trägt, wird fester. ',
 sadeTeil: {
  aufgang: 'Gerade ist der Anfang, in dem sich Loslassen und Aufräumen anbahnen. ',
  hoehe:   'Gerade ist die Mitte, die dichteste Zeit. ',
  abklang: 'Gerade ist der Ausklang: Es wird leichter, und Geld und Selbstwert ordnen sich. '},
 sadeSpaeter0: 'Eine bekannte Prüfungszeit von etwa siebeneinhalb Jahren beginnt bei dir im {von}. ',
 sadeSpaeter: 'Sade Sati, die etwa siebeneinhalb Jahre, in denen Saturn um '
  + 'deinen Mond herum wandert, beginnt bei dir im {von}. ',
 sadeGross: [
  'Das ist kein Unglück, wie es manchmal erzählt wird, sondern eine Zeit, in '
  + 'der aufgeräumt wird.',
  'Was oft zu groß erzählt wird: Sade Sati gilt vielen als Unglückszeit. So '
  + 'stimmt das nicht. Viele erleben darin Abschlüsse, die sich hinterher '
  + 'richtig anfühlen.',
  'Sade Sati gilt oft als Unglückszeit. Das ist übertrieben: Es ist eine '
  + 'Prüfung, kein Urteil.'],
 kapTaugt: [
  'Nimm die Kapitel als Überschrift, nicht als Vorhersage. Ob sie passen, '
  + 'merkst du, wenn du auf die Jahre zurückschaust. Die Wechsel stimmen auf '
  + 'etwa zwei Monate genau.',
  'Nimm die Kapitel als Überschrift, nicht als Vorhersage. Ob sie passen, '
  + 'merkst du am ehesten, wenn du auf die Wechsel zurückschaust. Die stimmen '
  + 'auf etwa zwei Monate genau.',
  'Eine zweite Linse für das Timing, nicht überprüft. Am Erleben abgleichen, '
  + 'besonders an den Wechseln. Die Mondrechnung der Plattform ist auf etwa '
  + 'ein Zehntel Grad genau, die Wechsel damit auf etwa zwei Monate.'],
 kapTech2: 'Mond-Nakshatra {nak}, Beginn in der {start}-Phase. Ayanamsa nach Lahiri.',
 kapTech3: 'Mond siderisch {grad} · Nakshatra {nak}, {anteil} % durchlaufen · '
  + 'Ayanamsa Lahiri {ay}° · Beginn in der {start}-Phase',
 /* Ein Datum heißt hier Monat und Jahr. Der Abstand dazwischen ist
    ein Trenner und steht als solcher hier. */
 datumRaum:   ' ',

 /* Zum Schluss */
 schlussTitel: 'Zum Schluss',
 schluss: [
  'Ein Chart sagt nicht, wie dein Leben ausgeht. Es beschreibt, womit du '
  + 'ausgestattet bist — so ähnlich wie eine Beschreibung deiner Stärken und '
  + 'wunden Punkte. Was du damit machst, steht nirgends geschrieben.',
  'Ein Chart beschreibt Anlagen, keine Ereignisse. Es sagt, womit du '
  + 'arbeitest — nicht, was daraus wird. Alles, was hier steht, ist ein '
  + 'Angebot zum Abgleichen: Was stimmt, erkennst du; was nicht stimmt, '
  + 'lass liegen.'],

 /* Die Bedienung */
 wahlLabel:  'Für wen',
 wahlEigen:  ' (ich)',
 stufeLabel: 'Wissensstand der Person',
 stufeTipp:  '<b>{lang}.</b> {u}',
 leer: '<b>Noch kein Profil angelegt.</b><br><br>Unter '
       + '<a href="profile.html">Profile</a> einen Menschen mit Geburtsdaten '
       + 'anlegen — dann entsteht hier das Reading.',
 echoKopiert: 'In die Zwischenablage kopiert.',
 echoKurz:    'Kopiert.',
 echoHand:    'Kopieren ging nicht — markier den Text und nimm Strg+C.',
 /* Der Dateiname nahm den Vornamen bis zum 2026-11-27 durch
    `toLowerCase` — aus „Müller" wurde „müller". Deutscher Text wird
    nicht kleingeschrieben (`REGELN.md` Abschnitt 4). */
 dateiName:   'reading-{name}-{stufe}.txt',
 dateiOhne:   'reading'
};
