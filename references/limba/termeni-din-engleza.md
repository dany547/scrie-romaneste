# Termeni și expresii din engleză

Calcul apare și fără o sursă englezească în față. Regulile se aplică oricărui
gen, de la articol la legenda unei poze.

Testul: **dacă fraza se înțelege abia retradusă în engleză, o rescrii.**

## 1. Scara deciziei

Alegi prima treaptă care ține, pentru cititorul textului.

1. **Cuvântul românesc pe care cititorul îl folosește deja.** „download” → „a
   descărca”; „deadline” → „termen-limită”; „ingredients” pe o etichetă →
   „ingrediente”.
2. **Termenul englezesc, explicat o dată dacă cititorul nu-l știe.** „cache”
   („copia păstrată de browser”), „smoothie” într-un meniu, „all inclusive”
   într-o ofertă de vacanță.
3. **Ce face lucrul respectiv.** „churn” → „câți clienți pleacă într-o lună”;
   „onboarding” → „primele zile ale unui angajat nou”; „drop” la pantofi de
   alergare → „diferența de înălțime dintre călcâi și vârf”.

Niciodată un echivalent construit cuvânt cu cuvânt. La metafore și expresii
păstrezi ideea, nu imaginea. Termenul ales rămâne același în tot textul.

## 2. Familii de greșeli

Fiecare are un control legitim, care seamănă cu greșeala și **nu** se corectează.

| Familie | Greșit → firesc | Control legitim |
|---|---|---|
| Prieten fals | „Introdu acreditările” (credentials) → „Introdu utilizatorul și parola” | „Acreditarea de presă se ridică de la intrare.” |
| Termen inventat | „deținătorii de miză” (stakeholders) → „cei pe care îi afectează proiectul” | „învățare automată”: sintagmă folosită de specialiști |
| Metaforă tradusă | „Suntem împrăștiați subțire” (spread thin) → „Avem prea multe de făcut pentru câți suntem” | „A întins aluatul subțire.” |
| Expresie tradusă | „La sfârșitul zilei, contează scorul” → „Până la urmă, contează scorul” | „La sfârșitul zilei închidem casa.” (sens de oră; `check-tipare.py` o marchează oricum) |
| Cuvânt banal luat după primul sens | „Camera vine cu trepied” (comes with) → „Camera are trepied inclus”; „Primăvara e aici” (is here) → „A venit primăvara” | „Mama vine cu trenul.” |
| Posesive în lanț | „Îți poți muta mâinile tale pe ghidonul tău” → „Poți muta mâinile pe ghidon” | „Păstrează bagajul tău separat de al colegului.” |
| Gerunziu lipit | „Rochia are buzunare, făcând-o practică” → „Rochia are buzunare, deci e practică” | „Mergând spre cabană, am văzut urme de urs.” |
| Ordine englezească | „Online rezervare disponibilă” → „Poți rezerva online” | „Mare noroc am avut.” |
| „cu X oprit” (with X off) | „Cu plata făcută, primești biletul” → „După ce plătești, primești biletul” | „Doarme cu geamul deschis.” |
| Titlu / hook tradus | „Tot ce știai despre somn e greșit” → o promisiune concretă: „De ce te trezești la 3 noaptea” | „Tot ce-am gătit de sărbători, într-un singur loc” (inventar real) |

Pe genuri: într-o postare, „POV: ești luni dimineață” se spune direct („Luni, ora
7, și cafeaua s-a terminat”). În email, „Doar verificând statusul” (just checking
in) devine „Revin cu o întrebare: ați primit oferta?”. Într-o fișă de produs,
„proiectat să livreze confort” devine „talpă moale, pentru zile lungi în picioare”.
Într-o reclamă financiară, „Ia controlul banilor tăi” devine „Vezi unde se duc
banii în fiecare lună”.

## 3. Supracorecția

- Nu lăsa engleză unde există cuvânt uzual: „feedback” poate rămâne, „a
  downloada” nu.
- Împrumuturile așezate nu sunt greșeli: „weekend”, „job”, „marketing”,
  „software”, „meci”, „trend”.
- Codul, identificatorii, numele de produse și de funcții din interfață nu se
  traduc. Dacă butonul scrie „Share”, textul spune „Share”.
- Citatele și numele oficiale rămân cum sunt.
- Un termen englezesc păstrat deliberat se trece în `--allow` la `check-cuvinte.py`.

## 4. Flux

**Text lung pornit dintr-o sursă străină:**

1. Fișă de fapte în română: cine, ce, când, cifre, citate, sursa. Termenii-cheie
   se decid aici, pe scara de mai sus; o fișă tradusă mot-a-mot mută calcul în draft.
2. Scrii din fișă, cu sursa închisă.
3. La final confrunți cifrele, numele și citatele cu sursa.

**Text scurt** (postare, email, anunț) sau fără sursă: decizia pe termeni și
testul de retraducere.

**Recitirea, la orice lungime:** iei pe rând titlul, verbele, metaforele și
termenii. La fiecare întrebi „așa i-aș spune la telefon unui român care n-a văzut
sursa?”. Capcana nu e doar jargonul: cele mai multe calcuri rămase sunt verbe și
substantive obișnuite, corecte gramatical, puse unde engleza le pune.

## 5. Cititor în context proaspăt

Primește textul final, publicul, canalul și faptele în română. **Nu primește
sursa englezească**: cu ea în față, calcul pare firesc.

Nu-i cere verdict da/nu. Cere-i:

1. lista tuturor termenilor tehnici și a tuturor metaforelor din text;
2. la fiecare, ce a înțeles, în cuvinte simple;
3. marcaj unde a trebuit să retraducă în engleză ca să înțeleagă.

Fiecare semnalare se rescrie sau se justifică. O explicație greșită sau vagă a
cititorului este și ea semnalare. Fără context separat, faci tu aceeași listă și
declari auto-review.

## 6. Glosarul de proiect

Termenii pe care un proiect i-a hotărât deja se țin într-un fișier JSON:

```json
{
  "schema_version": 1,
  "termeni": [
    {
      "id": "rezervare-masa",
      "forme": ["rezervati(e|a|ei|i|ile|ilor)\\b"],
      "context": ["mas(a|ei)\\b", "restaurant\\w*"],
      "sugestie": "rezervare; „rezervație” e pentru natură"
    }
  ]
}
```

- `forme` și `context` sunt regex-uri pliate (minuscule, fără diacritice). Cel
  puțin un `context` trebuie să apară în aceeași propoziție; pentru o expresie
  neambiguă pui `fara_context: true`. `exceptii` e opțional.
- Se dă explicit: `verifica.py <fișier> --glosar glosar.json` (sau
  `check-calcuri.py`). Agentul îl caută în proiect; scriptul nu-l caută singur.
  Regulile se adaugă la registrul implicit.
- Dovada pentru un termen: text scris direct în română de oameni din domeniu, nu
  o interfață sau o pagină tradusă automat. Fără dovadă, întrebi.
- În glosar nu intră date de client.

**Limita:** glosarul prinde ce e cunoscut; procesul doar reduce calcurile noi.
