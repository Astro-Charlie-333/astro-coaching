/* ── Start: der Inhalt der öffentlichen Seite ─────────────────
   Mandy am 2.11.: „SCHWERKRAFT ist auf jeden Fall der Name."

   Dies ist die Tür. Die einzige Seite, die jemand sieht, der Mandy
   nicht kennt — und die einzige, die bisher komplett fehlte
   (ENTWURF-NEUE-SEITE.md Abschnitt 3).

   Warum der Text hier als Daten steht und nicht als HTML: So prüft
   bau-start.py den Text und nicht das Markup. Und geprüft werden muss
   hier mehr als sonst, weil zwei Dinge gelten, die Mandy selbst
   gesetzt hat:

   1. „keine Dringlichkeitsthemen oder sowas Sales Person mäßiges nee
      nee. Das bin ich als Mensch nicht." (1.11.)
   2. Keine Preise auf der Seite. „können wir das pricing noch
      ausklammern?" (2.11.) — Damit darf aber auch kein
      „Investition auf Anfrage" entstehen; siehe S_ABMACHEN.

   Beides steht als Prüfung im Bau, nicht als Vorsatz hier. */

var S_MARKE = {
  wort: 'Schwerkraft',
  zusatz: 'Coaching mit Astrologie · Mandy Netta',
  /* Mandy am 30.11.: „der Anfang oben gibt nicht wirklich preis was
     ich mache … Es soll auch fun sein und nicht zuuuuu ernst. Ich
     möchte Menschen ja auch Freude damit bringen sich selbst zu
     verstehen." Darum: eine Frage, die man sich selbst schon gestellt
     hat, und gleich danach in einem Satz, was hier passiert. */
  frage: 'Warum tickst du eigentlich so, wie du tickst?',
  satz: 'Ich bin Mandy, Coachin. Wir schauen uns zusammen dein '
      + 'Geburtsbild an: wie du tickst, wo du gerade stehst und was als '
      + 'Nächstes dran ist. Und dann machen wir daraus etwas, das du im '
      + 'Alltag wirklich nutzen kannst. Ohne Fachchinesisch und ohne '
      + 'Hokuspokus, dafür mit Leichtigkeit.',
  /* So funktioniert es, in drei Schritten, direkt im Kopf. */
  spoiler: 'Spoiler: Es liegt nicht nur an deinem Sternzeichen.',
  so: [['1', 'Du schickst mir deine Geburtsdaten'],
       ['2', 'Ich schau mir dein Bild in Ruhe an'],
       ['3', 'Wir reden, du gehst mit einem Plan raus']],
  rolle: 'Ich bin Coachin, keine Astrologin und keine Wahrsagerin. Die '
       + 'Sterne sagen dir nicht, was passiert. Sie geben uns eine Sprache, '
       + 'um über dich zu reden, und was davon stimmt, entscheidest du.'
};

/* ── Für wen das ist ───────────────────────────────────────────
   Mandy am 24.11.: „Es soll Menschen erreichen, die in Umbrüchen sind
   oder sich selbst besser verstehen wollen." Und zum ersten Entwurf:
   „mehr wie ich formulieren". Also locker, direkt, ohne Hochglanz. */
var S_FUERWEN = {
  titel: 'Für wen das ist',
  satz: 'Für Menschen, bei denen gerade was in Bewegung ist. Oder die '
    + 'einfach mal verstehen wollen, warum sie immer wieder an derselben '
    + 'Stelle landen.',
  punkte: [
   ['Bei dir bricht was um', 'Job, Beziehung, Wohnort, oder einfach '
    + 'dieses Gefühl, dass das Alte nicht mehr passt und das Neue noch '
    + 'keinen Namen hat.'],
   ['Du willst dich besser verstehen', 'Nicht dein Sternzeichen, '
    + 'sondern dich: wie du tickst, was dich antreibt und was dich immer '
    + 'wieder ausbremst.'],
   ['Du willst nicht nur Einsichten', 'Sondern rausgehen mit einem '
    + 'Schritt, den du auch wirklich gehst.']],
  nachsatz: 'Vorwissen brauchst du keins, ein fertig formuliertes Problem '
    + 'auch nicht. Und wenn dein Kopf anders funktioniert als bei den '
    + 'meisten: Dann verstehen wir uns wahrscheinlich ziemlich schnell.'
};

/* ── Wie ich arbeite: drei Linsen ──────────────────────────────
   Dieselben drei wie in der Begleitung (begleit-daten.js C_METHODE) —
   hier in der zweiten Person und ohne Werkstattsprache. Eine Seite je
   Thema heißt auch: eine Methode, zwei Adressaten. */
var S_LINSEN = [
  {n:'Der Bauplan', frage:'Was ist angelegt?',
   d:'Dein Geburtsbild sagt, welche Fragen bei dir wahrscheinlich etwas '
   + 'aufmachen und in welchem Lebensbereich sie sitzen. Es ist eine '
   + 'Vermutung, mit der wir arbeiten — und die du jederzeit streichen '
   + 'kannst, wenn sie nicht stimmt.'},
  {n:'Die private Logik', frage:'Wofür ist das gut?',
   d:'Jedes Muster, das sich jahrelang hält, bringt etwas ein — meistens '
   + 'Schutz vor etwas, das noch unangenehmer wäre. Diese Frage kommt aus '
   + 'der Individualpsychologie und ist der Teil der Arbeit, der am '
   + 'häufigsten etwas verändert.'},
  {n:'Die Landung', frage:'Was tust du am Dienstag?',
   d:'Hier hören die meisten Angebote auf, und hier entscheidet sich, ob '
   + 'es etwas gebracht hat. Eine Einsicht ohne Handlung ist in zwei '
   + 'Wochen weg. Jede Sitzung endet deshalb mit etwas Kleinem, das du '
   + 'tatsächlich machst.'}
];

/* ── Was es gibt ───────────────────────────────────────────────
   Zwei Dinge, nicht fünf. „dabei" ist Pflicht: jedes Angebot sagt,
   was drin ist, sonst ist es ein Versprechen ohne Inhalt. */
/* ── Zum Bestellen, ohne Gespräch ─────────────────────────────
   Mandy am 30.11.: „als Angebot gibt es auch die Möglichkeit nur das
   Chart zu kaufen ohne reden … Weil die Hürde sonst ja sehr hoch ist.
   Nur für die Coaching Themen dann extra." Weg 1: Der Knopf öffnet
   eine fertige Mail, Mandy schickt Bestätigung und Bezahllink.
   Hier und nur hier stehen Preise: Wer direkt bestellen kann, muss den
   Preis sehen (Preisangabenverordnung). Das Coaching bleibt ohne Zahl
   auf der Seite, wie am 2.11. entschieden — bau-start.py prüft beides. */
var S_PRODUKTE = {
  titel: 'Zum Bestellen',
  satz: 'Ohne Gespräch: Du bestellst, ich erstelle deine persönliche '
      + 'Übersicht und schicke sie dir als eigene Seite für Handy und '
      + 'Laptop. Zum Behalten, Nachlesen und Teilen.',
  liste: [
   {n:'Dein Bild', en:'Your chart', preis:'49 €', kurz:'Wer du bist, auf einen Blick',
    dabei:['Dein Kern, dein Gefühl, wie du wirkst, Liebe und Beruf, in '
         + 'Alltagssprache',
           'Dein Geburtsbild als Grafik, alle Planeten einfach erklärt',
           'Fragen, die dir helfen, dich im Alltag wiederzuerkennen'],
    extra:'Gibt es auch für dein Kind, gern beides zusammen.'},
   /* Mandy am 1.12.: das eigene Kind als eigenes Angebot. Rahmen wie
      am 30.11. besprochen: verstehen statt festlegen, keine Prognosen. */
   {n:'Dein Kind', en:'Your child', preis:'49 €', kurz:'Wie dein Kind tickt',
    dabei:['Was dein Kind braucht, um sich sicher und verstanden zu fühlen',
           'Sein Temperament, seine Stärken, wie es lernt und spielt',
           'Ideen, wie du es im Alltag gut begleitest'],
    extra:'Ohne Etiketten und ohne Vorhersagen: Es geht ums Verstehen, '
         + 'nicht ums Festlegen. Auch schön als Geschenk für Eltern.',
    /* Eigene Vorlage: hier geht es um die Daten des Kindes. */
    mail:['Hallo Mandy, / Hi Mandy,', '',
          'ich möchte bestellen / I would like to order:',
          '→ {n} / {en} ({preis})', '',
          '{strich}', 'DEIN KIND · YOUR CHILD', '{strich}',
          'Name und Alter / Name and age:', '',
          'Geburtsdatum / Date of birth:', '',
          'Geburtszeit / Time of birth:',
          '(so genau wie möglich, steht oft in der Geburtsurkunde',
          ' as exact as possible, often on the birth certificate)', '',
          'Geburtsort / Place of birth:', '',
          '{strich}', 'ÜBER EUCH · ABOUT YOU', '{strich}',
          'Dein Name / Your name:', '',
          'Ein, zwei Sätze zum Kind / One or two sentences about your child:',
          '(was es mag, was dich gerade beschäftigt',
          ' what they love, what is on your mind)', '', '',
          '{ende}']},
   {n:'Dein Jahr 2027', en:'Your year 2027', preis:'89 €', kurz:'Dein Jahr, Monat für Monat',
    dabei:['Dein Dezember und das ganze Jahr 2027, mit den Höhepunkten',
           'Die großen Themen: Beruf, Liebe, Familie, Energie',
           'Die wichtigsten Termine und Fragen für jede Jahreszeit'],
    extra:'Auch als Geschenk: Du bekommst einen Gutschein, die '
         + 'beschenkte Person schickt mir später ihre Daten.'},
   {n:'Ihr zwei', en:'The two of you', preis:'69 €', kurz:'Wie ihr zusammen tickt',
    dabei:['Was euch anzieht und wo es reibt',
           'Eure gemeinsamen Themen und was euch stärkt',
           'Für Paare, Freundinnen oder Familie'],
    extra:'Ich brauche die Daten von beiden, und beide sollten '
         + 'einverstanden sein.', zwei:true}],
  knopf: 'Per Mail bestellen',
  ablauf: [['1', 'Es öffnet sich eine Mail mit allen Feldern'],
           ['2', 'Ich schicke dir eine Bestätigung und den Bezahllink'],
           ['3', 'Nach der Zahlung erstelle ich deine Übersicht und '
               + 'schicke dir den Link']],
  hinweis: 'Alle Preise sind Endpreise. Ein Gespräch ist bei diesen '
         + 'Übersichten nicht dabei. Wenn du danach reden möchtest, geht '
         + 'das über die Angebote weiter unten.',
  /* Die Bestellmail (Mandy am 4.12.): klar gegliedert, sobald sie sich
     öffnet, und immer auf Deutsch und Englisch, „denn es gibt ja auch
     english speaking Leute". Jede Zeile erst Deutsch, dann Englisch.
     {strich} wird eine Trennlinie, {zwei} der Block für die zweite
     Person (nur bei „Ihr zwei"), {ende} der gemeinsame Schluss. */
  betreff: 'Bestellung / Order: ',
  strich: '────────────────────────',
  mail: ['Hallo Mandy, / Hi Mandy,', '',
         'ich möchte bestellen / I would like to order:',
         '→ {n} / {en} ({preis})', '',
         '{strich}', 'ÜBER DICH · ABOUT YOU', '{strich}',
         'Name:', '',
         'Geburtsdatum / Date of birth:', '',
         'Geburtszeit / Time of birth:',
         '(so genau wie möglich, steht oft in der Geburtsurkunde',
         ' as exact as possible, often on the birth certificate)', '',
         'Geburtsort / Place of birth:', '',
         '{zwei}',
         '{strich}', 'GERADE BEI DIR · RIGHT NOW', '{strich}',
         'Ein, zwei Sätze zu deinem Leben gerade',
         'One or two sentences about your life right now:',
         '(Beruf, Familie, was dich beschäftigt / work, family, what is on your mind)',
         '', '',
         '{ende}'],
  mailZwei: ['{strich}', 'ZWEITE PERSON · SECOND PERSON',
             '(mit ihrem Einverständnis / with their consent)', '{strich}',
             'Name:', '',
             'Geburtsdatum / Date of birth:', '',
             'Geburtszeit / Time of birth:', '',
             'Geburtsort / Place of birth:', ''],
  mailEnde: ['{strich}', 'NOCH KURZ · ONE MORE THING', '{strich}',
             'Als Geschenk? / As a gift?',
             'ja / nein · yes / no', '',
             'Sprache der Übersicht / Language of your overview:',
             'Deutsch / English', '',
             'Liebe Grüße / Best wishes', '']
};

var S_ANGEBOT = [
  {n:'Ein Blick auf dein Bild', art:'einmalig, rund 90 Minuten',
   fuer:'Wenn du wissen willst, was in deinem Bild angelegt ist, und '
      + 'erst mal nichts weiter.',
   dabei:['Ein Gespräch über die drei, vier Stellen in deinem Bild, an '
        + 'denen bei dir am meisten hängt',
          'Eine schriftliche Zusammenfassung danach, in normalem Deutsch',
          'Dein Geburtsbild als Grafik zum Behalten'],
   nicht:'Keine Vorhersage, kein Jahresausblick, keine Entscheidung, die '
       + 'ich für dich treffe.'},
  {n:'Die Begleitung', art:'sechs Sitzungen über etwa drei Monate',
   fuer:'Wenn sich etwas Konkretes verändern soll und du weißt, dass du '
      + 'das allein schon ein paar Mal versucht hast.',
   dabei:['Sechs Sitzungen mit einem Bogen: ankommen, dein Bild, dein '
        + 'Muster, der Gewinn darin, die Landung, der Abschluss',
          'Zwischen den Sitzungen etwas zum Ausprobieren — klein genug, '
        + 'dass du es wirklich machst',
          'Nach der vierten Sitzung sage ich dir ehrlich, ob das etwas '
        + 'bringt oder ob du etwas anderes brauchst'],
   nicht:'Keine Therapie und kein Ersatz dafür. Wenn du in Behandlung '
       + 'bist, läuft das daneben, nicht stattdessen.'}
];

/* ── Wie wir das abmachen ──────────────────────────────────────
   Hier standen im Entwurf Zahlen („Was es kostet. Zahlen, keine
   Investition auf Anfrage."). Mandy will die Preise noch nicht
   festlegen. Das Problem daran ist nicht die fehlende Zahl, sondern
   dass an ihrer Stelle leicht eine Nebelformel entsteht — und die
   verlagert die unangenehme Arbeit auf die Person, die liest.

   Deshalb hier: kein Preis, aber ein nachprüfbarer Ablauf. Wer liest,
   weiß, was als Nächstes passiert, was es kostet (nichts) und wie man
   wieder herauskommt (indem man nichts tut). */
var S_ABMACHEN = {
  titel: 'Wie wir das abmachen',
  schritte: [
   ['Du schreibst mir', 'Zwei Sätze reichen. Worum es geht und ob du '
     + 'eher an das Einmalige oder an die Begleitung denkst.'],
   ['Wir telefonieren, etwa zwanzig Minuten',
    'Das kostet nichts. Ich frage, worum es geht, und sage dir, ob ich '
    + 'die Richtige dafür bin. Manchmal ist die Antwort nein — dann sage '
    + 'ich dir, was ich stattdessen kenne.'],
   ['Danach sage ich dir, was es kostet',
    'Im Gespräch, mit einer Zahl, bevor irgendetwas anfängt. Ich arbeite '
    + 'daran, das nach Einkommen zu staffeln; bis das steht, bespreche '
    + 'ich es mit jedem einzeln.'],
   ['Du sagst ja oder nein',
    'Nein ist eine vollständige Antwort. Du musst sie nicht begründen, '
    + 'und ich melde mich danach nicht wieder.']],
  nachsatz: 'Es gibt hier nichts, was nur diese Woche gilt, und keine '
   + 'Liste, auf die du dich setzen musst. Wenn jetzt nicht der Zeitpunkt '
   + 'ist, ist es in einem halben Jahr auch noch dieselbe Arbeit.'
};

/* ── Wer ich bin ───────────────────────────────────────────────
   Nur, was Mandy selbst gesagt hat und selbst öffentlich machen will.
   Am 24.11. hat sie es so gewollt: Teil der LGBTQIA+ Community,
   Coming-out mit 27, AuDHS-Diagnose mit 37, zweimal Verhaltenstherapie,
   ein Weg mit vielen Stationen, Astrologie als Sprache für die letzten
   Fragezeichen, und etwas von Alfred Adler. Nicht „kurvig" (Mandy). */
var S_ICH = {
  titel: 'Wer ich bin',
  text: ['Ich bin Mandy, 39, und lebe in Berlin. Mein Weg hierher hatte '
   + 'viele Umwege, und genau die sind heute meine Stärke.',
   'Ich arbeite, seit ich 14 bin, und hab mich durch vieles ausprobiert: '
   + 'Jura, Islamwissenschaften, die Tischlerei, Eventmanagement und '
   + 'später zehn Jahre in Unternehmen, unter anderem im Vertrieb einer '
   + 'Coaching-Firma. Dort hab ich auch gesehen, wie in dieser Branche oft '
   + 'verkauft wird. Deshalb findest du auf dieser Seite keinen Countdown.',
   'Ich bin Teil der LGBTQIA+ Community. Mein Coming-out hatte ich mit 27, '
   + 'die Diagnose AuDHS kam mit 37. Beides kam spät, und beides hat mir '
   + 'rückblickend so viel über mich erklärt. Ich weiß also ziemlich gut, '
   + 'wie es sich anfühlt, wenn man lange nicht versteht, warum man anders '
   + 'tickt.',
   ],
  /* Mandy am 24.11.: Therapie und Astrologie klarer trennen und
     hervorheben. Darum drei Stationen nacheinander, als Karten. */
  wege: [
   {titel:'Zweimal Verhaltenstherapie',
    text:'Um mich und mein Leben besser zu verstehen. Meine Therapeutin hat '
    + 'mal zu mir gesagt, dass ich zu jeder Sitzung schon mit der Lösung '
    + 'kam, weil ich die Wege meistens selbst gesehen habe.'},
   {titel:'Und jetzt?',
    text:'Nach der Therapie stand ich da und wusste nicht weiter. Für mich hat '
    + 'genau da die eigentliche Arbeit angefangen. Ich hab ein Buch nach dem '
    + 'anderen gelesen, um zu verstehen, wie ich besser mit mir und mit dem '
    + 'Leben umgehe. Und ich glaube, an dieser Stelle hören viele auf, weil '
    + 'ihnen niemand zeigt, wie es weitergeht.'},
   {titel:'Astrologie',
    text:'Hier hab ich Antworten auf die letzten Fragezeichen gefunden: Wieso fühle ich '
    + 'so? Wieso handle ich so? Wieso hatte ich genau diese Challenges? '
    + 'Nicht als Beweis, sondern als Sprache, die für mich endlich gepasst '
    + 'hat.'}],
  schluss: [
   'Was sich durch mein ganzes Leben zieht, sind Menschen. Mich '
   + 'interessiert, wie sie denken, womit sie kämpfen und was sie trägt. '
   + 'Ich bin oft hingefallen und jedes Mal wieder aufgestanden, und aus '
   + 'all dem ist ein Blick entstanden, mit dem ich mich in ganz '
   + 'unterschiedliche Leben hineinversetzen kann.'],
  /* Kein wörtliches Zitat, sondern Adlers Gedanke in Kurzform. Belegt
     ist er im Englischen („it is the use they make of it", u. a. in
     The Individual Psychology of Alfred Adler, 1956). Deshalb „nach". */
  zitat: {text: 'Entscheidend ist nicht, was du mitbringst, sondern was du '
    + 'daraus machst.',
   quelle: 'nach Alfred Adler, aus dessen Individualpsychologie viele '
    + 'meiner Fragen kommen'},
  /* Gilt für die ganze Seite: zweite Person Singular. Der Absatz
     darüber hat beim ersten Entwurf „Sie" gesagt — die Prüfung fängt
     das, siehe bau-start.py. */
  anrede: 'du'
};

/* ── Was das hier nicht ist ────────────────────────────────────
   Derselbe Inhalt wie C_GRENZEN in der Begleitung, nur nach außen
   gedreht. Im Entwurf steht dazu: „Dieser Abschnitt verkauft besser
   als jeder Claim, weil ihn sonst niemand hat." Er steht hier nicht,
   weil er verkauft, sondern weil er wahr ist. */
var S_NICHT = {
  titel: 'Was das hier nicht ist',
  sub: 'Der Teil, den du vor dem Schreiben lesen solltest.',
  punkte: [
   ['Keine Therapie', 'Ich behandle nichts und diagnostiziere nichts. '
     + 'Wenn etwas behandelt werden muss, gehört es zu jemandem, der das '
     + 'darf — und ich sage es dir, wenn ich den Eindruck habe.'],
   ['Keine Vorhersage', 'Ich sage dir nicht, ob die Beziehung hält, ob du '
     + 'den Job bekommst oder wann es besser wird. Auch nicht als '
     + 'Vermutung, auch nicht, wenn du darum bittest.'],
   ['Keine Gesundheits-, Rechts- oder Geldberatung',
    'Unabhängig davon, was in einem Bild steht.'],
   ['Nichts über andere', 'Ich deute keine Bilder von Menschen, die nicht '
     + 'dabei sind und nicht gefragt wurden.'],
   ['Kein Beweis', 'Astrologie hat keinen Wirksamkeitsnachweis. Ich '
     + 'behandle sie als Sprache, in der sich über Muster gut reden '
     + 'lässt, nicht als Messverfahren. Wo dein Erleben und das Bild sich '
     + 'widersprechen, hat dein Erleben recht.']],
  krise: {titel:'Wenn es dringend ist',
   text:'Wenn du daran denkst, dir etwas zu tun, oder gerade in Gefahr '
     + 'bist, bin ich die falsche Adresse — nicht aus Unwilligkeit, '
     + 'sondern weil es Stellen gibt, die das können und rund um die Uhr '
     + 'da sind.',
   stellen:[['Telefonseelsorge', '0800 111 0 111 · 0800 111 0 222 · '
     + 'kostenfrei und anonym, Tag und Nacht'],
    ['Ärztlicher Bereitschaftsdienst', '116 117'],
    ['Notruf', '112']]}
};

/* ── Der Weg hinein, der nichts kostet ────────────────────────
   Entwurf Abschnitt 3, Punkt 7. Das Werkzeug gibt es längst; es war
   nur nie als Eingang kenntlich. */
var S_TUER = {
  titel: 'Ein Anfang, der nichts kostet',
  text: 'Du kannst dein Bild hier ansehen, ohne mit mir zu sprechen und '
    + 'ohne etwas anzugeben außer Geburtstag, Uhrzeit und Ort. Es bleibt '
    + 'in deinem Browser. Das Werkzeug heißt Astro-Charlie, ich habe es '
    + 'selbst gebaut, und es erklärt jeden Begriff, den es benutzt.',
  wege: [['uebersicht.html', 'Dein Bild ansehen',
          'Was bei dir angelegt ist, Feld für Feld'],
         ['index.html', 'Was gerade los ist',
          'Deine Woche, und was dein Bild gerade trifft'],
         ['wissen.html', 'Nachlesen',
          'Die Begriffe, ohne Vorwissen erklärt']]
};

/* ── Kontakt ───────────────────────────────────────────────────
   Mandy am 24.11.: „reicht erst mal eine wie netta.mandy@gmail.com?"
   Ja, ihre eigene Wahl für den Anfang. Kommt später eine Adresse für
   Schwerkraft, wird nur diese eine Zeile getauscht.

   Die Adresse steht an genau einer Stelle — hier. Wäre sie null,
   zeigte die Seite an der Stelle eine sichtbare Lücke statt einer
   erfundenen Adresse, und bau-start.py sagte es im Bau als Hinweis. */
var S_KONTAKT = {
  mail: 'netta.mandy@gmail.com',
  zusatz: 'Einfach per Mail, ohne Formular und ohne Newsletter. '
    + 'Gern auch auf Englisch.',
  /* Eine leere Mail ist schwer anzufangen: darum eine kleine Vorlage,
     zweisprachig wie die Bestellungen (4.12.). */
  betreff: 'Anfrage / Inquiry',
  vorlage: ['Hallo Mandy, / Hi Mandy,', '',
            'Worum es geht / What it is about:', '', '',
            'Was ich mir wünsche / What I am hoping for:',
            '(ein Gespräch, eine Übersicht, erst mal eine Frage',
            ' a conversation, an overview, just a question for now)', '', '',
            'Liebe Grüße / Best wishes', ''],
  lueckeTitel: 'Hier fehlt noch die Adresse',
  luecke: 'Sobald die Mailadresse für Schwerkraft steht, kommt sie in '
    + 'start-daten.js an eine Stelle (S_KONTAKT.mail) — und erscheint '
    + 'dann hier und im Impressum.'
};

/* ── Der Ehrlichkeitsabschnitt ────────────────────────────────
   REGELN.md: Was nicht belegbar ist, steht entweder nicht da oder mit
   dem Hinweis, dass es nicht belegbar ist. Auf dieser Seite ist das
   keine Fußnote, sondern Teil des Angebots. */
var S_EHRLICH = {
  titel: 'Woran du mich messen kannst',
  punkte: [
   'Die Fragen, die ich stelle, kommen teils aus der '
   + 'Individualpsychologie — einer psychologischen Schule mit '
   + 'Geschichte — und teils aus der astrologischen Überlieferung, die '
   + 'keinen Wirksamkeitsnachweis hat. Ich sage dir in der Sitzung, was '
   + 'woher kommt.',
   'Genau rechnen lässt sich: Positionen, Häuser, exakte Tage. Das '
   + 'ist Astronomie und nachprüfbar. Was diese Positionen bedeuten, ist '
   + 'Deutung und nicht nachprüfbar.',
   'Ich fange gerade an und arbeite mit meinen ersten Klient:innen. Das '
   + 'sage ich dir, bevor du dich entscheidest, und nicht danach.']
};
