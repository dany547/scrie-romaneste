#!/usr/bin/env python3
"""Colocări și termeni suspecți de calc, de verificat — nu verdicte.

Registry static: `references/limba/calcuri.json` (lângă skill). Fiecare regulă
leagă forme pliate ale unui verb de forme pliate ale obiectului lui; scanarea
semnalizează perechi pe ACEEAȘI PROPOZIȚIE, la cel mult `--fereastra` cuvinte
distanță (implicit 10). E o fereastră pe cuvinte, nu sintaxă: scriptul NU
detectează relații de dependență, acord sau sens — perechea e suspectă de calc
și se recitește în context, atât. Un semnal nu e automat o eroare.

Al doilea tip de regulă, `termeni` (cheie opțională în registry): un cuvânt sau
o sintagmă (`forme`), semnalată doar dacă în ACEEAȘI PROPOZIȚIE apare și un
`context` (fără suprapunere cu forma) sau dacă regula declară
`"fara_context": true`; `exceptii` suprimă potrivirile cu care se suprapun.
Pentru termeni (nu și pentru colocări) se ignoră codul, URL-urile și textul
dintre ghilimele (etichete citate), iar rândurile de tabel sunt propoziții
separate. Un registry are `reguli`, `termeni` sau ambele.

Nu prinde: termenii fără regulă în `termeni`, perechile peste
graniță de propoziție (punct/semn de exclamare/întrebare/două puncte, rând gol,
început de element de listă sau heading), forma ambiguă «frâna» acoperită doar
cu marcă de infinitiv/viitor/modal în față («a frâna», «pot frâna» —
substantivul «frâna» rămâne tăcut), «încărcătura» (sarcina transportată, nu
procesul) și construcțiile legitime trecute la excepții în registry («sistem
de frânare», substantivul «încărcător»). Fals pozitive acceptate și
documentate: propoziții cu frânare fizică lângă «încărcare» («Camionul
frânează la rampa de încărcare») — de aceea sugestia e neutră, de recitit în
context, fără să prezinte un calc sau un site. Preferă tăcerea la falsuri
negative: propoziții împărțite greșit (abrevieri de tip «ex.») pot ascunde
perechi reale — limită acceptată, deterministă.

Registry-ul crește doar cu colocări verificate manual, în surse permise
(procedura: `references/limba/revizie-contextuala.md`), nu automat din corpus;
fără date de client.

Usage:
    check-calcuri.py <fisier_sau_->
    check-calcuri.py <fisier> --fereastra N    # cuvinte max între verb și obiect (implicit 10, 0-99)
    check-calcuri.py <fisier> --fereastra=N    # forma cu «=» e acceptată
    check-calcuri.py <fisier> --registry cale  # alt registry JSON (și --registry=cale)
    check-calcuri.py <fisier> --glosar cale    # reguli proprii, adăugate la registry
                                               # (același format; și --glosar=cale)

Scriptul nu caută singur glosare: se folosește doar calea dată explicit.

Argumentele necunoscute sunt refuzate cu exit 2, nu ignorate în tăcere.

Raport (ca la celelalte scripturi; `minor` = semnal de recitire, nu eroare):
    minor|colocare_de_verificat|L<linie>|<fragment>|→ <sugestie>
    minor|termen_de_verificat|L<linie>|<fragment>|→ <sugestie>
    ---
    total=N colocări de verificat | <cuvinte> cuvinte
    nota: perechea e de recitit, nu e calc confirmat; ...

Când există termeni semnalați, linia de total îi numără separat
(`total=1 colocare de verificat, 2 termeni de verificat | ...`).

O singură pereche per propoziție și per regulă (cea mai apropiată); la termeni,
prima potrivire din propoziție. Fragmentul
poate conține `|` — citește-l ca text, nu-l parsă mecanic.

Exit codes:
    0 = nimic de verificat
    1 = cel puțin o colocare sau un termen de verificat (caz normal, nu eșec)
    2 = eroare de input sau registry/glosar lipsă ori defect
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

import _comun

REGISTRY_IMPLICIT = (Path(__file__).resolve().parent.parent
                     / "references" / "limba" / "calcuri.json")
FEREASTRA_IMPLICIT = 10

# Un interval de propoziție se închide la: punctuație de final (și «:») urmată
# de spațiu/sfârșit, rând gol (graniță de paragraf), și rând nou care începe un
# element de listă sau un heading. Un rând nou simplu NU închide: textul e
# wrapped, iar propoziția continuă pe rândul următor.
_LIMITA = re.compile(
    r"[.!?…:]+[»”’)]*(?:\s|$)"
    r"|\n[ \t]*\n"
    r"|\n(?=[ \t]*(?:[-*+>#•]|\d+[.)])[ \t])")
# Doar pentru `termeni`: un rând de tabel nu împrumută contextul vecinului.
_LIMITA_TERMENI = re.compile(
    _LIMITA.pattern + r"|\n(?=[ \t]*\|)|(?<=\|)[ \t]*\n")

# Zone ignorate de `termeni`, în ordinea mascării.
_BLOC_COD = re.compile(
    r"^[ \t]*(```|~~~).*?(?:^[ \t]*\1[^\n]*$|\Z)", re.MULTILINE | re.DOTALL)
_COD_INLINE = re.compile(r"(`+)(?:(?!\n[ \t]*\n).)+?\1", re.DOTALL)
_URL = re.compile(r"(?:https?://|www\.)[^\s<>()\[\]`]+", re.IGNORECASE)
_RAND_NEGOL = r"(?!\n[ \t]*\n)"
_GHILIMELE = re.compile(
    "„(?:" + _RAND_NEGOL + "[^„”“\"])*[”“\"]"
    "|“(?:" + _RAND_NEGOL + "[^“”])*”"
    "|«(?:" + _RAND_NEGOL + "[^«»])*»"
    "|(?<!\\w)\"(?=\\S)(?:" + _RAND_NEGOL + "[^\"])*(?<=\\S)\"(?!\\w)")


def _verifica_pliata(cale, nume, cheie, valoare, regex=False):
    """Formele și pattern-urile din registry trebuie să fie deja pliate:
    minuscule, fără diacritice — pe textul pliat n-ar potrivi niciodată."""
    if _comun.pliaza(valoare) != valoare:
        raise ValueError(f"registry-ul {cale}: regula {nume}: {cheie} trebuie să fie "
                         f"pliat și cu minuscule (fără diacritice): {valoare!r}")
    if not regex and not re.fullmatch(r"[a-z]+", valoare):
        raise ValueError(f"registry-ul {cale}: regula {nume}: {cheie} trebuie să "
                         f"conțină doar litere mici: {valoare!r}")


def _context_re(stem, context):
    r"""Contextul cere infinitivul exact, nu substantive derivate din stem."""
    return re.compile(r"\b(?:" + _comun.spatii_flexibile(context)
                      + r")\s+(\b" + re.escape(stem) + r"(?:\b|r\b))")


def incarca_registry(cale):
    """Validare strictă, cu mesaje pe care le poate citi cineva la terminal.
    La ieșire, fiecare regulă are și regex-urile precompilate (cheile `_…`):
    un regex invalid iese la încărcare, nu la prima scanare."""
    try:
        with open(cale, "r", encoding="utf-8-sig") as f:
            date = json.load(f)
    except OSError as e:
        raise ValueError(f"registry-ul {cale} nu poate fi citit: {e}")
    except UnicodeDecodeError as e:
        raise ValueError(f"registry-ul {cale} nu e UTF-8 valid: {e}")
    except json.JSONDecodeError as e:
        raise ValueError(f"registry-ul {cale} nu e JSON valid: {e}")
    if not isinstance(date, dict):
        raise ValueError(f"registry-ul {cale} trebuie să fie un obiect JSON")
    versiune = date.get("schema_version")
    if isinstance(versiune, bool) or not isinstance(versiune, int) or versiune != 1:
        raise ValueError(f"registry-ul {cale}: schema_version trebuie să fie numărul 1")
    reguli = date.get("reguli", [])
    termeni = date.get("termeni", [])
    for cheie, lista in (("reguli", reguli), ("termeni", termeni)):
        if not isinstance(lista, list):
            raise ValueError(f"registry-ul {cale}: cheia «{cheie}» trebuie să fie o listă")
    if not reguli and not termeni:
        raise ValueError(f"registry-ul {cale} nu are nicio regulă "
                         "(cheia «reguli» sau «termeni»)")
    for regula in reguli:
        if not isinstance(regula, dict):
            raise ValueError(f"registry-ul {cale}: regulile trebuie să fie obiecte")
        nume = regula.get("id", "?")
        for cheie in ("id", "sugestie"):
            valoare = regula.get(cheie)
            if not isinstance(valoare, str) or not valoare.strip():
                raise ValueError(f"registry-ul {cale}: regula {nume} nu are {cheie} nevid")
        for cheie in ("verb_stem", "obiect_stem"):
            valori = regula.get(cheie)
            if (not isinstance(valori, list) or not valori
                    or not all(isinstance(v, str) and v.strip() for v in valori)):
                raise ValueError(f"registry-ul {cale}: regula {nume} "
                                 f"nu are {cheie} cu cel puțin o formă")
            for v in valori:
                _verifica_pliata(cale, nume, cheie, v)
        for cheie in ("exceptii_verb", "exceptii_obiect"):
            valori = regula.get(cheie, [])
            if not isinstance(valori, list) or not all(
                    isinstance(v, str) for v in valori):
                raise ValueError(f"registry-ul {cale}: regula {nume} are {cheie} invalid")
            for v in valori:
                _verifica_pliata(cale, nume, cheie, v, regex=True)
        contexte = regula.get("verb_contexte", [])
        if not isinstance(contexte, list):
            raise ValueError(f"registry-ul {cale}: regula {nume} are verb_contexte invalid")
        compilate = []
        for intrare in contexte:
            if not isinstance(intrare, dict):
                raise ValueError(f"registry-ul {cale}: regula {nume}: verb_contexte "
                                 "trebuie să fie obiecte cu stem + contexte")
            stem = intrare.get("stem")
            if not isinstance(stem, str) or not stem.strip():
                raise ValueError(f"registry-ul {cale}: regula {nume}: o intrare "
                                 "verb_contexte nu are stem nevid")
            _verifica_pliata(cale, nume, "verb_contexte.stem", stem)
            lista = intrare.get("contexte")
            if (not isinstance(lista, list) or not lista
                    or not all(isinstance(c, str) and c.strip() for c in lista)):
                raise ValueError(f"registry-ul {cale}: regula {nume}: stem-ul {stem!r} "
                                 "nu are contexte nevide")
            for c in lista:
                _verifica_pliata(cale, nume, "verb_contexte.contexte", c, regex=True)
            try:
                compilate.extend(_context_re(stem, c) for c in lista)
            except re.error as eroare:
                raise ValueError(f"registry-ul {cale}: regex invalid în {nume}: {eroare}")
        try:
            for e in (regula.get("exceptii_verb", [])
                      + regula.get("exceptii_obiect", [])):
                re.compile(_comun.spatii_flexibile(e))
        except re.error as eroare:
            raise ValueError(f"registry-ul {cale}: regex invalid în {nume}: {eroare}")
        regula["_verb_re"] = _stem_re(regula["verb_stem"])
        regula["_obiect_re"] = _stem_re(regula["obiect_stem"])
        regula["_exceptii_verb_re"] = _exceptii_re(regula.get("exceptii_verb", []))
        regula["_exceptii_obiect_re"] = _exceptii_re(regula.get("exceptii_obiect", []))
        regula["_verb_context_re"] = compilate
    for termen in termeni:
        _pregateste_termen(cale, termen)
    return reguli, termeni


def _compileaza_termen(cale, nume, cheie, valori):
    """Regex-uri pliate, potrivite de la început de cuvânt; fiecare separat."""
    if not isinstance(valori, list) or not all(
            isinstance(v, str) and v.strip() for v in valori):
        raise ValueError(f"registry-ul {cale}: termenul {nume} are {cheie} invalid")
    compilate = []
    for v in valori:
        _verifica_pliata(cale, nume, cheie, v, regex=True)
        try:
            re.compile(v)
            regex = re.compile(r"\b(?:" + _comun.spatii_flexibile(v) + ")")
        except re.error as eroare:
            raise ValueError(f"registry-ul {cale}: regex invalid în {nume}: {eroare}")
        if re.compile(v).match(""):
            raise ValueError(f"registry-ul {cale}: termenul {nume}: {cheie} "
                             f"se potrivește pe textul gol: {v!r}")
        compilate.append(regex)
    return compilate


def _pregateste_termen(cale, termen):
    if not isinstance(termen, dict):
        raise ValueError(f"registry-ul {cale}: termenii trebuie să fie obiecte")
    nume = termen.get("id", "?")
    for cheie in ("id", "sugestie"):
        valoare = termen.get(cheie)
        if not isinstance(valoare, str) or not valoare.strip():
            raise ValueError(f"registry-ul {cale}: termenul {nume} nu are {cheie} nevid")
    if not termen.get("forme"):
        raise ValueError(f"registry-ul {cale}: termenul {nume} "
                         "nu are forme cu cel puțin o formă")
    if ("context" in termen) == ("fara_context" in termen):
        raise ValueError(f"registry-ul {cale}: termenul {nume} cere exact una din "
                         "cheile «context» sau «fara_context»")
    if "fara_context" in termen and termen["fara_context"] is not True:
        raise ValueError(f"registry-ul {cale}: termenul {nume}: "
                         "fara_context poate fi doar true")
    if "context" in termen and not termen["context"]:
        raise ValueError(f"registry-ul {cale}: termenul {nume} are context gol")
    termen["_forme_re"] = _compileaza_termen(cale, nume, "forme", termen["forme"])
    termen["_context_re"] = (
        _compileaza_termen(cale, nume, "context", termen["context"])
        if "context" in termen else None)
    termen["_exceptii_re"] = _compileaza_termen(
        cale, nume, "exceptii", termen.get("exceptii", []))


def _stem_re(stems):
    """Formele se potrivesc ca prefix la început de cuvânt, pe textul pliat."""
    return re.compile(r"\b(?:" + "|".join(sorted(re.escape(s) for s in stems))
                      + r")\w*")


def _exceptii_re(exceptii):
    return [re.compile(_comun.spatii_flexibile(e), re.IGNORECASE) for e in exceptii]


def _spanuri(pliat, regex, exceptii):
    """Potriviri (început, sfârșit) care nu se suprapun cu nicio excepție."""
    ex_spanuri = []
    for e in exceptii:
        ex_spanuri.extend(m.span() for m in e.finditer(pliat))
    rezultat = []
    for m in regex.finditer(pliat):
        s, e = m.span()
        if any(es < e and s < ee for es, ee in ex_spanuri):
            continue
        rezultat.append((s, e))
    return rezultat


def _spanuri_contextuale(pliat, compilate, exceptii):
    """Forme care contează ca verb doar cu context în față (grupa 1)."""
    ex_spanuri = []
    for e in exceptii:
        ex_spanuri.extend(m.span() for m in e.finditer(pliat))
    rezultat = []
    for regex in compilate:
        for m in regex.finditer(pliat):
            s, e = m.start(1), m.end(1)
            if any(es < e and s < ee for es, ee in ex_spanuri):
                continue
            rezultat.append((s, e))
    return rezultat


def _intervale(pliat, limita=_LIMITA):
    """Intervale (start, end) ale propozițiilor, după granițele din `limita`."""
    margini = [0]
    for m in limita.finditer(pliat):
        margini.append(m.start())
        margini.append(m.end())
    margini.append(len(pliat))
    return list(zip(margini[0::2], margini[1::2]))


def _cuvinte_intre(pliat, span1, span2):
    stanga = min(span1[1], span2[1])
    dreapta = max(span2[0], span1[0])
    return len(re.findall(r"\w+", pliat[stanga:dreapta]))


def gaseste(text, reguli, fereastra):
    """Listă de semnale (linie, fragment, sugestie), sortate pe text.

    O singură pereche per propoziție și per regulă: cea mai apropiată, cu
    egalitate zdrobită pe poziție (determinist, indiferent de ordinea din
    registry).
    """
    text = unicodedata.normalize("NFC", text)
    pliat = _comun.pliaza(text)
    intervale = _intervale(pliat)
    semnale = []
    for regula in reguli:
        verbe = _spanuri(pliat, regula["_verb_re"],
                         regula["_exceptii_verb_re"])
        verbe += _spanuri_contextuale(pliat, regula["_verb_context_re"],
                                      regula["_exceptii_verb_re"])
        obiecte = _spanuri(pliat, regula["_obiect_re"],
                           regula["_exceptii_obiect_re"])
        alese = {}
        for vspan in verbe:
            for ospan in obiecte:
                if vspan[0] < ospan[1] and ospan[0] < vspan[1]:
                    continue  # același span, nu e pereche
                if not any(a <= vspan[0] < b and a <= ospan[0] < b
                           for a, b in intervale):
                    continue  # propoziții separate: tace
                distanta = _cuvinte_intre(pliat, vspan, ospan)
                if distanta > fereastra:
                    continue  # perechi prea depărtate: tace
                inceput = min(vspan[0], ospan[0])
                sfarsit = max(vspan[1], ospan[1])
                cheie = next(i for i, (a, b) in enumerate(intervale)
                             if a <= vspan[0] < b)
                anterioara = alese.get(cheie)
                if anterioara is None or (distanta, inceput) < (
                        anterioara[0], anterioara[1]):
                    alese[cheie] = (distanta, inceput, sfarsit, regula["sugestie"])
        for _dist, inceput, sfarsit, sugestie in alese.values():
            context_s = max(0, inceput - _comun.CONTEXT_CHARS)
            context_e = min(len(text), sfarsit + _comun.CONTEXT_CHARS)
            semnale.append({
                "offset": inceput,
                "linie": text.count("\n", 0, inceput) + 1,
                "fragment": " ".join(text[context_s:context_e].split()),
                "sugestie": sugestie,
            })
    semnale.sort(key=lambda s: s["offset"])
    return semnale


def _mascheaza(text):
    """Cod, URL-uri și citate devin \\x00, cu lungimea și rândurile păstrate.
    Nu spații: altfel cuvintele din jur s-ar lega într-o sintagmă."""
    def acopera(m):
        return re.sub(r"[^\n]", "\x00", m.group(0))
    for regex in (_BLOC_COD, _COD_INLINE, _URL, _GHILIMELE):
        text = regex.sub(acopera, text)
    return text


def gaseste_termeni(text, termeni):
    """Semnale pentru `termeni`: prima potrivire per propoziție și per regulă."""
    text = unicodedata.normalize("NFC", text)
    pliat = _comun.pliaza(text)
    # Propozițiile se taie pe textul întreg (punctul dintr-un citat contează),
    # formele și contextul se caută doar în afara zonelor mascate.
    intervale = _intervale(pliat, _LIMITA_TERMENI)
    mascat = _comun.pliaza(_mascheaza(text))
    semnale = []
    for termen in termeni:
        exceptii = [m.span() for e in termen["_exceptii_re"]
                    for m in e.finditer(mascat)]
        potriviri = sorted(m.span() for f in termen["_forme_re"]
                           for m in f.finditer(mascat))
        context = None
        if termen["_context_re"] is not None:
            context = [m.span() for c in termen["_context_re"]
                       for m in c.finditer(mascat)]
        vazute = set()
        for inceput, sfarsit in potriviri:
            if any(es < sfarsit and inceput < ee for es, ee in exceptii):
                continue
            cheie = next((i for i, (a, b) in enumerate(intervale)
                          if a <= inceput and sfarsit <= b), None)
            if cheie is None or cheie in vazute:
                continue
            a, b = intervale[cheie]
            if context is not None and not any(
                    a <= cs and ce <= b and (ce <= inceput or cs >= sfarsit)
                    for cs, ce in context):
                continue
            vazute.add(cheie)
            context_s = max(0, inceput - _comun.CONTEXT_CHARS)
            context_e = min(len(text), sfarsit + _comun.CONTEXT_CHARS)
            semnale.append({
                "offset": inceput,
                "linie": text.count("\n", 0, inceput) + 1,
                "fragment": " ".join(text[context_s:context_e].split()),
                "sugestie": termen["sugestie"],
            })
    return semnale


def incarca_toate(registry=None, glosar=None):
    """Registry-ul (implicit cel livrat) plus, opțional, un glosar adăugat."""
    reguli, termeni = incarca_registry(registry or REGISTRY_IMPLICIT)
    if glosar:
        alte_reguli, alti_termeni = incarca_registry(glosar)
        reguli, termeni = reguli + alte_reguli, termeni + alti_termeni
    return reguli, termeni


def analizeaza(text, registru, fereastra=FEREASTRA_IMPLICIT):
    """Colocări + termeni, sortate pe text, cu severitate și categorie."""
    reguli, termeni = registru
    semnale = []
    for categorie, gasite in (
            ("colocare_de_verificat", gaseste(text, reguli, fereastra)),
            ("termen_de_verificat", gaseste_termeni(text, termeni))):
        for s in gasite:
            semnale.append(dict(s, severitate="minor", categorie=categorie))
    semnale.sort(key=lambda s: s["offset"])
    return semnale


_FLAGURI = ("--fereastra", "--registry", "--glosar")


def linie_semnal(s):
    return (f"{s['severitate']}|{s['categorie']}|L{s['linie']}|{s['fragment']}"
            f"|→ {s['sugestie']}")


def _parseaza_argumente(argv):
    """Poziționale, `--flag valoare` și `--flag=valoare`; necunoscute sau fără
    valoare → ValueError (ieșire cu 2, nu tăcere)."""
    arata_help = False
    valori = dict.fromkeys(_FLAGURI)
    pozitionale = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("-h", "--help"):
            arata_help = True
        elif arg.startswith("--"):
            nume, egal, valoare = arg.partition("=")
            if nume not in _FLAGURI:
                raise ValueError(f"argument necunoscut: {arg}")
            if not egal:
                if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
                    raise ValueError(f"{nume} cere o valoare")
                valoare = argv[i + 1]
                i += 1
            if not valoare:
                raise ValueError(f"{nume} cere o valoare nevidă")
            valori[nume] = valoare
        elif arg.startswith("-") and arg != "-":
            raise ValueError(f"argument necunoscut: {arg}")
        else:
            pozitionale.append(arg)
        i += 1
    return arata_help, valori, pozitionale


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        arata_help, valori, pozitionale = _parseaza_argumente(argv)
    except ValueError as e:
        print(f"eroare: {e}", file=sys.stderr)
        return 2
    if arata_help:
        print(__doc__)
        return 0
    if len(pozitionale) != 1:
        print("eroare: cere exact un fișier (sau '-' pentru stdin)",
              file=sys.stderr)
        return 2
    sursa = pozitionale[0]
    bruta_fereastra = valori["--fereastra"]
    if bruta_fereastra is None:
        fereastra = FEREASTRA_IMPLICIT
    else:
        try:
            fereastra = int(bruta_fereastra)
        except ValueError:
            print("eroare: --fereastra cere un număr întreg", file=sys.stderr)
            return 2
        if not 0 <= fereastra <= 99:
            print("eroare: --fereastra cere un număr între 0 și 99",
                  file=sys.stderr)
            return 2
    try:
        text = _comun.citeste_intrare(sursa)
        registru = incarca_toate(valori["--registry"], valori["--glosar"])
    except (OSError, ValueError) as e:
        print(f"eroare: {e}", file=sys.stderr)
        return 2

    semnale = analizeaza(text, registru, fereastra)
    cuvinte = _comun.numara_cuvinte(unicodedata.normalize("NFC", text))
    if not semnale:
        print(f"0 colocări de verificat ({cuvinte} cuvinte)")
        return 0
    for s in semnale:
        print(linie_semnal(s))
    n_termeni = sum(s["categorie"] == "termen_de_verificat" for s in semnale)
    n_colocari = len(semnale) - n_termeni
    parti = []
    if n_colocari:
        parti.append("1 colocare de verificat" if n_colocari == 1
                     else f"{n_colocari} colocări de verificat")
    if n_termeni:
        parti.append("1 termen de verificat" if n_termeni == 1
                     else f"{n_termeni} termeni de verificat")
    print(f"---\ntotal={', '.join(parti)} | {cuvinte} cuvinte")
    subiect = ("semnalul e marcat pentru recitire, nu e calc confirmat; "
               "scriptul nu vede sensul" if n_termeni else
               "perechea e marcată pentru recitire, nu e calc confirmat; "
               "fereastra pe cuvinte nu vede sintaxa")
    print(f"nota: {subiect}. Decizia o dă revizia "
          "contextuală (references/limba/revizie-contextuala.md), nu scriptul.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
