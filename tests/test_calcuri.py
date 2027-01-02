#!/usr/bin/env python3
"""Teste pentru check-calcuri.py — colocări de recitit, nu verdicte.

Fixează contractul public: liniile `minor|colocare_de_verificat|L<linie>|...`,
exit 0 (nimic) / 1 (cel puțin o pereche de recitit — caz normal) / 2 (eroare de
input sau registry lipsă/defect), aceeași propoziție, fereastră pe cuvinte,
insensibilitate la diacritice și majuscule, excepțiile legitime din registry.
Semnalul nu are scor și nu e eroare; `verifica.py` îl arată în `== calcuri`.
Fixează și al doilea tip de regulă (`termeni`), `--glosar` și integrarea.

Rulează: python3 -m unittest discover -s tests -p test_calcuri.py -v
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RADACINA = Path(__file__).resolve().parent.parent
SCRIPTS = RADACINA / "scripts"
REGISTRY = RADACINA / "references" / "limba" / "calcuri.json"
sys.path.insert(0, str(SCRIPTS))
import _comun  # noqa: E402

PERECHE = "Scripturile externe frânează încărcarea paginii.\n"


def ruleaza(*argumente, text=None, octeti=None):
    comanda = [sys.executable, str(SCRIPTS / "check-calcuri.py"), *argumente]
    if octeti is not None:
        r = subprocess.run(comanda, input=octeti, capture_output=True)
        return (r.returncode, r.stdout.decode("utf-8", "replace"),
                r.stderr.decode("utf-8", "replace"))
    r = subprocess.run(comanda, input=text, capture_output=True,
                       text=True, encoding="utf-8")
    if "Traceback" in r.stderr:
        raise AssertionError(
            f"check-calcuri.py {list(argumente)}: traceback pe stderr:\n{r.stderr}")
    return r.returncode, r.stdout, r.stderr


class TestCalcuri(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _fisier(self, text, nume="t.md"):
        cale = Path(self.tmp.name) / nume
        cale.write_text(text, encoding="utf-8")
        return str(cale)

    # --- formatul raportului (contract public) -------------------------

    def test_pereche_verb_obiect_e_semnalata(self):
        cod, iesire, _ = ruleaza("-", text=PERECHE)
        self.assertEqual(cod, 1)
        linii = iesire.splitlines()
        self.assertEqual(len(linii), 4)
        self.assertTrue(linii[0].startswith("minor|colocare_de_verificat|L1|"))
        self.assertIn("Scripturile externe frânează încărcarea paginii.", linii[0])
        self.assertIn("|→ ", linii[0])
        self.assertEqual(linii[1], "---")
        self.assertEqual(linii[2], "total=1 colocare de verificat | 5 cuvinte")
        self.assertTrue(linii[3].startswith("nota: "))
        self.assertIn("nu e calc confirmat", linii[3])
        self.assertIn("revizia contextuală", linii[3])

    def test_plural_la_mai_multe_perechi(self):
        text = ("Aici frânează încărcarea paginii.\n"
                "Acolo frânează încărcarea fișierelor.\n")
        cod, iesire, _ = ruleaza("-", text=text)
        self.assertEqual(cod, 1)
        linii = [l for l in iesire.splitlines() if l.startswith("minor|")]
        self.assertEqual(len(linii), 2)
        self.assertIn("|L1|", linii[0])
        self.assertIn("|L2|", linii[1])
        self.assertIn("total=2 colocări de verificat", iesire)

    def test_un_semnal_pe_propozitie_si_per_regula(self):
        cod, iesire, _ = ruleaza(
            "-", text="Frânează și frânează încărcarea paginii.\n")
        self.assertEqual(cod, 1)
        self.assertEqual(
            len([l for l in iesire.splitlines() if l.startswith("minor|")]), 1)

    # --- diacritice, majuscule, forme flexionare -----------------------

    def test_fara_diacritice_si_cu_sedila_e_prins(self):
        cod, iesire, _ = ruleaza(
            "-", text="Scripturile şterse franeaza incarcarea paginii.\n")
        self.assertEqual(cod, 1)
        self.assertIn("minor|colocare_de_verificat|L1|", iesire)

    def test_majuscule_nu_conteaza(self):
        cod, iesire, _ = ruleaza("-", text="FRÂNEAZĂ ÎNCĂRCAREA.\n")
        self.assertEqual(cod, 1, iesire)

    def test_forme_flexionare_prinse(self):
        for text in ("Scripturile frânează vizibil încărcarea paginii.\n",
                     "A frânat încărcarea paginii.\n",
                     "Încărcarea paginii o frânează scripturile.\n"):
            cod, iesire, _ = ruleaza("-", text=text)
            self.assertEqual(cod, 1, text)

    # --- propoziții, ferestre, termeni izolați -------------------------

    def test_termenii_izolati_tac(self):
        for text in ("Scripturile frânează rularea paginii.\n",
                     "Încărcarea durează mai puțin.\n"):
            cod, iesire, _ = ruleaza("-", text=text)
            self.assertEqual(cod, 0, f"{text!r}\n{iesire}")
            self.assertIn("0 colocări de verificat", iesire)

    def test_propozitii_separate_tac(self):
        text = "Site-ul frânează vizitatorii. Încărcarea durează mult.\n"
        cod, iesire, _ = ruleaza("-", text=text)
        self.assertEqual(cod, 0, iesire)

    def test_paragrafe_separate_tac(self):
        text = "Scripturile frânează tot.\n\nÎncărcarea crește la galerie.\n"
        cod, iesire, _ = ruleaza("-", text=text)
        self.assertEqual(cod, 0, iesire)

    def test_element_de_lista_inchide_propozitia(self):
        text = "- Scripturile frânează tot\n- încărcarea crește la galerie\n"
        cod, iesire, _ = ruleaza("-", text=text)
        self.assertEqual(cod, 0, iesire)

    def test_randul_impartit_ramane_acelasi_propozitie(self):
        text = "Scripturile externe\nfrânează încărcarea paginii.\n"
        cod, iesire, _ = ruleaza("-", text=text)
        self.assertEqual(cod, 1, iesire)
        self.assertIn("|L2|", iesire)

    def test_fereastra_implicita_limiteaza_perechile(self):
        umplutura = " ".join(f"w{i}" for i in range(10))
        cod, _, _ = ruleaza("-", text=f"Frânează {umplutura} încărcarea.\n")
        self.assertEqual(cod, 1)  # exact 10 cuvinte între: încă în fereastră
        umplutura = " ".join(f"w{i}" for i in range(11))
        cod, _, _ = ruleaza("-", text=f"Frânează {umplutura} încărcarea.\n")
        self.assertEqual(cod, 0)  # 11: în afara ferestrei implicite

    def test_fereastra_personalizata(self):
        umplutura = " ".join(f"w{i}" for i in range(11))
        text = f"Frânează {umplutura} încărcarea.\n"
        cod, _, _ = ruleaza("-", text=text)
        self.assertEqual(cod, 0)
        cod, iesire, _ = ruleaza("-", "--fereastra", "11", text=text)
        self.assertEqual(cod, 1, iesire)

    # --- excepții de sintaxă (registry) --------------------------------

    def test_sistem_de_franare_ramine_tacut(self):
        text = "Sistemul de frânare suportă încărcarea maximă a remorcii.\n"
        cod, iesire, _ = ruleaza("-", text=text)
        self.assertEqual(cod, 0, iesire)

    def test_exceptia_merge_si_pe_rand_impartit(self):
        text = "Sistemul de\nfrânare suportă încărcarea maximă.\n"
        cod, iesire, _ = ruleaza("-", text=text)
        self.assertEqual(cod, 0, iesire)

    def test_incarcatorul_e_obiect_exclus(self):
        cod, iesire, _ = ruleaza("-", text="Încărcătorul frontal frânează în curte.\n")
        self.assertEqual(cod, 0, iesire)

    def test_frana_substantivul_nu_e_marcat(self):
        """Forma ambiguă «frâna» e acoperită doar cu marcă contextuală:
        substantivul și imperfectul fără marcă rămân intenționat în tăcere."""
        for text in ("Frâna mașinii se blochează la încărcarea maximă.\n",
                     "Șoferul frâna greu la coborâre, iar încărcarea aluneca.\n"):
            cod, iesire, _ = ruleaza("-", text=text)
            self.assertEqual(cod, 0, f"{text!r}\n{iesire}")

    def test_substantivele_derivate_nu_sunt_forme_de_infinitiv(self):
        for forma in ("frânarea", "frânare", "frânări"):
            text = f"Nu trebuie {forma} încărcării la rampă.\n"
            cod, iesire, _ = ruleaza("-", text=text)
            self.assertEqual(cod, 0, f"{text!r}\n{iesire}")

    def test_infinitivul_si_viitorul_cu_marca_e_prins(self):
        """«Pot frâna încărcarea» era neacoperit: forma ambiguă «frâna» contează
        ca verb doar cu marcă de infinitiv/viitor/modal imediat în față."""
        for text in ("Pot frâna încărcarea paginii.\n",
                     "A frâna încărcarea durează.\n",
                     "Va frâna încărcarea, garantat.\n",
                     "Trebuie să frâna încărcarea Operatorul.\n",
                     "Ar trebui să frâna încărcarea cineva.\n"):
            cod, iesire, _ = ruleaza("-", text=text)
            self.assertEqual(cod, 1, f"{text!r}\n{iesire}")

    def test_marca_contextuala_cere_inceput_de_cuvant(self):
        """Strictețe: «a»-ul din interiorul unui cuvânt («camera») nu e marcă
        de infinitiv — fără ancora de cuvânt, «Camera frâna» ar fi fals pozitiv."""
        cod, iesire, _ = ruleaza(
            "-", text="Camera frâna la fiecare mișcare, iar încărcarea creștea.\n")
        self.assertEqual(cod, 0, iesire)

    def test_incarcatura_e_exclusa(self):
        """«încărcătură» e sarcina transportată, nu procesul — nu e obiectul căutat."""
        for text in ("Camionul frânează brusc cu încărcătura completă.\n",
                     "Frânează cu încărcături grele pe rampă.\n"):
            cod, iesire, _ = ruleaza("-", text=text)
            self.assertEqual(cod, 0, f"{text!r}\n{iesire}")

    def test_context_logistic_primeste_mesaj_neutru(self):
        """Fals pozitiv documentat: frânare fizică lângă «încărcare» se
        marchează, dar cu mesaj neutru — fără calc sau site prezise."""
        cod, iesire, _ = ruleaza(
            "-", text="Camionul frânează la rampa de încărcare.\n")
        self.assertEqual(cod, 1)
        linie = next(l for l in iesire.splitlines() if l.startswith("minor|"))
        mic = linie.lower()
        for cuvant in ("site", "pagin", "slows down"):
            self.assertNotIn(cuvant, mic, linie)
        self.assertIn("de recitit în context", linie)
        self.assertIn("nu e verdict", linie)
        self.assertIn("nota: ", iesire)

    # --- flaguri și erori ----------------------------------------------

    def test_fisierul_e_acceptat(self):
        cod, iesire, _ = ruleaza(self._fisier(PERECHE))
        self.assertEqual(cod, 1)
        self.assertIn("minor|colocare_de_verificat|L1|", iesire)

    def test_stdin_si_fisier_dau_acelasi_raport(self):
        cod_f, iesire_f, _ = ruleaza(self._fisier(PERECHE))
        cod_s, iesire_s, _ = ruleaza("-", text=PERECHE)
        self.assertEqual((cod_f, iesire_f), (cod_s, iesire_s))

    def test_iesire_deterministica(self):
        rulari = [ruleaza("-", text=PERECHE) for _ in range(3)]
        self.assertEqual(len(set(rulari)), 1)

    def test_help_si_fisier_lipsa(self):
        cod, iesire, _ = ruleaza("--help")
        self.assertEqual(cod, 0)
        self.assertIn("Usage", iesire)
        cod, _, _ = ruleaza("/nu/exista.md")
        self.assertEqual(cod, 2)

    def test_flag_fara_valoare_si_fereastra_invalida(self):
        for argumente in (("--fereastra",), ("--fereastra", "abc"),
                          ("--fereastra", "-1"), ("--fereastra", "100")):
            cod, iesire, eroare = ruleaza("-", *argumente, text=PERECHE)
            self.assertEqual(cod, 2, argumente)
            self.assertIn("eroare:", eroare)

    def test_forma_cu_egale_e_suportata(self):
        """--fereastra=0 nu se ignoră în tăcere: fereastra 0 cere adjacenie."""
        cod, _, _ = ruleaza("-", "--fereastra=0", text="Frânează w1 încărcarea.\n")
        self.assertEqual(cod, 0)
        cod, iesire, _ = ruleaza("-", "--fereastra=1",
                                 text="Frânează w1 încărcarea.\n")
        self.assertEqual(cod, 1, iesire)
        cod, _, _ = ruleaza("-", "--fereastra=0",
                            text="Frânează încărcarea paginii.\n")
        self.assertEqual(cod, 1)  # adiacente: în fereastră și la 0
        for argumente in (("--fereastra=abc",), ("--fereastra=",),
                          ("--fereastra=-1",), ("--fereastra=100",)):
            cod, _, eroare = ruleaza("-", *argumente, text=PERECHE)
            self.assertEqual(cod, 2, argumente)
            self.assertIn("eroare:", eroare)

    def test_forma_cu_egale_la_registry(self):
        cale = self._registry({
            "schema_version": 1,
            "reguli": [{"id": "test", "verb_stem": ["xxxx"],
                        "obiect_stem": ["yyyy"], "sugestie": "recitește"}],
        }, "egal.json")
        cod, iesire, _ = ruleaza("-", f"--registry={cale}",
                                 text="Aici xxxx yyyy stă prost.\n")
        self.assertEqual(cod, 1, iesire)
        self.assertIn("|→ recitește", iesire)

    def test_argumente_necunoscute_sunt_refuzate(self):
        for argumente in (("--necunoscut",), ("--necunoscut=1",), ("-x",),
                          ("--sugestii",), (PERECHE, "--necunoscut")):
            cod, _, eroare = ruleaza("-", *argumente, text=PERECHE)
            self.assertEqual(cod, 2, argumente)
            self.assertIn("necunoscut", eroare)

    def test_doua_pozitionale_e_exit_2(self):
        cod, _, eroare = ruleaza("a.md", "b.md")
        self.assertEqual(cod, 2)
        self.assertIn("exact un fișier", eroare)

    def test_input_non_utf8_e_exit_2_fara_traceback(self):
        cod, iesire, eroare = ruleaza("-", octeti=b"\xff\xfe\n")
        self.assertEqual(cod, 2)
        self.assertIn("eroare:", eroare)

    def test_registry_lipsa_e_exit_2(self):
        cod, _, eroare = ruleaza("-", "--registry", "/nu/exista.json",
                                 text=PERECHE)
        self.assertEqual(cod, 2)
        self.assertIn("eroare: registry-ul", eroare)
        self.assertIn("/nu/exista.json", eroare)

    # --- registry defecte (date statice, validate strict) ---------------

    def _registry(self, date, nume, brut=None):
        cale = Path(self.tmp.name) / nume
        if brut is not None:
            cale.write_bytes(brut)
        else:
            cale.write_text(json.dumps(date, ensure_ascii=False),
                            encoding="utf-8")
        return str(cale)

    def test_registry_json_rupt_e_exit_2(self):
        cale = Path(self.tmp.name) / "rupt.json"
        cale.write_text('{"reguli": [', encoding="utf-8")
        cod, _, eroare = ruleaza("-", "--registry", str(cale), text=PERECHE)
        self.assertEqual(cod, 2)
        self.assertIn("nu e JSON valid", eroare)

    def test_registry_non_utf8_e_exit_2(self):
        cale = self._registry(None, "non-utf8.json", brut=b"\xff\xfe")
        cod, _, eroare = ruleaza("-", "--registry", cale, text=PERECHE)
        self.assertEqual(cod, 2)
        self.assertIn("nu e UTF-8 valid", eroare)

    def test_registry_fara_reguli_e_exit_2(self):
        for date in ({}, {"schema_version": 1}, {"schema_version": 1, "reguli": []},
                     {"schema_version": 2, "reguli": [{"id": "x"}]}):
            cale = self._registry(date, "fara-reguli.json")
            cod, _, eroare = ruleaza("-", "--registry", cale, text=PERECHE)
            self.assertEqual(cod, 2, date)
            self.assertIn("eroare: registry-ul", eroare)

    def test_registry_cu_regula_invalida_e_exit_2(self):
        baza = {"schema_version": 1}
        reguli = (
            {"id": "x", "verb_stem": [], "obiect_stem": ["y"], "sugestie": "s"},
            {"id": "x", "verb_stem": ["x"], "obiect_stem": ["y"]},
            {"id": "x", "verb_stem": ["x"], "obiect_stem": ["y"], "sugestie": "s",
             "exceptii_verb": "("},
        )
        for regula in reguli:
            cale = self._registry(dict(baza, reguli=[regula]), "regula-rau.json")
            cod, _, eroare = ruleaza("-", "--registry", cale, text=PERECHE)
            self.assertEqual(cod, 2, regula)
            self.assertIn("eroare: registry-ul", eroare)

    def test_schema_version_boolean_e_respins(self):
        """True == 1 în Python: validarea trebuie să ceară număr, nu bool."""
        for versiune in (True, False, "1", 1.0, 2):
            date = {"schema_version": versiune,
                    "reguli": [{"id": "x", "verb_stem": ["x"],
                                "obiect_stem": ["y"], "sugestie": "s"}]}
            cale = self._registry(date, "versiune-rau.json")
            cod, _, eroare = ruleaza("-", "--registry", cale, text=PERECHE)
            self.assertEqual(cod, 2, versiune)
            self.assertIn("schema_version", eroare)

    def test_forme_nefoldite_sunt_respinse(self):
        """Formele cu majuscule sau diacritice n-ar potrivi niciodată pe textul
        pliat — validarea le refuză explicit, nu le lasă să tacă."""
        baza = {"schema_version": 1, "reguli": [{
            "id": "x", "verb_stem": ["x"], "obiect_stem": ["y"],
            "sugestie": "s"}]}
        modificari = (
            ("verb_stem", ["Franeaz"]),
            ("verb_stem", ["frâneaz"]),
            ("obiect_stem", ["Încarc"]),
            ("exceptii_obiect", ["Incarcator"]),
            ("exceptii_obiect", ["încărcător"]),
            ("exceptii_verb", ["sistem de Frânare"]),
        )
        for cheie, valoare in modificari:
            regula = dict(baza["reguli"][0])
            regula[cheie] = valoare
            cale = self._registry(dict(baza, reguli=[regula]), "nefoldit.json")
            cod, _, eroare = ruleaza("-", "--registry", cale, text=PERECHE)
            self.assertEqual(cod, 2, (cheie, valoare))
            self.assertIn("pliat și cu minuscule", eroare)

    def test_verb_contexte_invalid_e_respins(self):
        baza = {"schema_version": 1, "reguli": [{
            "id": "x", "verb_stem": ["x"], "obiect_stem": ["y"],
            "sugestie": "s", "verb_contexte": [{"stem": "x",
                                               "contexte": ["a"]}]}]}
        cale = self._registry(baza, "context-bun.json")
        cod, _, _ = ruleaza("-", "--registry", cale, text="a xxxx yyyy.\n")
        self.assertEqual(cod, 1)  # forma contextuală validă funcționează
        for context in ([{"stem": "Frâna", "contexte": ["a"]}],
                        [{"stem": "frana", "contexte": []}],
                        [{"stem": "frana"}],
                        "nu-e-obiect"):
            regula = dict(baza["reguli"][0])
            regula["verb_contexte"] = context
            cale = self._registry(dict(baza, reguli=[regula]), "context-rau.json")
            cod, _, eroare = ruleaza("-", "--registry", cale, text=PERECHE)
            self.assertEqual(cod, 2, context)
            self.assertIn("eroare: registry-ul", eroare)

    def test_registry_personalizat_functioneaza(self):
        cale = self._registry({
            "schema_version": 1,
            "reguli": [{"id": "test", "verb_stem": ["xxxx"],
                        "obiect_stem": ["yyyy"], "sugestie": "recitește perechea"}],
        }, "personalizat.json")
        cod, iesire, _ = ruleaza("-", "--registry", cale,
                                 text="Aici xxxx yyyy stă prost.\n")
        self.assertEqual(cod, 1)
        self.assertIn("minor|colocare_de_verificat|L1|", iesire)
        self.assertIn("|→ recitește perechea", iesire)

    # --- registry-ul livrat: forme care nu trebuie să field false positive --

    def test_registry_livrat_acopera_familia_si_controlul(self):
        """Perechea suspectă se marchează; construcțiile legitime din ghid tac."""
        for text, asteptat in (
                ("Elementele animate încetinesc încărcarea paginii.\n", 0),
                ("Bannerele animate frânează încărcarea paginii de pornire.\n", 1),
                ("Sistemul de frânare al remorcii suportă sarcina maximă.\n", 0)):
            cod, iesire, _ = ruleaza("-", text=text)
            self.assertEqual(cod, asteptat, f"{text!r}\n{iesire}")

    def test_registry_livrat_are_schema_corecta(self):
        date = json.loads(REGISTRY.read_text(encoding="utf-8"))
        self.assertEqual(date["schema_version"], 1)
        self.assertNotIsInstance(date["schema_version"], bool)
        self.assertEqual(date["status"], "draft_nevalidat_uman")
        reguli = date["reguli"]
        self.assertGreaterEqual(len(reguli), 9)
        per_id = {r["id"]: r for r in reguli}
        self.assertEqual(len(per_id), len(reguli), "id-uri duplicate în calcuri.json")
        for regula in reguli:
            self.assertTrue(regula["verb_stem"], regula["id"])
            self.assertTrue(regula["obiect_stem"], regula["id"])
            sugestie = regula["sugestie"]
            self.assertIn("de recitit în context", sugestie, regula["id"])
            self.assertIn("nu e verdict", sugestie, regula["id"])
        frana = per_id["frana-incarcare"]
        self.assertIn("franeaz", frana["verb_stem"])
        self.assertIn("incarc", frana["obiect_stem"])
        # mesaj neutru: fără calc sau site prezise pe frânare/încărcare
        for cuvant in ("site", "pagin", "slows down", "încetinește"):
            self.assertNotIn(cuvant, frana["sugestie"])
        self.assertIn("incarcatur\\w*", frana["exceptii_obiect"])
        contextuale = {i["stem"]: i["contexte"]
                       for i in frana.get("verb_contexte", [])}
        self.assertIn("frana", contextuale)
        self.assertTrue(contextuale["frana"])

    def test_reguli_noi_verbe_prind_calcurile_si_tac_pe_controale(self):
        """Noile colocări verb–obiect semnalează calcurile uzuale și tac pe uzul firesc."""
        suspecte = (
            "Am făcut o decizie rapidă ieri.\n",
            "Fac o decizie grea chiar acum.\n",
            "Tu faci o decizie pripită.\n",
            "Automatizarea salvează timp echipei în fiecare zi.\n",
            "Am cheltuit douăzeci de minute pe raport.\n",
            "Plătește atenție la detalii.\n",
            "Agenția rulează o campanie nouă pe Meta.\n",
            "Echipa a lovit obiectivul trimestrial.\n",
            "Produsul livrează valoare imediată.\n",
            "Articolele construiesc încredere pe termen lung.\n",
        )
        for text in suspecte:
            cod, iesire, _ = ruleaza("-", text=text)
            self.assertEqual(cod, 1, f"trebuia semnalat:\n{text}{iesire}")
            self.assertIn("minor|colocare_de_verificat|L1|", iesire)

        controale = (
            "Am luat o decizie rapidă ieri.\n",
            "Salvează fișierul înainte să închizi fereastra.\n",
            "Automatizarea economisește timp echipei.\n",
            "Am cheltuit două sute de lei pe materiale.\n",
            "Cheltuiala cu timpul de așteptare a scăzut.\n",
            "Plătește factura până vineri.\n",
            "Scriptul rulează testele în treizeci de secunde.\n",
            "Echipa a atins obiectivul trimestrial.\n",
            "Curierul livrează coletul cu valoare ramburs.\n",
            "Livrăm materiale ca să valorificăm stocul.\n",
            "Echipa câștigă încrederea clienților prin dovezi.\n",
            "Au construit un produs incredibil.\n",
            "Facultatea a anunțat ieri o decizie importantă.\n",
            "Am primit factura înainte de decizia finală.\n",
        )
        for text in controale:
            cod, iesire, _ = ruleaza("-", text=text)
            self.assertEqual(cod, 0, f"fals pozitiv pe control:\n{text}{iesire}")


# --- termeni ----------------------------------------------------------------

# id -> (propoziții semnalate, propoziții legitime care tac)
CAZURI_TERMENI = {
    "acreditari": (
        ["Acreditările contului de administrator au fost trimise pe e-mail.",
         "Nu păstra credențialele de autentificare în fișier.",
         "Introdu acreditările.",
         "Trimite acreditările de cont.",
         "Automatizarea ține acreditările într-un fișier separat."],
        ["Acreditările spitalului acoperă și secția de chirurgie, cu cont separat.",
         "Jurnaliștii primesc acreditările după ce își fac cont.",
         "Acreditările de presă se ridică pe baza unui cont.",
         "Acreditarea contului durează o zi.",
         "Comisia ține cont de acreditările ISO ale furnizorului.",
         "Legea introduce acreditările obligatorii."]),
    "analitice": (
        ["Analiticele aplicației arată o scădere.",
         "Am oprit temporar: dezactivăm analitice pe site."],
        ["Analiticele capacități ale utilizatorilor sunt testate.",
         "Cookie-urile analitice de pe site pot fi refuzate.",
         "Analiticele contabile se închid lunar pentru fiecare utilizator."]),
    "instantanee": (
        ["Instantaneele serverului se șterg după o lună.",
         "Înainte de actualizare facem instantanee la fiecare fișier."],
        ["Fotograful expune instantaneele din arhivă lângă un server vechi.",
         "Serverul răspunde instantaneu.",
         "Facem plăți instantanee de pe server.",
         "Instantaneele de la nuntă au ieșit bine."]),
    "retinere-zero": (
        ["Furnizorul promite reținere zero pentru date."],
        ["Există reținere zero la sursă pentru aceste date.",
         "Contabilul a trecut o reținere zero în stat."]),
    "spatiu-inchis": (
        ["Scriptul rulează într-un spațiu închis din browser."],
        ["Fumatul în spații închise este interzis.",
         "Codul muncii cere aerisirea fiecărui spațiu închis."]),
    "suprafata-livrare": (
        ["Am mărit suprafața de livrare a aplicației.",
         "Pagina de start devine suprafața de livrare."],
        ["Suprafața de livrare a curierului acoperă tot codul poștal.",
         "Suprafața de livrare are 40 de metri pătrați și o aplicație de acces."]),
    "construit-live": (
        ["Un exploit construit live, în fața sălii."],
        ["Orașul a fost construit pe viu, fără planuri.",
         "Concertul a fost construit live."]),
    "imprastiat-subtire": (
        ["Bugetul este împrăștiat subțire pe zece canale.",
         "Suntem împrăștiați subțire.",
         "Greșelile sunt împrăștiate subțire prin zeci de rapoarte."],
        ["Untul se împrăștie subțire pe pâine.",
         "Semințele se împrăștie subțire pe brazdă.",
         "Împrăștie subțire crema pe blat."]),
    "in-afara-cutiei": (
        ["Ne cer să gândim în afara cutiei."],
        ["Cablul iese în afara cutiei.",
         "Lasă ghidul în afara cutiei."]),
    "din-cutie": (
        ["Funcția e utilă, dar din cutie era deschisă larg.",
         "Aplicația merge din cutie, fără setări."],
        ["Scoate telefonul din cutie și deschide aplicația.",
         "Manualul din cutie explică setările.",
         "Bomboanele din cutie s-au terminat."]),
    "aceeasi-pagina": (
        ["Vreau să fim toți pe aceeași pagină.",
         "Suntem pe aceeași pagină cu furnizorul."],
        ["Tabelele sunt pe aceeași pagină.",
         "Suntem pe aceeași pagină a manualului."]),
    "schimbator-de-joc": (
        ["Noua pompă este un schimbător de joc pentru fermă."],
        ["Schimbătorul de viteze e nou."]),
    "mila-in-plus": (
        ["Mergem o milă în plus pentru fiecare client."],
        ["Am mers o milă în plus pe faleză.",
         "Echipa are milă în plus față de animale."]),
    "face-o-diferenta": (
        ["Fiecare donație face o diferență.",
         "Voluntarii fac o diferență în cartier."],
        ["Lumina face diferența.",
         "Testul nu face o diferență între cele două loturi.",
         "Asta face o diferență mică.",
         "Facem o diferență de trei lei.",
         "Prețul face o diferență în funcție de vârstă."]),
    "fruct-jos": (
        ["Începem cu fructele care atârnă jos din proiect."],
        ["În livadă, culegem fructele care atârnă jos."]),
    "la-bord": (
        ["Aducem clienții noi la bord în două zile.",
         "Luăm fiecare angajat la bord cu un ghid."],
        ["Aducem fiecare client la bord înainte ca feribotul să plece.",
         "În avion, luăm fiecare client la bord pe rând.",
         "Avem un medic la bord."]),
    "imbarcare-persoane": (
        ["Îmbarcarea clienților în platformă durează o zi.",
         "Firma a scurtat îmbarcarea angajaților."],
        ["Îmbarcarea clienților în avion începe la nouă, prin aplicație.",
         "Îmbarcarea clienților durează o oră.",
         "Compania aeriană a întârziat îmbarcarea clienților.",
         "Firma aeriană a întârziat îmbarcarea clienților.",
         "Firma de autobuz a întârziat îmbarcarea clienților."]),
    "conducere-de-leaduri": (
        ["Oferim conducere de lead-uri pentru cabinete."],
        ["Conducerea de proiect revine Anei."]),
}


def linii_termeni(iesire):
    return [l for l in iesire.splitlines() if l.startswith("minor|termen_de_verificat|")]


class TestTermeni(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.modul = _comun.incarca_script("check-calcuri")
        cls.registru = cls.modul.incarca_registry(str(REGISTRY))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _json(self, date, nume):
        cale = Path(self.tmp.name) / nume
        cale.write_text(json.dumps(date, ensure_ascii=False), encoding="utf-8")
        return str(cale)

    def _termen(self, **schimbari):
        termen = {"id": "t", "forme": ["zzz"], "fara_context": True,
                  "sugestie": "recitește"}
        termen.update(schimbari)
        return {k: v for k, v in termen.items() if v is not None}

    def _gasite(self, identificator, text):
        termen = [t for t in self.registru[1] if t["id"] == identificator]
        return self.modul.gaseste_termeni(text, termen)

    def test_fiecare_regula_are_cazuri(self):
        ids = [t["id"] for t in self.registru[1]]
        self.assertEqual(sorted(ids), sorted(CAZURI_TERMENI))
        for termen in self.registru[1]:
            self.assertIn("de recitit în context", termen["sugestie"])
            self.assertIn("nu e verdict", termen["sugestie"])

    def test_pozitive_cu_si_fara_diacritice(self):
        for identificator, (pozitive, _) in CAZURI_TERMENI.items():
            for text in pozitive:
                for varianta in (text, _comun.pliaza(text), text.upper()):
                    with self.subTest(identificator, text=varianta):
                        self.assertEqual(
                            len(self._gasite(identificator, varianta)), 1)

    def test_cazurile_legitime_tac(self):
        for identificator, (_, legitime) in CAZURI_TERMENI.items():
            for text in legitime:
                for varianta in (text, _comun.pliaza(text)):
                    with self.subTest(identificator, text=varianta):
                        self.assertEqual(self._gasite(identificator, varianta), [])

    def test_formatul_raportului(self):
        cod, iesire, _ = ruleaza("-", text="Noua pompă e un schimbător de joc.\n")
        self.assertEqual(cod, 1)
        linii = iesire.splitlines()
        self.assertEqual(len(linii), 4)
        self.assertTrue(linii[0].startswith("minor|termen_de_verificat|L1|"))
        self.assertIn("|→ de recitit în context", linii[0])
        self.assertEqual(linii[2], "total=1 termen de verificat | 7 cuvinte")
        self.assertNotIn("perechea", linii[3])

    def test_total_mixt(self):
        cod, iesire, _ = ruleaza(
            "-", text=PERECHE + "Un schimbător de joc. Alt schimbător de joc.\n")
        self.assertEqual(cod, 1)
        self.assertIn("total=1 colocare de verificat, 2 termeni de verificat |", iesire)

    def test_context_in_alta_propozitie_sau_rand_de_tabel_tace(self):
        for text in ("Avem un spațiu închis. Browserul merge.\n",
                     "Avem un spațiu închis.\n\nBrowserul merge.\n",
                     "- un spațiu închis\n- browser nou\n",
                     "| spațiu închis |\n| browser |\n"):
            cod, iesire, _ = ruleaza("-", text=text)
            self.assertEqual(cod, 0, f"{text!r}\n{iesire}")

    def test_rand_impartit_ramane_prins(self):
        cod, iesire, _ = ruleaza("-", text="Un schimbător\nde joc.\n")
        self.assertEqual(cod, 1, iesire)

    def test_cod_url_si_citate_sunt_ignorate(self):
        for text in (
                "Eticheta „schimbător de joc” apare în meniu.\n",
                "Eticheta „schimbător de joc\" apare în meniu.\n",
                "Eticheta «schimbător de joc» apare în meniu.\n",
                "Eticheta \"schimbător de joc\" apare în meniu.\n",
                "Eticheta “schimbător de joc” apare în meniu.\n",
                "Cheia `schimbator de joc` e veche.\n",
                "```\nschimbator de joc\n```\n",
                "~~~text\nschimbator de joc\n",
                "Un spațiu închis, vezi https://exemplu.ro/browser\n",
                # contextul citat nu contează
                "Un spațiu închis lângă butonul „browser”.\n",
                # punctul din citat nu mută contextul
                "Browserul scrie „Gata.” Un spațiu închis ajunge.\n"):
            cod, iesire, _ = ruleaza("-", text=text)
            self.assertEqual(cod, 0, f"{text!r}\n{iesire}")

    def test_mascarea_nu_leaga_cuvintele(self):
        for text in ("Un schimbător „mare” de joc.\n", "Un schimbător `x` de joc.\n"):
            cod, iesire, _ = ruleaza("-", text=text)
            self.assertEqual(cod, 0, f"{text!r}\n{iesire}")

    def test_ghilimele_nepereche_nu_ascund_paragraful_urmator(self):
        text = "Un ecran de 5\" nou.\n\nUn schimbător de joc „real”.\n"
        cod, iesire, _ = ruleaza("-", text=text)
        self.assertEqual(cod, 1, iesire)
        self.assertIn("|L3|", iesire)

    def test_registru_doar_termeni(self):
        cale = self._json({"schema_version": 1, "termeni": [self._termen()]}, "t.json")
        cod, iesire, _ = ruleaza("-", "--registry", cale, text=PERECHE + "zzz.\n")
        self.assertEqual(cod, 1)
        self.assertEqual(len(linii_termeni(iesire)), 1)
        self.assertNotIn("colocare_de_verificat", iesire)

    def test_glosar_se_adauga_si_se_combina_cu_registry(self):
        glosar = self._json({"schema_version": 1, "termeni": [self._termen()]}, "g.json")
        baza = self._json({"schema_version": 1, "termeni": [
            self._termen(id="b", forme=["yyy"])]}, "b.json")
        text = PERECHE + "zzz. yyy.\n"
        cod, iesire, _ = ruleaza("-", f"--glosar={glosar}", text=text)
        self.assertEqual(cod, 1)
        self.assertIn("colocare_de_verificat", iesire)
        self.assertEqual(len(linii_termeni(iesire)), 1)
        cod, iesire, _ = ruleaza("-", "--registry", baza, "--glosar", glosar, text=text)
        self.assertEqual(cod, 1)
        self.assertNotIn("colocare_de_verificat", iesire)
        self.assertEqual(len(linii_termeni(iesire)), 2)

    def test_glosar_defect_e_exit_2_in_ambele_scripturi(self):
        rupt = Path(self.tmp.name) / "rupt.json"
        rupt.write_text("{", encoding="utf-8")
        gol = self._json({"schema_version": 1}, "gol.json")
        for cale in ("/nu/exista.json", str(rupt), gol):
            for script in ("check-calcuri.py", "verifica.py"):
                r = subprocess.run(
                    [sys.executable, str(SCRIPTS / script), "-", "--glosar", cale],
                    input="Text.\n", capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(r.returncode, 2, (script, cale))
                self.assertIn("eroare:", r.stderr)
                self.assertNotIn("Traceback", r.stderr)

    def test_termeni_invalizi_sunt_respinsi(self):
        invalide = (
            "nu-e-obiect",
            self._termen(id=None), self._termen(sugestie=" "),
            self._termen(forme=None), self._termen(forme=[]),
            self._termen(forme="zzz"), self._termen(forme=["("]),
            self._termen(forme=["Zzz"]), self._termen(forme=["ș"]),
            self._termen(forme=["z*"]),
            self._termen(fara_context=None),
            self._termen(fara_context=False), self._termen(fara_context=1),
            self._termen(context=["a"]),
            self._termen(fara_context=None, context=[]),
            self._termen(fara_context=None, context=["("]),
            self._termen(exceptii=["("]), self._termen(exceptii="a"),
        )
        for termen in invalide:
            cale = self._json({"schema_version": 1, "termeni": [termen]}, "i.json")
            cod, _, eroare = ruleaza("-", "--registry", cale, text="a\n")
            self.assertEqual(cod, 2, termen)
            self.assertIn("eroare: registry-ul", eroare)

    def test_liste_de_tip_gresit_sunt_respinse(self):
        for date in ({"schema_version": 1, "termeni": {}},
                     {"schema_version": 1, "reguli": {}, "termeni": [self._termen()]},
                     {"schema_version": 1, "reguli": [], "termeni": []}):
            cale = self._json(date, "l.json")
            cod, _, _ = ruleaza("-", "--registry", cale, text="a\n")
            self.assertEqual(cod, 2, date)


class TestVerificaCalcuri(unittest.TestCase):

    def _verifica(self, *argumente, text):
        r = subprocess.run(
            [sys.executable, str(SCRIPTS / "verifica.py"), "-", "--fara-seo", *argumente],
            input=text, capture_output=True, text=True, encoding="utf-8")
        self.assertNotIn("Traceback", r.stderr)
        return r.returncode, r.stdout

    def test_sectiune_text_si_scor_neschimbat(self):
        cod, iesire = self._verifica(text="Pompa nouă e un schimbător de joc.\n")
        self.assertEqual(cod, 1)
        self.assertIn("== calcuri\nminor|termen_de_verificat|L1|", iesire)
        self.assertIn("scor_automat=0/13 ", iesire)
        cod, scor = self._verifica("--scor", text="Pompa nouă e un schimbător de joc.\n")
        self.assertEqual(cod, 1)
        self.assertEqual(scor, "scor_automat=0/13 (tipare=0/6, ritm=0/3, modelisme=0/4)\n")

    def test_json(self):
        cod, iesire = self._verifica(
            "--json", text=PERECHE + "Un schimbător de joc.\n")
        self.assertEqual(cod, 1)
        date = json.loads(iesire)
        self.assertEqual([c["categorie"] for c in date["calcuri"]],
                         ["colocare_de_verificat", "termen_de_verificat"])
        self.assertEqual(sorted(date["calcuri"][0]),
                         ["categorie", "fragment", "linie", "severitate", "sugestie"])
        self.assertEqual(date["scor_automat"], 0)
        cod, iesire = self._verifica("--json", text="Pompa merge bine.\n")
        self.assertEqual((cod, json.loads(iesire)["calcuri"]), (0, []))

    def test_glosar(self):
        with tempfile.TemporaryDirectory() as tmp:
            cale = Path(tmp) / "g.json"
            cale.write_text(json.dumps({"schema_version": 1, "termeni": [{
                "id": "t", "forme": ["zzz"], "fara_context": True,
                "sugestie": "alt cuvânt"}]}), encoding="utf-8")
            cod, iesire = self._verifica("--glosar", str(cale), text="Un zzz aici.\n")
        self.assertEqual(cod, 1)
        self.assertIn("|→ alt cuvânt", iesire)

    def test_fixtureurile_bune_nu_primesc_semnale(self):
        fixtures = RADACINA / "tests" / "fixtures"
        nume = ["bun-articol.md", "human-voice-curat.md", "pereche-dupa.md",
                "reclame-google-bun.md", "reclame-meta-bun.md"]
        nume += sorted(p.name for p in fixtures.glob("legit-*.md"))
        for n in nume:
            cod, iesire, _ = ruleaza(str(fixtures / n))
            self.assertEqual(cod, 0, f"{n}\n{iesire}")


if __name__ == "__main__":
    unittest.main()
