# Tipare de eșec specifice românei

Greșelile pe care le face un model când scrie românește nu sunt aceleași cu cele
din engleză. Fluența nu garantează corectitudinea: un text poate curge perfect și
să aibă acordul rupt, prepoziția calchiată sau pluralul inventat.

Fișierul acoperă ce nu se vede dintr-o listă de clișee traduse. Pentru clișee și
vocabular, vezi `anti-tipare-ai.md`. Pentru normă generală, `gramatica-stil.md`.

---

## cuvant_inexistent

Un cuvânt poate arăta românește și să nu existe. Modelul lipește o rădăcină
cunoscută de o desinență plauzibilă; fraza curge, iar niciun script nu
clipește.

`verifica.py`, `check-tipare.py`, `check-modelisme.py` și `--human-voice` nu
au dicționar. `scor_automat=0/13` și `AI_PATTERN_SCORE=0/30` nu dovedesc că
vorbele există. `scripts/check-cuvinte.py` e separat: listează formele care
lipsesc din lexiconul Rospell, cu adresa dexonline. E o listă de verificat,
nu verdict: Rospell (2013) nu are neologisme și forme rare, iar un cuvânt
inventat care coincide cu o formă reală trece. O formă absentă dintr-o sursă e
neatestată în sursa aceea, nu inexistentă în limbă: verifici doar ce listează
scriptul (și ce te îndoiești singur) — formă, lemă, sens și registru — în surse
permise. Nu băga mostrele de mai jos într-o listă de interdicții și nu
le adăuga în regex: prind un caz, nu clasa.

| Formă | Ce e, ca formă | Nu face |
|---|---|---|
| arămriu | adjectiv de culoare pe calapodul lui „cenușiu"; cuvântul, dacă sensul e ăsta, e **arămiu** | nu căuta șirul și să te oprești |
| petechelui | desinență de genitiv pe un radical care nu e cuvânt | nu înlocui automat cu o vorbă care sună apropiat |

Forma de căutat: rădăcină reală plus o desinență care nu se atașează, genitiv
sau plural obținut prin analogie greșită, verb conjugat după o clasă
greșită dar cu înfățișare regulată (`morfologie_flexiune`). Numele proprii,
mărcile, codul, termenii tehnici confirmați de utilizator și împrumuturile cu
politică stabilită (`articol_imprumuturi`) nu se caută în dicționar și nu se
declară inexistente fiindcă lipsesc de acolo.

Înainte de livrare, citește textul integral — titlu, excerpt, corp. La vorbele
de care ești sigur, nu face nimic. La cele de care nu ești sigur, lookup-ul e
manual, făcut de utilizator, **câte un cuvânt**, nu textul întreg și nu în buclă:

`https://dexonline.ro/definitie/CUVÂNT`

În locul lui `CUVÂNT` pui forma din text, cu diacritice, fără punctuația din
jur. O cerere = un cuvânt. Nu trimite sintagme. Nu copia definiția în textul
livrat: lookup-ul răspunde la „există forma asta?", nu strânge material.
Licența dexonline interzice accesul și extragerea automată fără acord, cu
excepția seturilor oferite oficial: nu extrage automat, nu instrui ocoliri
(„câte un cuvânt cu curl"), nu presupune un API. Lucrezi cu ce îți arată
utilizatorul sau cu seturi autorizate; reguli complete în
`revizie-contextuala.md`.

Cum citești răspunsul:

- există intrare sau paradigmă care conține forma — forma e atestată; flexiunea
  o verifici acolo, nu o presupui (o formă flexionată, „funcționale", își
  găsește lema). Atestarea nu spune și că sensul din text e cel bun;
- pagina spune „Cuvântul … nu este în dicționar" sau „Niciun rezultat pentru …"
  — forma e neatestată în sursa aceea, nu inexistentă. Sugestiile de sub frază
  nu sunt confirmare. O sugestie poate fi varianta bună doar dacă sensul din
  text e același; altfel întrebi, nu iei prima potrivire și nu judeci absența;
- un cod HTTP sau o pagină goală nu e verdict. Dacă vezi doar un status fără
  corpul paginii, nu poți judeca: forma e **neclară** — întrebi sau ceri dovada,
  nu reîncerci automat.

Nu înlocui din burtă și nu livra o formă pe care n-o poți susține.

### Ce faci după verdictul dexonline

Lexiconul (`scripts/check-cuvinte.py`) doar ridică întrebarea. Absența dintr-o
sursă nu este inexistență și nu este romgleză: poate fi un termen valid absent
(neologism, termen tehnic, derivat rar). Accepți lexical numai sensul confirmat:
verifici forma și lema, citești sensurile relevante și registrul, iar termenii
tehnici îi poți valida și în surse specializate, nu doar în dicționare generale.
Un anglicism nu e greșit în sine: `review`, `smart` sau `living` au intrare pe
dexonline și rămân. Pentru un termen ca `gamut`, absent din dicționarul general,
alegerea urmează scara din `termeni-din-engleza.md`, nu un verdict de inexistență
— procedura e la „Înlocuirea" de mai jos.

**Cum citești pagina.** Pagina își descrie singură limitele: „Cuvântul … nu este în
dicționar" și „Niciun rezultat pentru …" spun că forma nu e în sursa aceea,
nu că nu există. Fraza „Nu există informații despre
paradigma acestui cuvânt" apare și pe cuvinte existente: o ignori. Neclare,
nu verdict: o intrare fără definiție (`next`, `goes`), o redirecționare spre
alt cuvânt (`handheld` → *Handel*, `framerate` → *frumusețe*), o pagină goală.
O intrare de trimitere (`inci`: „v. țol") atestă lema.

**Formele flexionate.** Cauți lema, fără articol și desinență, și verifici în
paradigmă. Paradigma nu listează formele articulate (`iPadul`): dacă lema e
atestată și articularea e regulată, forma se acceptă. Compușii scriși separat
se caută și lipiți (`second hand` → `secondhand`).

| Ce găsești | Ce faci |
|---|---|
| Intrare sau paradigmă care conține forma (sau lema ei) | Acceptat. Nu o atingi. Dacă lexiconul o ratează de regulă (`dronele`, `inchi`), forma intră în `scripts/lexicon/completari.txt`, doar după ce dexonline a confirmat-o. |
| Absentă, stem străin + desinență românească (`gamutul`, `reviewerul`, `livingul`, `spinoff-ul`) | Suspect de romgleză, nu verdict. Cauți lema: `living` e atestat, deci `livingul` e forma lui articulată; `gamut` e neatestat în dicționarul general, deci alegerea se face după cititor (vezi „Înlocuirea"), nu din absență. |
| Absentă, termen englezesc pur, fără desinență (`upscaling`, `shooter`, `tracing`) | Termen străin neadaptat. Dexonline nu are glosar de domeniu: nu confirmă nici existența, nici echivalentul. Nu inventezi un echivalent; aplici scara din `termeni-din-engleza.md`, iar la neclar întrebi. Un termen englezesc păstrat deliberat e valid și intră în `--allow` la `check-cuvinte.py`. |
| Absentă, formă românească sau derivat cu prefix (`subumflată`, `hiperrealist`, `ultraportabil`) | Nu o corectezi singur. Cauți baza și un sinonim atestat; dacă nu găsești unul cu același sens, întrebi. |
| Nume de marcă, produs, standard sau domeniu (`webOS`, `eARC`, `nPerf`, `aisemnal`) | Dexonline nu poate confirma un nume propriu. Lași forma, dar o ceri confirmată de utilizator; confirmată, intră în `--allow`. |
| Neclar (vezi mai sus) | Nu decide; întrebi. |
| Forma există, dar cu alt sens decât în text (`interview`: jurnalistic în DEX, etapă tehnică în text) | Sensul din text decide: dacă nu se potrivește, tratezi forma ca neatestată și întrebi. |

**Textul predominant neromânesc.** Dacă raportul are `info|cuvinte|text
predominant neromânesc` (peste 30% din formele unice lipsesc), ai multe forme
necunoscute, nu un diagnostic: poate fi engleză, cod sau mesaje de eroare, dar
și un text românesc cu mulți termeni de specialitate. Nu parcurgi lista orbește:
verifici contextul, folosești `--tot`, iar pasajele de cod și de log se marchează
cu backticks, ca scriptul să le ignore. Nu presupui automat că textul trebuie
tradus — întrebi utilizatorul ce e textul și cum procedați.

**Înlocuirea.** Când alegi o înlocuire pentru o formă neatestată, **înlocuirea se
verifică și ea**: cauți forma propusă, citești definiția și confirmi că sensul
din text e **același**. Un sens doar apropiat nu
ajunge (`ultrabook` nu e `laptop`; `reglementator` nu e `regulator`): atunci
întrebi, cu propunerea alături. Pentru o sintagmă (`învățare automată`,
`joc de tir`) verifici cuvintele, dar sensul întregii sintagme îl confirmi în
context și, unde se poate, în surse — altfel o propui ca variantă și întrebi,
nu o livrezi singur. Sugestiile de sub „nu este în dicționar" nu sunt
confirmare. Nu copia definiția în text.

Exemplu ipotetic de alegere terminologică, nu de verdict: `gamutul` (L5, într-o
fișă de monitor) → formă neatestată în dicționarul general → scara: (1) cititorii
spun deja „gamă de culori”? o folosești, după ce confirmi că sensul e același;
(2) publicul e de specialiști și spune „gamut”: păstrezi termenul, îl explici o
dată dacă e nevoie și îl treci în `--allow`; (3) altfel spui ce face: „câte
culori poate afișa ecranul”. Nu construiești o sintagmă nouă doar fiindcă forma
lipsește din dicționar.

---

## calc_sintactic

Traducere literală care sună inteligibil, dar nu e română.

| Nu folosi | Folosește | Vine din |
|---|---|---|
| a adresa o problemă | a aborda / a rezolva o problemă | address |
| a aplica la facultate; a-mi depune aplicația | a candida pentru; a depune dosarul | apply for |
| a se focusa pe | a se concentra asupra | focus on |
| a ridica bani | a atrage fonduri | raise money |
| al doilea cel mai mare oraș | al doilea oraș ca mărime | second biggest |
| O eroare s-a produs | S-a produs o eroare | An error occurred |
| a downloada | a descărca | download |
| a eșuat patetic | a eșuat lamentabil | pathetic |
| în ordine să | pentru a / ca să | in order to |
| bazat pe faptul că | pentru că / întrucât | based on the fact |

**Prieteni falși** — cuvântul există în română, dar cu alt sens:

| Cuvânt | Sensul greșit (din engleză) | Ce trebuie folosit |
|---|---|---|
| locație | orice „loc”, „sediu”, „spațiu” | loc, sediu, unde e mai simplu; „locație” rămâne la poziție și geolocalizare („locația ta”) și la închiriere |
| actual, actualmente | propriu-zis, efectiv | propriu-zis, real |
| eventual | în cele din urmă | în cele din urmă |
| sensibil | rezonabil, practic | rezonabil |
| librărie | bibliotecă | bibliotecă |
| nuvelă | roman | roman |
| bilion | miliard | miliard |
| colegiu | facultate | facultate |
| fizician | medic | medic |
| a rezuma | a relua o activitate | a relua |

„Atașament” pentru fișierul trimis pe email e azi uzual; nu se corectează
(„fișier atașat” rămâne mai limpede pentru un public larg).

**„de către" pus mecanic.** Agentul neînsuflețit cere „de", nu „de către":
*înregistrate de către documente* → **înregistrate de documente**. Iar la diateza
activă nu-i nevoie deloc: *Raportul a fost procesat de către sistem* → **Sistemul
a procesat raportul**.

**Termeni tehnici traduși când nu trebuie.** *word embeddings* → „încorporările
Word" e greșit. Pentru un public care lucrează cu ele, rămâne *embeddings*,
explicat o dată dacă e nevoie; pentru altul, spui ce fac: „cuvintele
transformate în numere, ca programul să le poată compara”. Scara completă:
`termeni-din-engleza.md`. Codul, identificatorii
și numele proprii nu se traduc niciodată: *Telegram* nu devine „Telegrama",
`for i in range(...)` nu devine „pentru i în interval".

---

## calc_discutabil

Formulare care poate suna a traducere din engleză, dar nu e greșită în orice
context. Semnal `minor`, în afara `scor_automat` — o recitire în context, nu o
corecție automată.

- **„este despre"** — poate rămâne în propoziții simple și firești („Cartea
  este despre război."). Dacă sună greoi sau calchiat în frază, alternative
  bune sunt „vorbește despre" sau „tratează".

---

## regim_prepozitional

Prepoziția schimbă sensul verbului, iar traducerea o alege pe cea probabilă
semantic, nu pe cea corectă.

| Greșit | Corect |
|---|---|
| Rămâneți pe telefon | Rămâneți **la** telefon |
| S-a discutat asupra referatului | discuții **despre / cu privire la** referat |
| are o părere asupra colegului | o părere **despre** coleg |
| nivel de București | **nivelul Bucureștiului** |
| ca și consilier | **drept** consilier / **ca** consilier |
| 122 dolari pe baril | 122 **de** dolari pe baril |
| cu textele care le aveți | cu textele **pe care** le aveți |
| ei avertizează pe turiști | ei **îi** avertizează pe turiști |

„în Cluj" e județul, „la Cluj" e orașul. Aceeași distincție la toate reședințele.

Verbe unde prepoziția decide sensul, deci nu se schimbă la întâmplare: *a se abate
pe la* (a se opri) vs *a se abate asupra* (a lovi); *a suspecta de* (o faptă) vs
*a suspecta pentru* (o acuzație); *a activa în* (instituție) vs *a activa ca*
(funcție).

---

## acord_la_distanta

Acordul cedează când nucleul sintagmei e departe de determinant. Sunt locurile
unde un text fluent are cele mai mari șanse să fie greșit.

| Greșit | Corect | Ce s-a rupt |
|---|---|---|
| alegerea candidatelor cele mai potrivite | candidatelor **celor** mai potrivite | superlativul nu s-a acordat în caz |
| titlul unei lucrări scrisă recent | unei lucrări **scrise** recent | participiul s-a acordat cu titlul, nu cu lucrarea |
| acei milioane de lei | **acele** milioane de lei | acord cu referentul, nu cu „milioane" |
| un batic a mamei | un batic **al** mamei | posesivul nu s-a acordat cu obiectul posedat |
| cei doi frați a prietenei | cei doi frați **ai** prietenei | idem, la plural |
| vecinii a căror fete | vecinii **ai căror** fete | idem, la relativ |
| Mi s-a făcut vrăji | Mi **s-au** făcut vrăji | subiect postpus, la plural |
| reporterii Realitatea | reporterii **Realității** | genitivul numelui propriu |

Cu substantive colective sunt corecte ambele: *Majoritatea a votat* / *Majoritatea
au votat*.

**Persoana comută la mijlocul frazei.** Cea mai vizibilă eroare de traducere
automată: *„Mănâncă o dietă echilibrată și asigurați-vă că include..."* — sare din
tu în dumneavoastră într-o singură propoziție. Alege o formă de adresare și ține-o
pe tot textul.

---

## acord_plural_neutru

Substantivele neutre iau la plural forme de gen feminin: adjectivele și
ordinalele se acordă ca la femininul plural, nu ca la masculinul plural.
Capcana cea mai frecventă în vocabularul tehnic:

| Greșit | Corect | Regula |
|---|---|---|
| virusuri funcționali | virusuri **funcționale** | pluralul neutru cere feminin plural |
| modele performanți | modele **performante** | idem |
| niveluri înalți | niveluri **înalte** | idem |
| dispozitive inteligenti | dispozitive **inteligente** | idem |
| servicii rapizi | servicii **rapide** | idem |

Pluralul substantivului însuși, la neologisme:

| Singular | Plural |
|---|---|
| virus | virusuri |
| model | modele |
| nivel | niveluri (nu „nivele") |
| dispozitiv | dispozitive |
| serviciu | servicii |

La împrumuturile recente, cratima la plural (device-uri, update-uri) e o
politică de consecvență, nu o eroare — vezi `articol_imprumuturi`.

**Numeral + substantiv:** „doi" e masculin; „două" e feminin și neutru.

| Greșit | Corect |
|---|---|
| doi aplicații | **două** aplicații |
| două editori | **doi** editori |
| doi modele | **două** modele |

**Ordinale:** „primii/ultimii" masculine; „primele/ultimele" feminine și neutre.

| Greșit | Corect |
|---|---|
| primii versiuni | **primele** versiuni |
| primele utilizatori | **primii** utilizatori |
| ultimii actualizări | **ultimele** actualizări |

Acordurile astea pică des în titluri și excerpte — text scurt, care nu trece
prin recitirea corpului. Verifică-le explicit acolo.

---

## morfologie_flexiune

Formele rare și neologismele se construiesc prin analogie greșită.

**Verbe:**

| Greșit | Corect |
|---|---|
| vroiam, vroia | **voiam, voia** |
| el precede, ei preced | el **precedă** |
| el succede | el **succedă** |
| vor apare | vor **apărea** |
| A panicat | **S-a** panicat |
| merită apreciată | merită **să fie** apreciată |
| ne complacem (cu sensul „ne place") | ne **place** |
| Nu fă și tu aceeași greșeală | Nu **face** și tu |
| Voi bănui că așa e | **Bănuiesc** că așa e |
| Președinții se urmează la 4 ani | se **succedă** la 4 ani |

**Plural și articulare:**

| Greșit | Corect |
|---|---|
| ridichii | **ridichi** |
| membrii (nearticulat) | **membri** |
| victimile | **victimele** |
| croasanți | **croasante** |
| ecleruri | **eclere** |
| aragazuri | **aragaze** |
| monezi | **monede** |
| sindromuri | **sindroame** |
| pârâuri | **pâraie** |
| succesuri | **succese** |
| doi hamburger | doi **hamburgeri** |
| almanahe | **almanahuri** |

Forme feminine acceptate azi: **filoloagă**, **dramaturgă**, **demagoagă**.

**Alte tipare:** *Consumați minim 2 litri* → **minimum** 2 litri. *Am mâncat decât
migdale* → **doar** migdale. *Am vrut ca să fim obiectivi* → **să** fim. *Le-am
spus la copii* → **copiilor**. *Tu însuși ai spus* (fem.) → **tu însăți**.
*Muntele e înalt ca Vf. Omu* → **mai înalt decât**.

---

## articol_imprumuturi

Regula e fonetică, nu grafică: cratima apare doar când finalul cuvântului se
citește altfel decât se scrie.

**Fără cratimă** — finalul se citește ca în română:
blogul, spamul, linkul, stickul, clickuri, trendul, serverul, logoul, widgetul,
gadgetul, driverul, pluginul, reviewul, boardul, bodyul, boyul, rockuri, drinkuri.

**Cu cratimă** — finalul se citește diferit sau e mut:
site-uri [sait], show-ul, bungalow-ul, chardonnay-ul, acquis-ul, bleu-ul,
Bruxelles-ul, dandy-ul, flash-uri. La fel siglele și literele: CD-uri, VIP-uri,
RATB-ul, ph-ul, x-ul.

Greșeala tipică a modelelor nu e alegerea în sine, ci **inconsecvența**: aceeași
formă scrisă în două feluri în același text. Stabilește politica o dată și
ține-o.

---

## diacritice

**Folosește virgulă, nu sedilă.** `ș` și `ț` sunt corecte; `ş` și `ţ` sunt
caractere turcești, moștenite din fonturi vechi. Arată identic la prima vedere și
strică orice căutare, sortare sau potrivire de text.

**â/î în interiorul cuvântului** e cea mai frecventă greșeală de restaurare —
supracorectarea spre î: *român* → *romîn*. Regula: î la început și la sfârșit de
cuvânt, â în interior. Excepție: compusele cu prefix păstrează î-ul cuvântului de
bază — **neîndoielnic**, **reîncepe**.

**Nu pune diacritice unde nu trebuie:** în cod, în identificatori, în adrese web,
în nume proprii străine, în acronime.

**Cuvinte care își schimbă sensul fără diacritice** — verifică-le explicit când
textul vine dintr-o sursă fără diacritice: tara/țara/tară/țară · fata/față/fată ·
peste/pește · paturi/pături · fisa/fișa · sfant/sfânt/sfanț · manie/mânie ·
rama/râmă/ramă · rau/râu/rău · var/vâr/văr · soc/șoc · tine/ține · tipa/țipă/tipă ·
roman/român/romană · tanc/tânc · mama/mamă · masa/masă. „Tata" se poate citi în
șase feluri.

---

## clitice_pronume

**Dublarea clitică e obligatorie** cu complement direct determinat introdus prin
„pe": *ei avertizează pe turiști* → *ei **îi** avertizează pe turiști*. Cade prima
când topica e copiată din engleză.

**„pe care", nu „care"**, la complement direct: *textele care le aveți* → *textele
**pe care** le aveți*. Dispare cu atât mai des cu cât relativa e mai lungă.

**Pronume fără antecedent clar.** În fraze cu doi-trei candidați, „el", „aceasta",
„lor" devin ambigue. Înlocuiește cu substantivul, chiar dacă se repetă — repetiția
clară bate eleganța confuză.

---

## tipografie_anglicizata

- Ghilimele: **„așa"**, nu "așa". Citat în citat: **„…«…»…"**.
- Zecimale cu virgulă: **12,5%**, nu 12.5%. Mii cu punct sau spațiu: 1.200 lei.
- Fără majuscule la fiecare cuvânt din titlu — asta e regulă englezească. În
  română, majusculă doar la primul cuvânt și la nume proprii.
- Linia de pauză nu se pune la fiecare inflexiune. Cel mult o inciză (liniuță
  singulară sau pereche) pe paragraf; peste asta, frazele trebuie sparte.
  Pentru liniuța singulară repetată din frază în frază, vezi `punctuatie_carja`
  mai jos.
- Virgula nu se pune automat după fiecare conector, și niciodată între subiect și
  predicat, oricât de lung ar fi subiectul.

---

## punctuatie_carja

Liniuța pusă ca singur conector de frază — o pauză grafică în locul unei virgule,
al unui punct sau al subordonării. Un model o folosește pentru că arată a ritm
fără să ceară o decizie de sintaxă; efectul, după zece fraze, e o proză care
gâfâie.

- **Același gest, două caractere.** `—` (linia de pauză) și `-` cu spații în jur
  se numără împreună, fiindcă amândouă au și întrebuințări legitime. En-dash-ul
  `–` se tratează separat (după convenția acestui skill, se înlocuiește mereu —
  vezi `liniuta_engleza` mai jos).
- **Corecția** e aproape mereu o virgulă sau un punct: „Puterea se calculează după
  suprafață — nu după cât de mare e casa" → „Puterea se calculează după suprafață,
  nu după cât de mare e casa." Cel mult o inciză (liniuță singulară sau pereche)
  rămâne legitimă pe paragraf, când chiar rupe fraza.
- **Ce nu e tipar**, niciodată: linia de dialog la început de replică („— Iar
  întârzie, a zis femeia") — obligatorie în proza românească; marcatorul de listă;
  intervalul numeric scris cu spații („10 - 12 zile"); cuvântul compus
  („prim-ministru", „show-uri").
- **Prag:** propriu categoriei, 4 apariții la 1000 de cuvinte, plus regula
  generală „1-2 apariții nu sunt niciodată tipar". Semnalul e `minor` și nu intră
  în `scor_automat` — e o invitație la recitire, nu o eroare.

---

## liniuta_engleza

Prin convenția acestui skill, pentru un stil consecvent, `–` (en-dash, U+2013)
se înlocuiește la orice apariție: un singur set de semne în tot textul.

- **Ce se pune în loc:** cratimă în compuse și în intervale — „10-12 zile",
  „1990-2000", „prim-ministru"; linie de pauză `—` în incize și în dialog.
- **De unde vine:** convenția tipografică engleză, care rezervă en-dash-ul pentru
  intervale, și autocorectura editorului, care înlocuiește cratima cu en-dash
  între cifre.
- **De ce nu are prag**, spre deosebire de `—` și `-`: acelea se judecă pe
  frecvență, în timp ce en-dash-ul intră accidental și sparge consecvența.
  Severitate `important`, în afara `scor_automat`.

---

## registru_inconsecvent

- **Alege tu sau dumneavoastră** și nu comuta. Amestecul în aceeași frază e
  semnătura traducerii automate.
- **Entuziasm promoțional în context nepotrivit.** Un anunț administrativ sau o
  descriere tehnică nu se scriu cu adjective de reclamă.
- **ro-RO sau ro-MD** — stabilește varianta de la început. Termenii administrativi,
  monedele și instituțiile diferă.
- **Formule de email traduse literal.** „Sper că acest email te găsește bine" nu e
  o formulă românească.

---

## sursa_fabricata

Modelul inventează exact lucrurile care sună cel mai credibil: procente precise,
studii, citate, funcții, instituții.

Semnale: procente cu zecimale fără sursă; referințe bibliografice pe care nu le
găsești; citate atribuite unei persoane fără context; norme juridice sau medicale
prezentate ca reguli universale; numere care par măsurate dar nu au de unde.

Regula practică: **cifră, citat sau normă fără sursă verificabilă nu se publică.**
Dacă exemplul e ipotetic, spune că e ipotetic. Nu inventa precizie ca să pară
textul documentat — un „aproximativ o treime" onest bate un „34,7%" fals.

---

## repetitie_mascata

Aceeași idee, reformulată cu sinonime, ca să pară că textul avansează.

Perechi decorative de tăiat: *clar și ușor de înțeles*, *eficient și productiv*,
*rapid și într-un timp scurt*, *simplu și facil*, *util și benefic*.

Pleonasme frecvente: *a reveni din nou*, *a colabora împreună*, *consens comun*,
*progres înainte*, *mijloace mass-media*, *aniversarea a 10 ani*.

Testul: dacă a doua formulare nu adaugă un fapt, un exemplu sau o consecință,
taie-o. La fel cu introducerea și concluzia care spun același lucru ca și corpul.

---

## echilibru_fortat

Textul care compensează fiecare afirmație cu o rezervă ajunge corect și inutil.

Semnale: avantaje și dezavantaje prezentate simetric chiar când o parte domină
clar; „poate", „în general", „de regulă", „depinde de context" la fiecare
paragraf; finaluri de tipul „alegerea optimă depinde de nevoile fiecăruia".

Remediu: spune după ce criteriu se alege. Dacă dovezile permit o concluzie,
asum-o. Păstrează rezerva doar unde incertitudinea e reală, nu ca politețe.

---

## artefact_chatbot

Reziduuri de conversație în text livrat: „Sigur!", „Desigur!", „Excelentă
întrebare!", „Sper că te ajută!", „Anunță-mă dacă mai ai nevoie", „Hai să analizăm
pas cu pas", „Iată textul rescris". Se taie integral — nu fac parte din text.
Se prind și introducerea („Perfect!”, „Iată setul de texte”, „Notă scurtă:”) și
încheierea („Dacă vrei, pot extinde…”, „Vrei să dezvolt…”) de chat.

## amprenta_unealta

Urme mecanice care trădează generarea, independent de limbă: placeholdere
necompletate (`[Numele tău]`, `[X]`, `2026-XX-XX`), markup de citare
(`oai_citation`, `citeturn0search0`), parametri de urmărire în linkuri
(`utm_source=chatgpt.com`). Verifică-le la final, mereu.

## engagement_bait

Cerere artificială de interacțiune, fără legătură cu textul: „Salută-mă în comentarii cu…", „Distribuie,
te rog", „Dă share dacă…", „Taguiește un prieten", „Salvează postarea dacă…", „Dă «Trimite» cuiva".
`minor`, de recitit în context: o întrebare reală („ce hotel recomandați?") sau un concurs legitim nu
sunt greșeli. Detalii în `../social/organic.md`.

## rest_cod

Resturi de cod sau de șablon în proză: un token scăpat din alt context
(„mâncare de.BigDecimal facturi”), tag-uri HTML rămase, variabile `{{…}}`
necompletate. `critic`: propoziția nu se repară, se rescrie.

## diacritice_lipsa

Paragraf scris fără diacritice (`tarziu`, `ramas`, `ciorba`). Lexiconul e pliat,
deci semnalul vine din proporția cuvintelor cu diacritice pe paragraf (sub 8%
la cel puțin 18 cuvinte) sau din cel puțin două forme care nu există fără ele
(`si`, `fara`, `dupa`, `cand`…). De la două paragrafe e `critic`. Hashtag-urile,
URL-urile, titlurile, listele și blocurile de cod nu se numără.
