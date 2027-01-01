"""Infrastructură comună pentru scripturile de verificare.

Nu se rulează direct. Oferă: fold de diacritice length-preserving, segmentare
pe paragrafe, motorul de scanare cu praguri (mereu / la_aglomerare /
la_densitate), deduplicare și formatarea raportului pipe-delimited.

Tiparele sunt tupluri (regex, prag) sau (regex, prag, sugestie). Sugestia,
când există, apare în raport după fragment: `...|→ sugestia`.

Pragul e de obicei un șir („mereu", „la_aglomerare", „la_densitate"), caz în
care densitatea se compară cu pragul global al rulării. Un prag numeric
(ex. `4.0`) înseamnă densitate proprie tiparului, pentru semnalele care nu se
măsoară pe aceeași scară ca restul — vezi `punctuatie_carja` din check-tipare.
"""
import importlib.util
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

PRAG_DENSITATE_IMPLICIT = 5.0  # apariții la 1000 de cuvinte
PRAG_AGLOMERARE = 3  # apariții ale aceluiași tipar în același paragraf
CONTEXT_CHARS = 40

ORDINE_SEVERITATE = {"critic": 0, "important": 1, "minor": 2, "sub_prag": 3}

# Fold length-preserving: fiecare caracter devine exact un caracter, deci
# offset-urile din textul pliat rămân valide în textul original.
FOLD = str.maketrans({
    "ă": "a", "â": "a", "î": "i", "ș": "s", "ț": "t",
    "Ă": "A", "Â": "A", "Î": "I", "Ș": "S", "Ț": "T",
    "ş": "s", "ţ": "t", "Ş": "S", "Ţ": "T",  # sedilă (legacy)
})


def pliaza(text):
    """Înlocuiește diacriticele 1:1 (lungimea se păstrează)."""
    return text.translate(FOLD).lower()


def indici_paragrafe(text):
    """Listă de (start, end) pentru fiecare paragraf, în ordine."""
    limite = []
    pozitie = 0
    for bucata in re.split(r"\n\s*\n", text):
        start = text.find(bucata, pozitie)
        if start < 0:
            start = pozitie
        limite.append((start, start + len(bucata)))
        pozitie = start + len(bucata)
    return limite


def paragraf_pentru(offset, limite):
    for i, (start, end) in enumerate(limite):
        if start <= offset <= end:
            return i
    return -1


def numara_cuvinte(text):
    return len(re.findall(r"\b[\wăâîșțĂÂÎȘȚ]+\b", text))


# Spații/taburi, sau exact o întrerupere de linie care nu începe un paragraf nou.
SPATIU_FLEXIBIL = r"(?:[ \t]+|[ \t]*\n(?!\s*\n)[ \t]*)"

# Fereastră între doi termeni, oprită la granița de paragraf. Folosită doar unde
# măsurătoarea a arătat că e nevoie: din 1189 de potriviri pe proza românească
# din repo, 7 traversau un rând gol, toate din tiparul liniuței-paranteză, care
# altfel înghite heading-ul dintre două paragrafe. Restul ferestrelor (CTX din
# check-modelisme, „pe de o parte…pe de altă parte") n-au produs niciuna.
IN_ACELASI_PARAGRAF = r"(?:(?!\n\s*\n).)"


def spatii_flexibile(tipar):
    """Spațiul literal dintr-un tipar se potrivește și peste o întrerupere de linie.

    Textul real e wrapped — la 80 de coloane în Markdown, la lățimea ferestrei
    în orice altceva. Fără asta, „în era\\ndigitală" trece nedetectat, deși „în
    era digitală" e prins: același text, semnale diferite după unde a căzut
    întâmplător tăierea de rând.

    Spațiile din interiorul claselor de caractere rămân neatinse: `[ \\t]` din
    tiparul liniuței e scris deliberat fără `\\n`, ca să nu prindă marcatorii de
    listă de la început de rând.

    Se acceptă cel mult o întrerupere de linie, și numai dacă nu urmează un rând
    gol: o sintagmă nu trece peste granița de paragraf.
    """
    rezultat = []
    in_clasa = False
    i = 0
    while i < len(tipar):
        c = tipar[i]
        if c == "\\":
            rezultat.append(tipar[i:i + 2])
            i += 2
            continue
        if c == "[":
            in_clasa = True
        elif c == "]":
            in_clasa = False
        rezultat.append(SPATIU_FLEXIBIL if (c == " " and not in_clasa) else c)
        i += 1
    return "".join(rezultat)


def _desfa(intrare):
    """(regex, prag) sau (regex, prag, sugestie) -> (regex, prag, sugestie|None)."""
    if len(intrare) == 3:
        return intrare
    tipar, prag = intrare
    return tipar, prag, None


def scaneaza(text, categorii, categorii_original=None,
             prag_densitate=PRAG_DENSITATE_IMPLICIT, arata_tot=False,
             detectoare_extra=None):
    """Rulează categoriile pe textul pliat (și, opțional, pe cel original).

    `detectoare_extra` e o listă de funcții text -> (gasituri, depasire|None),
    pentru semnale care nu se reduc la un regex cu prag de aglomerare/densitate
    (ex. proporția de linii-listă dintr-un text — vezi
    `check-tipare.detecteaza_liste_abuzate`). `gasituri` sunt dict-uri în același
    format ca restul potrivirilor; `depasire` e un tuplu (categorie, tipar, n,
    motiv) sau None.

    Returnează (raportate, depasiri, cuvinte). Fiecare potrivire raportată e un
    dict cu categorie, severitate, linie, fragment, sugestie (sau None).
    """
    text = unicodedata.normalize("NFC", text)
    pliat = pliaza(text)
    limite = indici_paragrafe(text)
    cuvinte = max(numara_cuvinte(text), 1)

    brute = []
    surse = [(categorii, pliat)]
    if categorii_original:
        surse.append((categorii_original, text))
    for tabel, tinta in surse:
        for categorie, (severitate, tipare) in tabel.items():
            for intrare in tipare:
                tipar, prag, sugestie = _desfa(intrare)
                if prag == "niciodata":
                    continue
                # DOTALL: ferestrele de tip `.{0,80}` dintre doi termeni (CTX
                # din check-modelisme, „pe de o parte…pe de altă parte") trebuie
                # să treacă și ele peste newline, din același motiv.
                for m in re.finditer(spatii_flexibile(tipar), tinta,
                                     re.IGNORECASE | re.MULTILINE | re.DOTALL):
                    start = max(0, m.start() - CONTEXT_CHARS)
                    end = min(len(text), m.end() + CONTEXT_CHARS)
                    fragment = " ".join(text[start:end].split())
                    linie = text.count("\n", 0, m.start()) + 1
                    brute.append({
                        "categorie": categorie,
                        "severitate": severitate,
                        "prag": prag,
                        "tipar": tipar,
                        "sugestie": sugestie,
                        "offset": m.start(),
                        "sfarsit": m.end(),
                        "linie": linie,
                        "fragment": fragment,
                    })

    # Filtrare pe praguri: „mereu" trece mereu; celelalte doar dacă tiparul se
    # aglomerează într-un paragraf sau depășește densitatea pe tot textul.
    pe_tipar = defaultdict(list)
    for b in brute:
        pe_tipar[b["tipar"]].append(b)

    raportate = []
    depasiri = []
    for tipar, aparitii in pe_tipar.items():
        prag = aparitii[0]["prag"]
        if prag == "mereu":
            raportate.extend(aparitii)
            continue

        # Un prag numeric e densitatea proprie a tiparului; altfel se aplică
        # pragul global al rulării (`--prag`).
        prag_efectiv = prag if isinstance(prag, (int, float)) else prag_densitate
        densitate = len(aparitii) * 1000.0 / cuvinte
        pe_paragraf = defaultdict(int)
        for a in aparitii:
            pe_paragraf[paragraf_pentru(a["offset"], limite)] += 1
        aglomerat = any(n >= PRAG_AGLOMERARE for n in pe_paragraf.values())

        # Una sau două apariții nu sunt niciodată un tipar — indiferent cât de
        # scurt e textul. Fără regula asta, un text de 100 de cuvinte depășește
        # orice densitate la prima potrivire.
        destule = len(aparitii) >= PRAG_AGLOMERARE

        if destule and (densitate >= prag_efectiv or aglomerat):
            raportate.extend(aparitii)
            motiv = "aglomerare" if aglomerat else f"densitate={densitate:.1f}"
            depasiri.append((aparitii[0]["categorie"], aparitii[0]["tipar"],
                             len(aparitii), motiv))
        elif arata_tot:
            for a in aparitii:
                a["severitate"] = "sub_prag"
            raportate.extend(aparitii)

    for detector in detectoare_extra or []:
        gasituri, depasire = detector(text)
        if gasituri:
            raportate.extend(gasituri)
        if depasire:
            depasiri.append(depasire)

    raportate.sort(key=lambda b: b["offset"])
    return dedupleaza(raportate), depasiri, cuvinte


def dedupleaza(raportate):
    """Două tipare din aceeași categorie care prind același fragment se
    raportează o singură dată."""
    pastrate = []
    ultim_sfarsit = {}
    for r in raportate:
        cat = r["categorie"]
        if r["offset"] < ultim_sfarsit.get(cat, -1):
            continue
        ultim_sfarsit[cat] = r["sfarsit"]
        pastrate.append(r)
    return pastrate


def linie_raport(r):
    baza = f"{r['severitate']}|{r['categorie']}|L{r['linie']}|{r['fragment']}"
    if r.get("sugestie"):
        baza += f"|→ {r['sugestie']}"
    return baza


def tipareste_raport(raportate, depasiri, cuvinte, eticheta):
    """Raportul standard: potriviri sortate pe severitate + agregate + praguri.

    Returnează exit code-ul (0 curat, 1 potriviri grave sau praguri depășite).
    """
    if not raportate:
        print(f"0 tipare {eticheta} gasite ({cuvinte} cuvinte)")
        return 0

    raportate.sort(key=lambda b: (ORDINE_SEVERITATE[b["severitate"]], b["offset"]))
    for r in raportate:
        print(linie_raport(r))

    agregate = defaultdict(int)
    for r in raportate:
        agregate[r["severitate"]] += 1
    rezumat = ", ".join(f"{s}={n}" for s, n in
                        sorted(agregate.items(), key=lambda x: ORDINE_SEVERITATE[x[0]]))
    densitate = len(raportate) * 1000.0 / max(cuvinte, 1)
    print(f"---\ntotal={len(raportate)} ({rezumat}) | "
          f"{cuvinte} cuvinte | densitate={densitate:.1f}/1000cuv")
    if depasiri:
        pe_categorie = defaultdict(lambda: [0, set()])
        for categorie, _tipar, n, motiv in depasiri:
            pe_categorie[categorie][0] += n
            pe_categorie[categorie][1].add(motiv.split("=")[0])
        for categorie, (n, motive) in sorted(pe_categorie.items()):
            print(f"prag_depasit|{categorie}|{n} aparitii|{','.join(sorted(motive))}")

    grav = any(r["severitate"] in ("critic", "important") for r in raportate)
    return 1 if (grav or depasiri) else 0


def citeste_intrare(sursa):
    """Citește fișierul sau stdin ('-').

    Stdin se decodează strict din bytes (determinist, indiferent de locale);
    fișierul acceptă BOM UTF-8 (utf-8-sig, nu mai păcălește `lipsă H1`).
    Aruncă OSError la eșec, inclusiv la intrare non-UTF-8 (→ exit 2).
    """
    try:
        if sursa == "-":
            return sys.stdin.buffer.read().decode("utf-8")
        with open(sursa, "r", encoding="utf-8-sig") as f:
            return f.read()
    except UnicodeDecodeError as e:
        raise OSError(f"intrarea nu e UTF-8 valid ({sursa}): {e}") from e


def parseaza_argumente(argv, flaguri_simple=(), flaguri_cu_valoare=()):
    """Parsează argv după flagurile simple și cele cu valoare.

    Întoarce (sursa, flaguri_simple_gasite, valori, eroare|None). Sursa e
    primul argument pozițional (inclusiv „-"), indiferent de ordine; opțiunile
    necunoscute, cele cu valoare lipsă și argumentele poziționale în plus dau
    eroare. Nu tipărește nimic — apelantul formatează mesajul și exit 2.
    """
    simple = set(flaguri_simple)
    cu_valoare = set(flaguri_cu_valoare)
    simple_gasite = set()
    valori = {}
    sursa = None
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in simple:
            simple_gasite.add(arg)
            i += 1
        elif arg in cu_valoare:
            urmator = argv[i + 1] if i + 1 < len(argv) else None
            if (urmator is None or urmator in simple or urmator in cu_valoare
                    or urmator.startswith("--")):
                return sursa, simple_gasite, valori, f"optiunea {arg} cere o valoare"
            valori[arg] = urmator
            i += 2
        elif arg != "-" and arg.startswith("-"):
            return sursa, simple_gasite, valori, f"optiune necunoscuta: {arg}"
        else:
            if sursa is not None:
                return sursa, simple_gasite, valori, f"prea multe argumente: {arg}"
            sursa = arg
            i += 1
    return sursa, simple_gasite, valori, None


def ruleaza_cli(doc, argv, categorii, categorii_original, calculeaza_scor,
                scor_maxim, eticheta, nota_scor=None, detectoare_extra=None):
    """main() comun pentru scripturile bazate pe categorii de tipare."""
    if not argv or argv[0] in ("-h", "--help"):
        print(doc)
        return 0

    sursa, simple, valori, eroare = parseaza_argumente(
        argv, {"--tot", "--scor"}, {"--prag"})
    if eroare:
        print(f"eroare: {eroare}", file=sys.stderr)
        return 2
    if sursa is None:
        print("eroare: lipsește fișierul de verificat", file=sys.stderr)
        return 2
    prag = PRAG_DENSITATE_IMPLICIT
    if "--prag" in valori:
        try:
            prag = float(valori["--prag"])
        except ValueError:
            print("eroare: --prag cere un număr", file=sys.stderr)
            return 2
    arata_tot = "--tot" in simple
    doar_scor = "--scor" in simple

    try:
        text = citeste_intrare(sursa)
    except (OSError, UnicodeDecodeError) as e:
        print(f"eroare: {e}", file=sys.stderr)
        return 2

    raportate, depasiri, cuvinte = scaneaza(
        text, categorii, categorii_original, prag, arata_tot, detectoare_extra)
    semnale, scor = calculeaza_scor(raportate, depasiri)

    if doar_scor:
        detaliu = ", ".join(f"{n}={p}" for n, p in semnale) or "niciun semnal"
        print(f"scor_automat={scor}/{scor_maxim} ({detaliu})")
        if nota_scor:
            print(nota_scor)
        return 1 if scor else 0

    return tipareste_raport(raportate, depasiri, cuvinte, eticheta)


def incarca_script(nume):
    """Importă un script frate după numele fișierului (au cratime în nume)."""
    cale = Path(__file__).resolve().parent / f"{nume}.py"
    spec = importlib.util.spec_from_file_location(nume.replace("-", "_"), cale)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul
