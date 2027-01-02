# Revizie contextuală — propoziție cu propoziție, pe sens

Scripturile prind tipare, nu sens. O construcție nouă, nefirească, iese curată
din `verifica.py` fiindcă nu seamănă cu nimic din liste — și niciun script nu
învață modelul din ce i-ai corectat o dată. Fișierul ăsta e trecerea manuală
care lipsește: citești **toate** propozițiile în context de paragraf și public,
nu doar cuvintele suspecte sau semnalele din raport. Se aplică în fluxul deja
existent AUTOCORECȚIE → PASUL DOI → POARTĂ; nu e un flux nou.

## procedura

Parcurgi textul FINAL (nu draftul) cap-coadă, inclusiv titlul și excerptul ca
texte separate, lângă corp. Titlul, excerptul și headline-urile de anunț se
citesc și **standalone**: ajung la cititor fără corp (rezultat de căutare,
inbox, anunț), deci au nevoie de referenții lor proprii — un adjectiv sau un
pronume pe care corpul l-ar dezambigua rămâne rupt în titlu. La fiecare
propoziție întrebi, în ordine (întâi, la text literar: „ce imagine sau acțiune
concretă e aici?”; dacă nu există, taie propoziția, nu o rescrie):

1. **Verb–obiect:** cine face ce, cui? Verbul cere un obiect de tipul potrivit
   (o decizie se „ia", o cerere se „trimite", o întrebare se „pune")? Dacă e
   verb-umbrelă (*face, oferă, asigură, permite*), există un verb concret de
   mecanism? Regimul (caz, prepoziție, diateză) și registrul verbului se
   potrivesc profilului ales? (Ghid practic: `verbe-potrivite.md`.)
2. **Sensul expresiei:** formula există ca formulă, sau sunt doar cuvinte
   corecte puse unul lângă altul? Expresiile nu se traduc cuvânt cu cuvânt.
   Test de retraducere: dacă fraza se înțelege abia retradusă în engleză, o
   rescrii (`termeni-din-engleza.md`).
3. **Referentul:** fiecare pronume, demonstrativ și posesiv trimite la un
   singur candidat? Cu doi-trei candidați în frază, înlocuiești cu
   substantivul — repetiția clară bate eleganța ambiguă.
4. **Coerența:** la transformare — ce se schimbă în ce? La comparație — ce e
   comparat cu ce, pe ce scară măsurabilă? La cauzalitate — ce cauzează ce,
   prin ce mecanism?
5. **Rolul cititorului:** ce i se cere să facă, să creadă sau să simtă? Poate
   face asta (are contul, butonul, dreptul, informația)? Acțiunea imposibilă e
   eroare, nu stil.
6. **Jargon/registru:** termenul se potrivește genului și publicului? Un termen
   tehnic corect într-o fișă tehnică nu se „simplifică"; același termen într-un
   text pentru public larg se explică sau se înlocuiește.

Pentru fiecare problemă notezi în raportul de audit (livrabil în modurile
`audit`/`human-voice`, intern în `rescriere`/`editare`): **citatul exact**,
**motivul concret** (care întrebare de mai sus pică și de ce), **corecția
minimă** (schimbi doar ce repară sensul) și **verdictul**:

- `eroare susținută` — demonstrabilă printr-o regulă, o sursă sau contextul
  explicit din text (construcție nefirească, acțiune imposibilă, contradicție
  internă); se corectează.
- `suspiciune contextuală` — miroase a calc sau a referent rupt, dar sprijinul
  lipsește; se verifică, nu se corectează din burtă.
- `preferință` — ambele forme stau în picioare; alegi deliberat și mergi mai
  departe.
- `neclar` — sensul nu se poate reconstrui; întrebi utilizatorul.

Pe lângă verdict, ții o **urmă internă** pe fiecare propoziție, nedelivrată în
orice mod: `OK` (nicio problemă — propoziția rămâne neatinsă), `RESCRIU`
(problemă constatată — citat, motiv, verdict în raport; în rescriere/editare
primește și corecția minimă), `NECLAR` (sensul nu se poate reconstrui —
întrebare). La final nicio propoziție nemarcată: titlul, excerptul și
etichetele de anunț se marchează ca unități proprii, nu o dată cu corpul.
Întrebările `NECLAR` se strâng pe parcurs și se pun o singură dată, grupat.

Nu rescrie pasaje bune: o propoziție fără problemă rămâne neatinsă, chiar dacă
s-ar putea formula și altfel. Auditul nu editează: în modurile audit/human-voice
livrezi raportul fără să modifici textul; în rescriere și editare, observațiile
intermediare rămân interne și nu poluează livrarea. Pe FINAL, maxim 2 cicluri
audit → editare minimă → reverificare; dacă rămâne dezacord sau necunoscut,
escaladezi (întrebi), nu iterezi a treia oară.

Corecția aplicată se recitește și ea — o reparare poate introduce probleme noi.
Fiecare corecție se verifică pe cinci planuri: **sens** (promisiunea, negațiile
și intenția rămân aceleași), **repetiție** (înlocuirea nu aduce un cuvânt deja
folosit în propozițiile vecine), **adresare** (nu comută `tu`↔`dumneavoastră`),
**registru** (nu mută textul în alt registru decât cel stabilit la CONTRACT)
și **fapte** (nu inventează cifre, mecanisme sau surse neconfirmate). Dacă
singura îmbunătățire care merge la subiect cere un fapt pe care nu-l ai,
propoziția rămâne `NECLAR` și întrebi — nu aproximezi.

Ce nu sunt erori: **metaforele și intonația** nu se „corectează" automat —
într-un text literar redundanța poate fi stil, iar o metaforă legitimă rămâne
chiar dacă sună neobișnuit la prima citire. Un text **conversațional** nu
înseamnă telegrafic și nici colocvial forțat: registrul ales la CONTRACT
decide, nu o regulă de simplificare. Protejezi **faptele, cifrele, numele,
negațiile, obligațiile și intenția** textului: o corecție care schimbă ce
promite textul e mai gravă decât greșeala pe care o repară.

Două mini-cazuri, ca principiu (nu ca listă de interdicții):

- „Raportul face o poză de ansamblu a pieței." — alegere contextuală, nu eroare:
  poate fi metaforă, poate fi formulă neașezată. Fără sursă care s-o infirme și
  fără ruptură logică în context, verdictul e `preferință`, cu alternativa neutră
  „Raportul dă o vedere de ansamblu a pieței." Alegi deliberat după registru —
  într-un text cu voce poți păstra metafora — fără interdicție.
- „După ce firma a preluat distribuitorul, și-a schimbat directorul." — al cui
  directorul? `suspiciune contextuală` spre `neclar`: dacă paragraful anterior spune
  explicit că distribuitorul și-a schimbat directorul, corectezi minim cu
  substantivul; altfel întrebi înainte să alegi — o rescriere care alege singură
  poate inversa sensul.

## revizie pe câmpuri (articole și pagini online)

Aceasta este extinderea obligatorie a reviziei contextuale înainte de livrarea unui articol sau a unei pagini online (în același flux AUTOCORECȚIE → PASUL DOI → POARTĂ, nu ca o a doua poartă separată).

**Câmpuri obligatorii de parcurs:**
- **SEO title** (`<title>` / câmpul SEO din plugin), dacă există;
- **H1** (titlul vizibil al paginii / `post_title`);
- **meta descrierea**;
- **excerpt-ul separat**, dacă se aplică (`EXCERPT_RO`, rezumat de card/listă, `post_excerpt`);
- **fiecare H2 și H3**, în ordinea din pagină.

**Ordinea de citire (în doi pași):**
1. **Ca snippet și outline (standalone):** citește perechea SEO title + meta/excerpt ca rezultat de căutare și lista H1 → H2/H3 ca schelet al paginii. Verifică: referenți proprii fără corp, promisiune clară fără șablon sau clickbait, fără etichete plate. **SEO title și H1 pot coincide legitim** — nu cere variație artificială între ele; evită însă repetarea inutilă a titlului în meta descriere (meta continuă promisiunea, nu o parafrazează gol).
2. **Față de secțiunea reală și decizia cititorului (brief):** confruntă fiecare câmp cu corpul efectiv al secțiunii și cu decizia cititorului + dovezile confirmate din CONTRACT/CONTEXT (la o sursă străină: faptele în română). Promisiunea din titlu, meta, excerpt și fiecare subtitlu trebuie onorată de textul real, fără fapte inventate și fără exagerări.

**Formatul rezultatului per câmp:**
- Fiecare câmp listat primește un **verdict explicit** (`OK`, `eroare susținută`, `suspiciune contextuală`, `preferință`, `neclar`).
- Pentru `eroare susținută` (și pentru `suspiciune contextuală` susținută de sursă/context), raportează: **citatul exact**, **motivul concret** și **înlocuirea minimă susținută de dovezi** (fără fapte inventate; textul deja bun rămâne neatins).
- Pentru `neclar` și `preferință`, **nu cere și nu inventa o înlocuire**: la `neclar` notează exact ce dovadă/clarificare lipsește (întrebi); la `preferință` păstrează formularea existentă (sau notează că rămâne la alegerea autorului).

**Context separat, auto-review și separarea de markup:**
- Când gazda sau coordonatorul suportă și permite un reviewer în **context proaspăt**, trimite un prompt mărginit: câmpurile + textul final + decizia cititorului / brieful + dovezile confirmate, ca fapte în română, nu sursa străină — **fără** raționamentul intern sau justificările scriitorului.
- Dacă un context separat nu e disponibil sau nu e permis, rulează aceeași revizie pe câmpuri ca **auto-review** și declară explicit asta.
- **Reviewer-ul nu editează markup crud** (HTML, blocuri Gutenberg, fișiere sursă): livrează doar verdictul, citatul, motivul și înlocuirea minimă de text; aplicarea în markup urmează `references/seo/markup.md`.

**Traseu scurt (doar metadate/heading-uri):**
- Când cerința cere doar scrierea, auditul sau repararea metadatelor ori a heading-urilor (SEO title, H1, meta, excerpt, H2/H3), rulează revizia pe câmpuri față de corpul existent și brief **fără să editezi corpul**.

## exemple greșit → bun, cu control

Cinci familii frecvente, fiecare cu perechea greșit/bun (a cincea e alta:
pereche suspectă de recitit, nu eroare demonstrabilă) și un control care
*pare* din aceeași familie, dar stă în picioare — nu-l „corecta". Formulările
sunt sintetice; le adaptezi genului, registrului și subiectului textului, nu
le copiezi ca șabloane.

1. **Referent lipsă (întrebarea 3), titlu standalone.** greșit: „Ce câștigi
   când e rapidă" — rapidă *ce*? Titlul e standalone: corpul nu-l poate
   dezambigua. bun: „Ce câștigi cu un site rapid". control: „Ce câștigi când
   e rapidă pagina?" — referentul e în titlu, se păstrează.
2. **Formulare abstractă, nefirească pentru public (întrebările 2 și 6).**
   greșit: „Viteza bună se vede în confortul fiecărei vizite" — formulare
   abstractă, pe care publicul căruia îi e adresată n-ar rosti-o; nu e eroare
   gramaticală și nu ține de un actor lipsă, ci de formulare. bun: „O pagină
   care se încarcă rapid face navigarea mai plăcută" — aceeași idee, în
   vorbirea firească pentru același public. Corecție greșită: „pagina se
   încarcă în 1,8 secunde" fabrică o cifră neconfirmată — faptele nu se
   inventează în timpul corecției. control: „Clienții revin pentru că nu mai
   așteaptă la plată" — tot generală la prima citire, dar firească pentru
   public; se păstrează.
3. **Repetiție fără informație nouă.** greșit: „Site-ul e rapid. Găsești repede ce
   cauți. Plătești repede. Repede, la fiecare pas." — aceeași idee, de patru
   ori; corecția păstrează un singur „repede" și dă fapte concrete pentru
   restul. Repetiția pe cuvinte nu e interzisă în sine: anafora, refrenul sau
   lanțul de idei rămân când aduc claritate sau efect. control: un singur
   „repede" cu un detaliu concret lângă el („Se încarcă repede, fără scripturi
   care blochează ecranul") nu e eroare — repetiția se judecă pe densitate și
   pe idee repetată, nu pe apariția cuvântului.
4. **Adresare mixtă.** greșit: „Îți salvăm timpul. Vă oferim suport 24/7." —
   comutarea `tu`↔`dumneavoastră` rupe relația; alegerea e a contractului
   (pasul 2 din flux), nu a corectorului. bun: uniformizezi la persoana
   stabilită la CONTRACT. control: citatul unui client își păstrează propria
   adresare („Vă mulțumim pentru ajutor", scrie o clientă) — vocea altcuiva
   nu se uniformizează.
5. **Colocare suspectă verb–obiect (întrebarea 1), nu eroare demonstrabilă.**
   suspect: „Imaginile neoptimizate frânează încărcarea paginii." — verbul
   «a frâna» cu obiectul «încărcarea» miroase a calc după «slows down
   loading»; verdictul rămâne `suspiciune contextuală` până e verificat în
   sursele permise — nu se corectează din burtă și nu se declară «calc
   confirmat». Reformulare care păstrează sensul: „Imaginile neoptimizate
   încetinesc încărcarea paginii." — același conținut (ceva întârzie
   procesul), fără să presupună că pagina e lentă; întrebarea de recitire:
   „Ce încetinește încărcarea?". controale: „Sistemul de frânare suportă
   încărcarea maximă a remorcii." — aceleași rădăcini într-o construcție
   legitimă (echipament + sarcină); „Camionul frânează la rampa de
   încărcare." — frânare fizică legitimă, pe care scanerul o poate marca:
   fals pozitiv acceptat și documentat, de aceea mesajul lui e neutru (de
   recitit în context, fără calc sau site prezise). Se păstrează amândouă,
   pentru că perechea de cuvinte nu e delict — construcția e cea judecată.
   `scripts/check-calcuri.py`
   (rulat și de `verifica.py`; `references/limba/calcuri.json`) marchează perechi din familia
   asta pentru recitire, pe aceeași propoziție, într-o fereastră pe cuvinte;
   semnalul e punct de plecare pentru trecerea asta, nu verdict.

## dovezi

Judecata fără sprijin rămâne etichetată (`suspiciune contextuală`, `neclar`),
niciodată «confirmat». Sprijinul poate fi o regulă, o sursă sau contextul
explicit din text: o nepotrivire logică vizibilă în text (acțiune imposibilă,
contradicție internă) se susține din context, nu cere neapărat o intrare DEX. Sursele, pe roluri:

- **DEX / surse explicative de sensuri și expresii** — pentru ce înseamnă o
  vorbă și ce sensuri are o expresie. Citește **forma și lema plus TOATE
  sensurile relevante, registrul și ediția**; fără cherry-pick de sens și fără
  citat decorativ.
- **DOOM — forme și morfologie, nu definiții.** Îți spune cum se scrie și cum
  se flexionează, nu ce înseamnă.
- **Gramatică și uz** — pentru construcții (regim prepozițional, acord,
  topică): ce construcție e legitimă, nu ce sens are un cuvânt.

Două limite care nu se negociază: **absența nu dovedește inexistența**
(o formă poate lipsi dintr-o sursă și exista în limbă), iar **existența formei
nu dovedește potrivirea sensului** (cuvântul există, dar cu alt sens decât cel
din text — atunci îl tratezi ca neatestat, ca la `tipare-ro.md`
§cuvant_inexistent). Dovada înseamnă: sursă / ediție / identificator sau URL +
explicația legăturii cu propoziția din text. Fără sursă disponibilă, concluzia
e `neconfirmat` / întrebare, nu PASS lexical implicit. Și nu promite ce nu poți
livra: DEX-ul conține și expresii, dar nu validează orice combinație nouă —
potriveala unei colocații noi se judecă în context, nu se „demonstrează"
printr-o singură intrare.

## acces

- Licența dexonline (dexonline.ro/licenta) interzice accesul și extragerea
  automată fără acord, cu excepția seturilor oferite oficial. Asta te privește
  direct: **nu autoriza scraping și nu instrui ocoliri** — nici „câte un
  cuvânt cu curl", nici API presupus. Lookup-ul e manual, făcut de utilizator;
  tu lucrezi cu dovezi furnizate de el sau cu seturi autorizate.
- DOOM afișează pe doom.lingv.ro licența CC BY-NC-SA 4.0: o respecți ca atare —
  nu încorpora conținutul implicit într-o distribuție comercială și nu copia
  definiții protejate în repo. Linkurile către o sursă nu înseamnă permisiune
  de copiere.
- Dacă utilizatorul oferă un extras dintr-o sursă ca să verifici un sens, îl
  folosești la verificare; nu presupune din asta un drept de redistribuire.

## evaluare — propunere, nu rezultat

Corpusul de pilot există la `tests/fixtures/evaluare-contextuala.json`:
cazuri sintetice draft, etichete nevalidate uman, cu split pe familie;
`referinta` crește cu familii noi, `holdout` rămâne înghețat.
Câtă vreme etichetele nu sunt validate uman, **nu pretinde benchmark trecut
sau câștig măsurat** — e material de lucru, nu dovadă.

Propunerea de evaluare onestă, când vine vremea: compară bază vs instrucțiuni
vs instrucțiuni + dovezi, pe același model și aceeași configurație; raportează
rezultate ca numărări (câte erori susținute prinse, câte fals-pozitive, câte
escaladări corecte), nu ca scor unic. Concluziile despre grounding se trag doar
pe minimum 20 de cazuri cu surse atașate, cu etichete validate uman **înainte**
de rulări și fără leakage din holdout. Proba anterioară cu Hunspell și cu
LanguageTool, pe 20 de cazuri, nu certifică performanță generală — e doar pilot,
nu garanție. LanguageTool nu se adaugă ca dependență acum.

Pentru numărări pe predicții **deja furnizate** (fișier cu `id` + `verdict`
per caz, rezultat al unei rulări anterioare), `scripts/evaluare-contextuala.py`
le compară cu etichetele corpusului și raportează potriviri, ratări,
fals-pozitive și escaladări, per split. Predicțiile trebuie să acopere toate
cazurile; `--split referinta|holdout` limitează validarea și numărarea la
splitul ales. Scriptul nu rulează niciun model și nu
evaluează texte — doar numără; ieșirea poartă statusul draft al corpusului.
Igiene holdout: se iterează pe `referinta`, holdout-ul se măsoară o dată, la
final, iar exemplele din ghid (de mai sus inclusiv) nu se copiază în corpus.
Testele verifică doar suprapunerea literală de câte 6 cuvinte cu ghidul — nu
dovedesc absența leak-ului semantic; apropierea tematică dintre cazurile noi
și exemplele ghidului rămâne decizia celui care le adaugă.
