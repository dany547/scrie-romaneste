# Titluri, subtitluri, meta — etichetele conținutului

Regulile anti-clișeu taie ornamentul gol. Nu-ți cer titluri plate. „Centrale
termice pe gaz" e unic, descriptiv, cu termenul în față, sub 60 de caractere —
și nu merită clickul. Eticheta trece verificările și pierde cititorul.

Meșteșugul de bază e deja în `references/limba/scris-eficient.md` §4: „Ghid
complet" nu spune nimic. Fișierul ăsta îl dezvoltă, nu îl rescrie.

## 1. Anatomia

Un titlu care lucrează are două-trei din patru piese. Toate patru înghesuie.

- **Subiect concret** — termenul căutat, în față, cu topica românească.
- **Promisiune specifică** — cu ce pleacă cititorul, nu „tot ce trebuie să
  știi".
- **Precizie** — o cifră, un prag, o condiție: „sub 4000 de lei", „la bloc",
  „în 20 de minute". Precizia e un exemplu de formă, nu o statistică de
  inventat.
- **Unghi** — o restricție, un contrast, o consecință, o experiență.

De regulă, termenul principal stă devreme în titlu, dar fără să rupă topica
românească sau să înghesuie cuvinte-cheie. Restul frazei spune de ce merită
deschis, legat de decizia cititorului.

## 2. Titluri duble

Subiect — beneficiu, legate cu `—`, `:` sau o paranteză:

- `Centrale pe gaz la bloc: ce rămâne după montaj`
- `Pompă de căldură — merită doar cu casa izolată`
- `Contabilitate PFA (ce declarații ai în primul an)`

Al doilea membru nu repetă primul. Dacă poți tăia tot ce e după `:` și nu
pierzi nimic, n-aveai un titlu dublu, aveai o etichetă cu coadă.

## 3. Etichete în paranteze drepte

`[Ghid]`, `[Șablon]`, `[Studiu de caz]`, `[Calculator]` — doar când pagina
chiar livrează asta. Un articol care povestește nu e `[Ghid]`. O pagină fără
câmpuri de calculat nu e `[Calculator]`.

## 4. Lungime

`<title>` stă la ~60 de caractere (scriptul semnalează doar peste 65 —
`CARACTERE_MAX_TITLU`). Trunchierea în rezultate e pe lățime, nu pe
număr: în română cuvintele sunt mai lungi decât în engleză, deci numeri
caractere, nu cuvinte. H1-ul din pagină poate depăși; `<title>` nu.

## 5. Interzis: clickbaitul de tabloid

Nu: „nu-ți vine să crezi", „ce a urmat", „motivul te va surprinde",
„ATENȚIE!", un cuvânt întreg în majuscule, două semne de exclamare, curiosity
gap fără răspuns în pagină.

Cititorul român recunoaște registrul din presă de scandal. Clickul care vine
de acolo se întoarce imediat — și titlul neonorat e cea mai scurtă cale spre
bounce.

## 6. Interzis: titlul-șablon de agenție

Nu:

- „Ghidul suprem pentru X" / „Tot ce trebuie să știi despre X" — calcuri din
  engleză, goale.
- „X: ghid complet 2026" lipit mecanic pe orice subiect.
- „Top 10 cele mai bune X" fără criteriul declarat în titlu.
- Superlativ nesusținut: „cea mai bună", „perfectă", „ideală".
- Cuvântul-cheie cu topica ruptă în subtitlu — deja în `core.md`, registrul
  „articol SEO".

Titlul unei surse străine nu se traduce: „De ce X schimbă jocul” sau „Tot ce știai despre X e greșit” se
refac din promisiunea textului tău (`../limba/termeni-din-engleza.md`).

## 7. Subtitluri (H2/H3)

Mini-titluri, nu etichete de cuprins. Testul: înșiră toate H2-urile. Dacă
obții cuprinsul unui manual — Beneficii, Caracteristici, Preț, Concluzie —
sunt plate.

Alternează întrebarea (cum ar tasta cititorul, vezi `geo.md`) cu afirmația și
cu consecința. Nu toate întrebări: o pagină de „Ce este / Cum funcționează /
Cât costă / Concluzie" e tot un șablon, doar interogativ.

Un H2 bun se poate citi singur și spune o frază din articol, nu un raft din
schelet.

## 8. Meta descrierea

Continuarea promisiunii, nu rezumatul titlului. ~150-160 de caractere, un verb,
un motiv de a intra. Nu repetă titlul cu alte cuvinte.

Titlu: `Centrale pe gaz la bloc: ce rămâne după montaj`
Meta: `Prețul afișat nu include coșul. Vezi ce mai intra în factură și ce poți
tăia înainte să semnezi.`

Excerptul (TITLE_RO / EXCERPT_RO, descrierea de card, rezumatul din listă) e
aceeași piesă. Se recitește separat de corp.

## 9. Contractul titlu–corp

Dacă titlul dă o cifră sau o condiție, ea apare devreme în deschidere, nu
ascunsă după paragrafe de încălzire. Dacă promite „fără instalator", pagina
spune concret cum. Dacă promite un calculator, e un calculator, nu un articol
cu un tabel.

Aceeași regulă ca răspunsul timpuriu din `geo.md`, văzută dinspre cititor: a
venit pentru ce-a citit în titlu. Primele propoziții trebuie să-i confirme că
n-a greșit pagina și că promisiunea se leagă de decizia lui. Deschiderea e în
`flux-articol.md`.

## 10. Procedura

Nu te opri la prima variantă dacă e etichetă sau șablon de agenție. Compară
2-3 unghiuri pornind de la decizia cititorului și de la dovezile confirmate
din brief, apoi păstrează varianta care are promisiune și precizie fără să
inventeze date.

Dacă nu poți formula un unghi concret fără să repeți aceeași etichetă,
întoarce-te la CONTRACT: ce decizie ia cititorul și ce dovezi reale ai.

## 11. Înainte / după

> **Înainte:** Centrale termice pe gaz
> **După:** Centrale pe gaz la bloc: ce rămâne după montaj

> **Înainte:** Ghid complet pompe de căldură 2026
> **După:** Pompă de căldură la casă — merită dacă ai 60 mp izolați

> **Înainte:** Tot ce trebuie să știi despre aerul condiționat
> **După:** Aer condiționat în apartament: cum eviți unitatea supradimensionată

> **Înainte:** Top 10 cele mai bune mașini de spălat
> **După:** Mașină de spălat 8 kg: trei modele alese după reparații, nu după decibeli

> **Înainte:** Servicii de contabilitate
> **După:** Contabilitate pentru PFA: ce declarații ai în primul an

> **Înainte:** Cum să alegi o saltea ortopedică
> **După:** Saltea pentru dureri de spate: fermă, nu „ortopedică"

> **Înainte:** Montaj parchet
> **După:** Parchet la bloc: ce strici dacă sari hidrozolarea

> **Înainte:** Asigurări de viață
> **După:** Asigurare de viață la 40 de ani: ce acoperă și ce nu

Transformarea contează, nu formularea exactă. Cifrele din exemple sunt formă,
nu date de publicat — dacă nu le ai confirmate, nu le pune (`grounding.md`).

## 12. Acordul și revizia pe câmpuri

Titlul, meta descrierea, excerptul și fiecare H2/H3 se recitesc ca unități
separate (snippet și outline) și apoi față de secțiunea reală și decizia
cititorului (`references/limba/revizie-contextuala.md`). Pică des acordul:
neutre la plural, numeral + substantiv, genul adjectivului. Fără majuscule la
fiecare cuvânt — regulă englezească, nu românească (`tipare-ro.md`).

Poarta de livrare din `SKILL.md` cere recitirea manuală a acordului și a
fiecărui câmp editorial aici. Scriptul nu o face.
