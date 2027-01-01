#!/usr/bin/env python3
"""Teste pentru scripturile de verificare. Rulează: python3 -m unittest discover tests

Fără dependențe externe — doar stdlib, ca scripturile.
"""
import subprocess
import sys
import re
import unittest
import warnings
from datetime import date, timedelta
from pathlib import Path

RADACINA = Path(__file__).resolve().parent.parent
SCRIPTS = RADACINA / "scripts"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _fara_traceback(script, argumente, stderr):
    """I3: un traceback iese tot cu exit 1 — cere explicit absența lui."""
    if "Traceback" in stderr:
        raise AssertionError(
            f"{script} {list(argumente)}: traceback pe stderr:\n{stderr}")


def ruleaza(script, *argumente):
    r = subprocess.run(
        [sys.executable, str(SCRIPTS / script), *argumente],
        capture_output=True, text=True, encoding="utf-8")
    _fara_traceback(script, argumente, r.stderr)
    return r.returncode, r.stdout


class TestTipare(unittest.TestCase):

    def test_text_curat_nu_e_semnalat(self):
        cod, iesire = ruleaza("check-tipare.py", str(FIXTURES / "bun-articol.md"))
        self.assertEqual(cod, 0, f"text uman semnalat gresit:\n{iesire}")
        self.assertIn("0 tipare AI gasite", iesire)

    def test_text_cu_clisee_e_semnalat(self):
        cod, iesire = ruleaza("check-tipare.py",
                              str(FIXTURES / "rau-cu-diacritice.md"))
        self.assertEqual(cod, 1)
        self.assertIn("critic|", iesire)

    def test_diacriticele_nu_conteaza(self):
        """Regresie: tiparele erau scrise cu diacritice, deci textul fara
        diacritice trecea complet nedetectat."""
        _, cu = ruleaza("check-tipare.py", str(FIXTURES / "rau-cu-diacritice.md"))
        cod, fara = ruleaza("check-tipare.py",
                            str(FIXTURES / "rau-fara-diacritice.md"))
        self.assertEqual(cod, 1, "textul fara diacritice nu a fost semnalat")
        # `diacritice_lipsa` apare, prin definiție, doar pe varianta fără diacritice.
        def semnale(iesire):
            return [l.split("|")[1] for l in iesire.splitlines()
                    if l.startswith(("critic|", "important|", "minor|"))
                    and "|diacritice_lipsa|" not in l]
        self.assertEqual(sorted(semnale(cu)), sorted(semnale(fara)),
                         "acelasi text da rezultate diferite dupa diacritice")

    def test_sedila_e_tratata_ca_virgula(self):
        """Regresie: 'ş' (U+015F) nu se potriveste cu 'ș' (U+0219)."""
        cod, iesire = ruleaza("check-tipare.py", str(FIXTURES / "rau-sedila.md"))
        self.assertEqual(cod, 1)
        self.assertIn("critic|", iesire)

    def test_formele_flexionare_sunt_prinse(self):
        text = "O solutie revolutionara. Doua abordari revolutionare. Un plan revolutionar."
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertEqual(iesire.count("vocabular_corporatist"), 3,
                         f"nu a prins toate formele:\n{iesire}")

    def test_este_despre_e_calc_discutabil_minor_fara_scor(self):
        cod, iesire = ruleaza_stdin("check-tipare.py",
                                    "Cartea este despre război.")
        self.assertEqual(cod, 0, f"calc discutabil nu trebuie să oprească: {iesire}")
        self.assertIn("minor|calc_discutabil|", iesire)
        self.assertNotIn("romgleza", iesire)
        cod, iesire = ruleaza_stdin_cu_flags("check-tipare.py",
                                             "Cartea este despre război.", "--scor")
        self.assertEqual(cod, 0)
        self.assertIn("scor_automat=0/6", iesire)

    def test_o_aparitie_izolata_nu_declanseaza_prag(self):
        """Un singur 'de asemenea' intr-un text lung nu e un tipar."""
        text = ("De asemenea, am plecat. " + "Vremea era buna si drumul lung. " * 60)
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("structura", iesire,
                         f"o aparitie izolata a fost semnalata:\n{iesire}")

    def test_repetitia_declanseaza_prag(self):
        text = ("De asemenea am plecat. " * 8) + ("Vremea era buna. " * 20)
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertIn("structura", iesire)
        self.assertEqual(cod, 1)

    def test_artefacte_de_generare(self):
        text = "Sper ca te ajuta! Contact: [Numele tau] la ?utm_source=chatgpt.com"
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertIn("artefact_chatbot", iesire)
        self.assertIn("amprenta_unealta", iesire)

    def test_introducere_si_incheiere_de_chat(self):
        """Modele mici: "Perfect!", "Iată setul…", "Dacă vrei, pot extinde…"."""
        for text in (
                "Perfect! Hai să-ți scriu mostre din fiecare categorie.\n\nCafeaua s-a răcit.",
                "Iată setul de texte, scrise direct.\n\nCafeaua s-a răcit.",
                "Cafeaua s-a răcit.\n\nDacă vrei, pot extinde orice categorie.",
                "Notă scurtă: cifrele sunt orientative.\n\nCafeaua s-a răcit."):
            cod, iesire = ruleaza_stdin("check-tipare.py", text)
            self.assertIn("artefact_chatbot", iesire, text)

    def test_engagement_bait_e_semnalat_minor(self):
        for text in ("Salută-mă în comentarii cu ce bei azi.",
                     "Distribuie, te rog. Poate ajunge la cineva.",
                     "Salvează postarea dacă ai unelte care stau degeaba.",
                     "Dă „Trimite\" cuiva care are nevoie de o seară liniștită.",
                     "Taguiește un prieten care întârzie mereu.",
                     "Dă share dacă ești de acord."):
            cod, iesire = ruleaza_stdin("check-tipare.py", text)
            self.assertIn("minor|engagement_bait", iesire, text)

    def test_intrebare_reala_nu_e_engagement_bait(self):
        for text in ("Spune-mi în comentarii ce hotel recomanzi în Sibiu, mergem în martie.",
                     "Recomandați-mi un instalator bun din Cluj, vă rog.",
                     "Cine a mai trecut printr-o mutare în iarnă? Povestiți-mi."):
            cod, iesire = ruleaza_stdin("check-tipare.py", text)
            self.assertNotIn("engagement_bait", iesire, text)

    def test_fraza_umana_cu_perfect_nu_e_artefact(self):
        text = "Cafeaua era perfect fierbinte. Perfect, a zis ea, și a plecat."
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("artefact_chatbot", iesire)

    def test_rest_de_cod_in_proza(self):
        cod, iesire = ruleaza_stdin(
            "check-tipare.py", "Restul zilelor, mâncare de.BigDecimal facturi, sandwich.")
        self.assertIn("rest_cod", iesire)

    def test_text_cu_punct_si_majuscula_nu_e_rest_de_cod(self):
        cod, iesire = ruleaza_stdin(
            "check-tipare.py", "A venit la ora trei.Apoi a plecat. Site-ul e Node.js.")
        self.assertNotIn("rest_cod", iesire)

    def test_fixture_modele_slabe_prinde_artefactele(self):
        cod, iesire = ruleaza("check-tipare.py", str(FIXTURES / "modele-slabe" / "glm.txt"))
        self.assertIn("artefact_chatbot", iesire)
        self.assertIn("rest_cod", iesire)

    def test_diacritice_lipsa_pe_paragraf(self):
        cod, iesire = ruleaza("check-tipare.py", str(FIXTURES / "modele-slabe" / "glm.txt"))
        self.assertIn("critic|diacritice_lipsa", iesire)

    def test_text_cu_diacritice_nu_e_semnalat_ca_fara(self):
        for f in ("mimo.txt", "deepseek-1-poezie-proza.txt", "deepseek-2-formate.txt"):
            cod, iesire = ruleaza("check-tipare.py", str(FIXTURES / "modele-slabe" / f))
            self.assertNotIn("diacritice_lipsa", iesire, f)

    def test_un_cuvant_fara_diacritice_nu_e_semnal(self):
        """Un singur "si" scăpat nu face paragraful „fără diacritice”."""
        text = "Am plecat devreme, dar ea a rămas acasă și a gătit pentru toți si n-a spus nimic."
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("diacritice_lipsa", iesire)

    def test_bloc_de_cod_cu_linie_goala_nu_e_fara_diacritice(self):
        """Issue #12: fence-ul cu linie goală nu se numără ca proză."""
        text = (
            "Uneltele se instalează local și rulează fără rețea, ceea ce le face potrivite "
            "pentru proiectele mici și pentru echipele care vor rezultate reproductibile pe "
            "orice mașină, fără să depindă de servicii externe sau de conturi plătite.\n"
            "\n"
            "```bash\n"
            "python3 scripts/verifica.py <file>          # all checks in one pass + combined score\n"
            "python3 scripts/verifica.py <file> --json   # structured output for programmatic use\n"
            "\n"
            "python3 scripts/check-tipare.py <file>      # AI cliches and calques only\n"
            "python3 scripts/check-cuvinte.py <file>     # forms missing from the lexicon\n"
            "```\n"
            "\n"
            "Rezultatul se citește în câteva secunde și nu cere instalarea niciunei dependențe.\n")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("diacritice_lipsa", iesire,
                         f"fence semnalat ca proză fără diacritice:\n{iesire}")

    def test_proza_fara_diacritice_cu_fence_tot_e_semnalata(self):
        """Excluderea fence-ului nu maschează proza reală fără diacritice."""
        text = (
            "Uneltele se instaleaza local si ruleaza fara retea, ceea ce le face potrivite "
            "pentru proiectele mici si pentru echipele care vor rezultate reproductibile, "
            "fara sa depinda de servicii externe sau de conturi platite.\n"
            "\n"
            "```bash\n"
            "python3 scripts/verifica.py fisier\n"
            "```\n"
            "\n"
            "Dupa aceea se citeste rezultatul in cateva secunde si nu cere instalarea niciunei "
            "dependinte, pentru ca totul e local si rapid si simplu de verificat manual.\n")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertIn("diacritice_lipsa", iesire,
                      f"proza fără diacritice mascată de fence:\n{iesire}")

    def test_testat_pe_mine_nu_e_scutit_de_context(self):
        cod, iesire = ruleaza_stdin(
            "check-human-voice.py",
            "Trei schimbări simple, testate pe mine timp de o lună, au făcut diferența.")
        self.assertIn("testat_pe_mine", iesire)
        self.assertIn("FABRICATED_EXPERIENCE=YES", iesire)

    def test_lista_scurta_normala_nu_e_semnalata(self):
        """O lista de 3 puncte intr-un articol scurt e continut SEO normal,
        nu abuz — nu trebuie semnalata doar pentru ca atinge 50% din linii."""
        text = ("Cafeaua de specialitate a devenit populară în ultimii ani. "
                "Diferența vine din boabele selectate manual.\n\n"
                "Câteva criterii merită atenție:\n\n"
                "- originea boabelor\n- data prăjirii\n- metoda de preparare\n\n"
                "Prețul variază între 35 și 60 de lei. Cafeaua proaspăt prăjită "
                "păstrează arome pe care cea de supermarket le pierde.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("simboluri_excesive", iesire,
                         f"lista scurta normala semnalata gresit:\n{iesire}")
        self.assertEqual(cod, 0)

    def test_proza_transformata_in_liste_e_semnalata(self):
        """Cand majoritatea unui text de lungime normala devine fragmente
        marcate cu '-', semnalul de proportie trebuie sa se declanseze."""
        linii = "\n".join(
            f"- Beneficiul numarul {i} explicat pe scurt in cateva cuvinte"
            for i in range(1, 10))
        text = "Introducere scurta despre produs.\n\n" + linii + "\n\nInchidere scurta."
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertIn("simboluri_excesive", iesire)
        self.assertIn("proportie", iesire)
        self.assertEqual(cod, 1)


class TestTextWrapped(unittest.TestCase):
    """Regresie: tiparele de mai multe cuvinte se rupeau la capat de rand.

    Textul real e wrapped. Inainte de fix, „in era digitala" era prins, iar
    „in era\\ndigitala" trecea complet — acelasi text, semnale diferite in
    functie de unde a cazut intamplator taietura de rand.
    """

    def test_acelasi_text_da_acelasi_rezultat_wrapped(self):
        pe_o_linie = ("Traim in era digitala. Este important de mentionat ca "
                      "oferim o gama larga de solutii. Asta face sens pentru noi.")
        wrapped = ("Traim in era\ndigitala. Este important de\nmentionat ca "
                   "oferim o gama\nlarga de solutii. Asta face\nsens pentru noi.")
        _, iesire_linie = ruleaza_stdin("check-tipare.py", pe_o_linie)
        _, iesire_wrap = ruleaza_stdin("check-tipare.py", wrapped)
        categorii = lambda s: sorted(l.split("|")[1] for l in s.splitlines()
                                     if "|L" in l)
        self.assertEqual(categorii(iesire_linie), categorii(iesire_wrap),
                         f"wrapping-ul schimba rezultatul:\n{iesire_wrap}")
        self.assertIn("introduceri", categorii(iesire_wrap))

    def test_nu_trece_peste_granita_de_paragraf(self):
        """O sintagma nu se intinde peste un rand gol — ar fi doua paragrafe."""
        cod, iesire = ruleaza_stdin("check-tipare.py",
                                    "Traim in era\n\ndigitala si e bine asa.")
        self.assertEqual(cod, 0, f"potrivire peste granita de paragraf:\n{iesire}")

    def test_liniuta_paranteza_nu_inghite_un_heading(self):
        """Fereastra dintre doua linii de pauza se opreste la capat de paragraf,
        altfel prinde ultimul cuvant al unui paragraf si primul din urmatorul."""
        text = ("Prima idee se incheie aici — cu o precizare scurta.\n\n"
                "## Alt subiect\n\n"
                "Al doilea paragraf incepe — si continua normal mai departe.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("punctuatie_carja", iesire,
                         f"potrivire peste granita de paragraf:\n{iesire}")

    def test_pleonasmul_wrapped_e_prins(self):
        cod, iesire = ruleaza_stdin("check-modelisme.py",
                                    "A avut o hemoragie\nde sange severa.")
        self.assertEqual(cod, 1, f"pleonasm ratat peste capat de rand:\n{iesire}")

    def test_lista_cu_liniuta_la_inceput_de_rand_nu_e_confundata(self):
        """Spatiile din interiorul claselor raman neatinse: `[ \\t]-[ \\t]` nu
        trebuie sa prinda marcatorii de lista de la inceput de rand."""
        text = ("Produsul are trei calitati clare care conteaza la munte.\n"
                "- greutate mica\n- rezistenta la apa\n- pret bun\n"
                "Restul sunt detalii de catalog fara importanta reala.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("simboluri_excesive", iesire,
                         f"marcatori de lista confundati cu liniuta-paranteza:\n{iesire}")
        self.assertNotIn("punctuatie_carja", iesire,
                         f"marcatori de lista confundati cu liniuta-conector:\n{iesire}")


class TestPunctuatieCarja(unittest.TestCase):
    """Liniuta ca singur conector de fraza — tic de model, nu semn de punctuatie.

    Detectorul cere litera inainte de spatiu, deci dialogul, marcatorul de lista
    si intervalul numeric sunt excluse prin constructie, nu prin lista de
    exceptii. Pragul e propriu tiparului (4.0/1000), pentru ca liniutele cu
    spatii sunt mult mai rare decat cuvintele.
    """

    def test_liniuta_conector_repetata_e_semnalata(self):
        cod, iesire = ruleaza("check-tipare.py", str(FIXTURES / "rau-liniuta.md"))
        self.assertEqual(cod, 1, f"ticul liniutei nu a fost prins:\n{iesire}")
        self.assertIn("punctuatie_carja", iesire)
        self.assertIn("prag_depasit|punctuatie_carja", iesire)

    def test_em_dash_si_cratima_sunt_prinse_pe_frecventa(self):
        """Amandoua au intrebuintari legitime, deci se judeca pe prag. En-dash-ul
        e scos separat, prin regula absoluta — vezi TestLiniutaEngleza."""
        for liniuta in ("—", "-"):
            text = (f"Solutia noastra e buna {liniuta} foarte buna, de fapt.\n"
                    f"Clientii vin des {liniuta} pentru ca au incredere.\n"
                    f"Rezultatele se vad rapid {liniuta} in prima luna deja.")
            cod, iesire = ruleaza_stdin("check-tipare.py", text)
            self.assertIn("punctuatie_carja", iesire,
                          f"liniuta {liniuta!r} ratata:\n{iesire}")

    def test_dialogul_literar_nu_e_semnalat(self):
        """Blocant: `—` la inceput de replica e obligatoriu in proza romaneasca."""
        cod, iesire = ruleaza("check-tipare.py", str(FIXTURES / "legit-literar.md"))
        self.assertNotIn("punctuatie_carja", iesire,
                         f"dialog literar confundat cu tic de model:\n{iesire}")

    def test_replicile_dese_nu_declanseaza_pragul(self):
        text = ("Au tacut amandoi o vreme, pana a pornit trenul.\n\n"
                "— Iar intarzie, a zis femeia.\n\n"
                "— Iar, a zis barbatul.\n\n"
                "— Ca intotdeauna, a zis copilul de langa ei.\n\n"
                "— Asa e in fiecare dimineata, a zis femeia din nou.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("punctuatie_carja", iesire,
                         f"replici de dialog numarate ca tipar:\n{iesire}")

    def test_intervalul_numeric_nu_e_semnalat(self):
        text = ("Preturile pornesc de la 4.000 - 7.000 lei pentru montaj.\n"
                "Termenul de livrare e 10 - 12 zile lucratoare in toata tara.\n"
                "Garantia tine 24 - 36 de luni, in functie de model si de firma.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("punctuatie_carja", iesire,
                         f"interval numeric confundat cu liniuta-conector:\n{iesire}")

    def test_liniuta_la_capat_de_rand_e_prinsa(self):
        """Textul real e wrapped — semnalul nu are voie sa depinda de unde a
        cazut taierea de rand (vezi TestTextWrapped)."""
        text = ("Solutia noastra e buna —\nfoarte buna, de fapt, spun clientii.\n"
                "Rezultatele se vad rapid —\nin prima luna deja se simte.\n"
                "Echipa lucreaza bine —\nfara sedinte lungi si fara rapoarte.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertIn("punctuatie_carja", iesire,
                      f"liniuta rupta la capat de rand ratata:\n{iesire}")

    def test_doua_liniute_intr_un_text_bun_raman_tacute(self):
        """Calibrare: `pereche-dupa.md` e rescrierea-model a repo-ului si
        foloseste doua linii de pauza la 293 de cuvinte. Daca pragul o
        semnaleaza, pragul e gresit, nu textul."""
        cod, iesire = ruleaza("check-tipare.py", str(FIXTURES / "pereche-dupa.md"))
        self.assertNotIn("punctuatie_carja", iesire,
                         f"rescrierea-model semnalata pentru doua linii de pauza:\n{iesire}")

    def test_nu_intra_in_scorul_automat(self):
        """Semnal de recitire, nu penalizare — `/13` ramane neschimbat."""
        cod, iesire = ruleaza("check-tipare.py", str(FIXTURES / "rau-liniuta.md"),
                              "--scor")
        self.assertIn("scor_automat=0/6", iesire, iesire)


class TestLiniutaEngleza(unittest.TestCase):
    """En-dash-ul „–" nu are rol in norma romaneasca: compusele si intervalele
    cer cratima, incizele cer linie de pauza. Singura regula absoluta din zona
    de punctuatie — restul liniutelor se judeca pe frecventa."""

    def test_o_singura_aparitie_e_semnalata(self):
        cod, iesire = ruleaza_stdin("check-tipare.py", "Solutia e buna – foarte buna.")
        self.assertEqual(cod, 1, f"en-dash ratat:\n{iesire}")
        self.assertIn("liniuta_engleza", iesire)

    def test_intervalul_cu_en_dash_e_semnalat(self):
        """Tocmai intervalul e calea pe care intra: conventie engleza, nu RO."""
        cod, iesire = ruleaza_stdin("check-tipare.py",
                                    "Programul tine 10–12 zile lucratoare.")
        self.assertIn("liniuta_engleza", iesire, iesire)

    def test_em_dash_si_cratima_nu_sunt_prinse_de_regula_absoluta(self):
        """Doar en-dash-ul e interzis mereu; celelalte au prag."""
        cod, iesire = ruleaza_stdin("check-tipare.py",
                                    "Solutia e buna — foarte buna, spun clientii.")
        self.assertNotIn("liniuta_engleza", iesire, iesire)

    def test_nu_intra_in_scorul_automat(self):
        cod, iesire = ruleaza_stdin_cu_flags(
            "check-tipare.py", "Solutia e buna – foarte buna.", "--scor")
        self.assertIn("scor_automat=0/6", iesire, iesire)


class TestSimboluriOrnamentale(unittest.TestCase):
    """Bullet-ul Unicode si simbolurile de referinta („§", „¶", „†") sunt
    artefacte de fereastra de chat, nu punctuatie romaneasca."""

    def test_bullet_unicode_e_semnalat(self):
        text = ("Produsul are trei calitati clare care conteaza la munte.\n"
                "• greutate mica\n• rezistenta la apa\n• pret bun\n"
                "Restul sunt detalii de catalog fara importanta reala.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertIn("simboluri_excesive", iesire, iesire)
        self.assertIn("marcator Markdown", iesire, iesire)

    def test_lista_markdown_normala_nu_e_semnalata(self):
        text = ("Produsul are trei calitati clare care conteaza la munte.\n"
                "- greutate mica\n- rezistenta la apa\n- pret bun\n"
                "Restul sunt detalii de catalog fara importanta reala.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("marcator Markdown", iesire, iesire)

    def test_simbolurile_de_referinta_dese_sunt_semnalate(self):
        text = ("Vezi § 5 si § 7 din regulament, plus § 12 pentru detalii.\n"
                "Nota † explica termenul, iar ¶ 3 il reia mai jos in text.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertIn("simboluri_excesive", iesire, iesire)

    def test_o_citare_izolata_nu_e_semnalata(self):
        """Doua trimiteri sunt citare, nu ornament — regula «1-2 nu sunt tipar»."""
        text = ("Norma germana e stricta: § 5 BGB cere forma scrisa, iar § 126\n"
                "detaliaza semnatura. In dreptul romanesc, echivalentul e\n"
                "articolul 1179 din Codul civil, care cere aceleasi conditii.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("simboluri_excesive", iesire, iesire)

    def test_semnele_matematice_nu_sunt_semnalate(self):
        """«×», «°» si «±» sunt notatie normala, nu ornament."""
        text = ("Camera are 3 × 4 metri, adica 12 metri patrati utili.\n"
                "Temperatura urca la 21 °C, cu o abatere de ± 2 grade.\n"
                "Suprafata totala e de 3 × 4 metri in fiecare dintre camere.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("simboluri_excesive", iesire, iesire)

    def test_proza_in_bulleturi_unicode_intra_in_proportie(self):
        """Detectorul de proportie numara si marcatorii Unicode — altfel un text
        integral bullet-uit cu «•» trecea pe langa el."""
        linii = [f"• ideea numarul {i} lamurita in cateva cuvinte simple"
                 for i in range(12)]
        cod, iesire = ruleaza_stdin("check-tipare.py", "\n".join(linii))
        self.assertIn("proportie", iesire, iesire)

    def test_genurile_legitime_raman_curate(self):
        for fixture in ("legit-juridic.md", "legit-academic.md", "legit-literar.md"):
            cod, iesire = ruleaza("check-tipare.py", str(FIXTURES / fixture))
            self.assertNotIn("liniuta_engleza", iesire, f"{fixture}: {iesire}")
            self.assertNotIn("simboluri_excesive", iesire, f"{fixture}: {iesire}")


class TestRegistruNominal(unittest.TestCase):
    """Categoriile numarate pe familie: `copula_evitata`, `referinta_vaga`."""

    def test_registrul_nominal_e_semnalat(self):
        cod, iesire = ruleaza("check-tipare.py", str(FIXTURES / "pereche-inainte.md"))
        self.assertIn("copula_evitata", iesire,
                      f"registrul nominal a trecut nedetectat:\n{iesire}")
        self.assertEqual(cod, 1)

    def test_doua_aparitii_nu_sunt_un_tipar(self):
        """Doua verbe nominale intr-un text lung raman uz normal."""
        text = ("Centrala reprezinta o solutie buna pentru case mici. "
                "Pompa de caldura constituie alternativa scumpa. "
                + "Am montat-o intr-o zi si merge bine de atunci. " * 40)
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("copula_evitata", iesire,
                         f"uz normal semnalat ca tipar:\n{iesire}")

    def test_formula_juridica_izolata_nu_e_semnalata(self):
        text = ("Fapta constituie infractiune si se pedepseste cu inchisoare. "
                + "Instanta a stabilit termenul de judecata pentru luna viitoare. " * 30)
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("copula_evitata", iesire,
                         f"formula juridica fixa semnalata:\n{iesire}")

    def test_referinta_vaga_repetata_e_semnalata(self):
        text = ("Acest lucru schimba totul pentru echipa noastra. "
                "Acest aspect ne-a costat trei luni de munca. "
                "Aceasta solutie a fost aleasa dupa multe discutii. "
                "Acest lucru ramane valabil si acum, dupa doi ani.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertIn("referinta_vaga", iesire)

    def test_familiile_nu_intra_in_scor(self):
        """Sunt semnale de recitire, nu erori — nu umfla scorul automat."""
        cod, iesire = ruleaza_stdin_cu_flags(
            "check-tipare.py", (FIXTURES / "pereche-inainte.md").read_text(), "--scor")
        self.assertNotIn("copula_evitata", iesire)
        self.assertNotIn("referinta_vaga", iesire)

    def test_simetria_de_acoperire_e_semnalata(self):
        text = ("Fie ca esti incepator sau ai deja experienta, ghidul te ajuta. "
                "Indiferent de bugetul disponibil, exista o varianta buna. "
                "Solutia e potrivita pentru oricine, la orice scara.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertIn("simetrie_de_acoperire", iesire)

    def test_fie_ca_corelativ_nu_e_semnalat(self):
        """«Fie ca… fie ca» e conjunctie corelativa normala. Fara adresare la
        persoana a II-a nu e formula de acoperire."""
        text = ("Fie ca ploua, fie ca ninge, drumul ramane deschis. "
                "Fie ca vine iarna devreme, fie ca intarzie, pregatim utilajele. "
                "Fie ca ne convine, fie ca nu, termenul e in martie.")
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("simetrie_de_acoperire", iesire,
                         f"conjunctie corelativa normala semnalata:\n{iesire}")

    def test_textele_curate_raman_curate(self):
        for fixture in ("bun-articol.md", "pereche-dupa.md"):
            cod, iesire = ruleaza("check-tipare.py", str(FIXTURES / fixture))
            for categorie in ("copula_evitata", "referinta_vaga",
                              "simetrie_de_acoperire"):
                self.assertNotIn(categorie, iesire, f"{fixture}:\n{iesire}")


class TestFormeNonnormative(unittest.TestCase):
    """Forme contrazise explicit de norma academica si acorduri de numerale
    frecvent gresite de modelele putin antrenate pe romana."""

    def test_formele_nonnormative_sunt_prinse(self):
        for text, sugestie in (
                ("Vroiam să vin, dar am rămas.", "voiam"),
                ("El precede pe ceilalți.", "precedă"),
                ("Mi-ar place o cafea.", "plăcea"),
                ("Se merită efortul.", "merită"),
                ("Perioada de dinainte de război.", "dinainte"),
                ("Nici un răspuns nu a venit.", "niciun")):
            cod, iesire = ruleaza_stdin("check-tipare.py", text)
            self.assertEqual(cod, 1, f"{text!r} nu a fost semnalat")
            self.assertIn("forme_nonnormative", iesire)
            self.assertIn(f"→ {sugestie}", iesire)

    def test_formele_corecte_raman_tacute(self):
        cod, iesire = ruleaza_stdin(
            "check-tipare.py",
            "Voiam să vin. El precedă pe ceilalți. Mi-ar plăcea o cafea. "
            "Merită efortul. Dinaintea războiului. Niciun răspuns.")
        self.assertEqual(cod, 0, f"forme corecte semnalate:\n{iesire}")

    def test_acordul_cu_substantivul_numar(self):
        cod, iesire = ruleaza_stdin(
            "check-tipare.py", "Am primit acești milioane de lei.")
        self.assertEqual(cod, 1)
        self.assertIn("acord_numerale", iesire)
        cod, _ = ruleaza_stdin(
            "check-tipare.py", "Am primit aceste milioane de lei.")
        self.assertEqual(cod, 0)

    def test_numarul_fara_de_in_cifre(self):
        cod, iesire = ruleaza_stdin("check-tipare.py", "Am vizitat 200 muzee.")
        self.assertEqual(cod, 1)
        self.assertIn("numeral_fara_de", iesire)

    def test_exceptiile_numerale_prin_pronume_si_auxiliare(self):
        cod, iesire = ruleaza_stdin(
            "check-tipare.py", "Restul de 80 le trimitem luni.")
        self.assertEqual(cod, 0, f"pronume neaccentuat semnalat: {iesire}")
        for text in ("Am văzut 80 cazuri.", "Au venit 80 oameni.",
                     "Sunt 80 ani de atunci.", "Am cumpărat 80 lei."):
            cod, iesire = ruleaza_stdin("check-tipare.py", text)
            self.assertEqual(cod, 1, f"{text!r} nu a fost semnalat")
            self.assertIn("numeral_fara_de", iesire)

    def test_numerele_legitime_raman_tacute(self):
        for text in ("Am 20 de ani.", "Pe 30 iunie am plecat.",
                     "În 1990 românii au votat.", "Am 5 lei.",
                     "Redus cu 20% din preț.", "Ai 19 șanse."):
            cod, iesire = ruleaza_stdin("check-tipare.py", text)
            self.assertEqual(cod, 0, f"{text!r} semnalat greșit:\n{iesire}")


class TestPleonasmLexical(unittest.TestCase):
    """Perechi de conectori/adverbe cu sens identic și pleonasmele limbajului
    comercial — eroare de registru neutru, pe orice tip de text."""

    def test_perechile_duble_sunt_prinse(self):
        for text, sugestie in (
                ("Nu vrea, dar însă acceptă.", "«dar» sau «însă»"),
                ("Nu am decât numai bine de spus.", "«decât» sau «numai»"),
                ("Preferă mai bine varianta scurtă.", "preferă"),
                ("Va menține în continuare contactul.", "menține"),
                ("S-a întors înapoi acasă.", "fără «înapoi»"),
                ("O nouă inovație ne așteaptă.", "o inovație / o noutate"),
                ("Primești un cadou gratuit.", "cadou")):
            cod, iesire = ruleaza_stdin("check-modelisme.py", text)
            self.assertEqual(cod, 1, f"{text!r} neprins")
            self.assertIn("pleonasm_lexical", iesire)
            self.assertIn(f"→ {sugestie}", iesire)

    def test_formele_corecte_raman_tacute(self):
        cod, iesire = ruleaza_stdin(
            "check-modelisme.py",
            "Nu vrea, dar acceptă. Nu am decât bine de spus. Preferă varianta "
            "scurtă. Va menține contactul. S-a întors acasă. O inovație ne "
            "așteaptă. Primești un cadou.")
        self.assertEqual(cod, 0, f"text curat semnalat:\n{iesire}")

    def test_mai_inca_e_recitire_minor(self):
        """La 3+ aparitii semnalul iese, dar ca `minor` — nu blochează scorul,
        doar atenționează; «încă mai» colocvial e acceptabil, deci recitire."""
        cod, iesire = ruleaza_stdin(
            "check-modelisme.py",
            "Dovezile mai erau încă vii. Au mai rămas încă trei zile. "
            "Mai stai încă puțin.")
        self.assertIn("minor|accentuare_redundanta", iesire)


class TestReclame(unittest.TestCase):
    """Scriptul de anunțuri: limite, politici, semnăturile afirmărilor goale.
    Fără etichete → tăcere (genurile existente nu sunt atinse)."""

    def test_fara_etichete_ramane_mut(self):
        cod, iesire = ruleaza_stdin("check-reclame.py", "Un articol obișnuit.")
        self.assertEqual(cod, 0)
        self.assertIn("0 elemente de reclama", iesire)

    def test_pseudologie_temporala(self):
        cod, iesire = ruleaza_stdin(
            "check-reclame.py",
            "H1: Seara cureți tenul, dimineața îl simți moale")
        self.assertEqual(cod, 1)
        self.assertIn("pseudologie_temporala", iesire)

    def test_pseudologia_cu_conector_cauzal_tacere(self):
        cod, iesire = ruleaza_stdin_cu_flags(
            "check-reclame.py",
            "Text: Aplică seara, pentru că noaptea pielea se regenerează",
            "--platform", "meta")
        self.assertEqual(cod, 0, f"cauzală legitimă semnalată:\n{iesire}")

    def test_tautologia_beneficiu_si_contra_cazurile(self):
        cod, iesire = ruleaza_stdin(
            "check-reclame.py", "H1: Te pieptănești, părul e neted")
        self.assertEqual(cod, 1)
        self.assertIn("tautologie_beneficiu", iesire)
        # produs prezent / fără acțiune / agent explicit → tăcere
        for text in ("Text: Aplică masca seara, părul e mătăsos",
                     "Text: Piele moale 24h",
                     "Text: Șamponul netezește părul uscat"):
            cod, iesire = ruleaza_stdin_cu_flags(
                "check-reclame.py", text, "--platform", "meta")
            self.assertEqual(cod, 0, f"{text!r} semnalat greșit:\n{iesire}")

    def test_limitele_google_hard(self):
        cod, iesire = ruleaza_stdin(
            "check-reclame.py", "H1: " + "x" * 31 + "\nD1: " + "y" * 91)
        self.assertEqual(cod, 1)
        self.assertEqual(iesire.count("limita_caractere"), 2)
        self.assertIn("critic|limita_caractere", iesire)
        self.assertNotIn("important|limita_caractere", iesire)

    def test_limitele_la_limita_trec(self):
        cod, iesire = ruleaza_stdin(
            "check-reclame.py",
            "H1: a" + "x" * 29 + "\nH2: b" + "x" * 29 + "\nH3: c" + "x" * 29
            + "\nD1: a" + "y" * 89 + "\nD2: b" + "y" * 89)
        self.assertEqual(cod, 0, f"limite legitime semnalate:\n{iesire}")

    def test_politica_exclamarii_google(self):
        cod, iesire = ruleaza_stdin(
            "check-reclame.py", "H1: Vinzi mai mult!\nD1: Oferă! Două! Trei!")
        self.assertEqual(cod, 1)
        self.assertIn("politica_google", iesire)

    def test_caps_emoji_duplicat(self):
        text = "H1: CREMĂ NATURALĂ\nH1: Cremă naturală\nD1: Creme cu 😍 acum"
        cod, iesire = ruleaza_stdin("check-reclame.py", text)
        self.assertEqual(cod, 1)
        self.assertIn("caps_nepotrivit", iesire)
        self.assertIn("emoji_in_anunt", iesire)
        self.assertIn("duplicat", iesire)

    def test_structura_rsa(self):
        cod, iesire = ruleaza_stdin(
            "check-reclame.py", "H1: Abcd\nH2: Efgh\nD1: Ijklmnop")
        self.assertEqual(cod, 1)
        self.assertIn("structura_rsa", iesire)

    def test_rand_de_hashtag_nu_e_heading(self):
        """Un rând care începe cu `#hashtag` nu resetează platforma curentă."""
        text = ("# Campanie Meta\n\nText: Cafea de specialitate, prăjită azi.\n"
                "#cafea #instagram #prajitorie\nTitlu: " + "x" * 28)
        cod, iesire = ruleaza_stdin("check-reclame.py", text)
        self.assertIn("titlu_peste_recomandat", iesire)

    def test_description_sub_heading_meta_se_verifica_ca_meta(self):
        text = "# Campanie Meta\n\nText: Cafea.\nDescription: " + "z" * 300
        cod, iesire = ruleaza_stdin("check-reclame.py", text)
        self.assertIn("important|limita_caractere", iesire)
        self.assertIn("maximul Meta", iesire)
        self.assertIn("limita neverificata oficial", iesire)

    def test_plafoanele_meta_sunt_important_si_neverificate(self):
        for text in ("Text: " + "x" * 2201,
                     "Titlu: " + "x" * 256,
                     "Descriere: " + "x" * 256):
            cod, iesire = ruleaza_stdin("check-reclame.py", text)
            self.assertEqual(cod, 1, text[:20])
            self.assertIn("important|limita_caractere", iesire)
            self.assertIn("limita neverificata oficial", iesire)
            self.assertNotIn("critic|limita_caractere", iesire)

    def test_limitele_recomandate_meta(self):
        cod, iesire = ruleaza_stdin(
            "check-reclame.py", "Titlu: " + "x" * 28 + "\nText: " + "y" * 151)
        self.assertEqual(cod, 1)
        self.assertIn("titlu_peste_recomandat", iesire)
        self.assertIn("text_peste_recomandat", iesire)
        self.assertNotIn("limita_caractere", iesire)

    def test_superlativ_si_calc(self):
        cod, iesire = ruleaza_stdin(
            "check-reclame.py",
            "H1: Cea mai bună cremă\nD1: Trezește-te cu pielea frumoasă")
        self.assertEqual(cod, 1)
        self.assertIn("superlativ_nefundamentat", iesire)
        self.assertIn("calc_reclama", iesire)

    def test_platforma_din_heading_si_flag(self):
        cod, iesire = ruleaza_stdin_cu_flags(
            "check-reclame.py", "Titlu: " + "x" * 41, "--platform", "google")
        self.assertEqual(cod, 0, "fără heading, Titlu e meta; forțat google, "
                                 "limita de 30 nu se aplică titlului meta")

    def test_flag_brand(self):
        def ruleaza_cu_brand(text, brand):
            return ruleaza_stdin_cu_flags(
                "check-reclame.py",
                "Text: " + text, "--platform", "meta", "--brand", brand)
        cod, iesire = ruleaza_cu_brand("Creme naturale", "Verdea")
        self.assertEqual(cod, 1)
        self.assertIn("text_fara_brand", iesire)
        cod, iesire = ruleaza_cu_brand("Creme Verdea", "Verdea")
        self.assertEqual(cod, 0)

    def test_fixtureurile_de_reclama(self):
        cod, _ = ruleaza("check-reclame.py",
                         str(FIXTURES / "reclame-google-rau.md"))
        self.assertEqual(cod, 1)
        cod, _ = ruleaza("check-reclame.py",
                         str(FIXTURES / "reclame-google-bun.md"))
        self.assertEqual(cod, 0, "anunțul google curat a fost semnalat")
        cod, iesire = ruleaza("check-reclame.py",
                              str(FIXTURES / "reclame-meta-rau.md"))
        self.assertEqual(cod, 1)
        self.assertIn("tautologie_beneficiu", iesire)
        cod, _ = ruleaza("check-reclame.py",
                         str(FIXTURES / "reclame-meta-bun.md"))
        self.assertEqual(cod, 0, "anunțul meta curat a fost semnalat")

    def test_integrare_verifica(self):
        cod, iesire = ruleaza_stdin_cu_flags(
            "verifica.py", "H1: Seara cureți tenul, dimineața îl simți moale",
            "--reclame")
        self.assertEqual(cod, 1)
        self.assertIn("== reclame", iesire)
        self.assertIn("pseudologie_temporala", iesire)
        # fără flag, același text: tăcere totală pe stratul de reclame
        cod, iesire = ruleaza_stdin_cu_flags(
            "verifica.py", "H1: Seara cureți tenul, dimineața îl simți moale")
        self.assertEqual(cod, 0)
        self.assertNotIn("pseudologie", iesire)

    def test_verifica_reclame_pe_fixtureuri_curate(self):
        """Regresie A3: stratul SEO semnala `titlu_eticheta` pe H1-ul de anunț,
        deci `verifica --reclame` ieșea 1 pe fixture-uri curate."""
        for fixture in ("reclame-google-bun.md", "reclame-meta-bun.md",
                        "reclame-format-oficial.md"):
            cod, iesire = ruleaza("verifica.py", "--reclame",
                                  str(FIXTURES / fixture))
            self.assertEqual(cod, 0, f"{fixture} semnalat greșit:\n{iesire}")
            self.assertIn("== reclame", iesire, fixture)
            self.assertNotIn("titlu_eticheta", iesire, fixture)

    def test_reclame_bun_ies_0_doar_cu_reclame(self):
        """I4: garanția de exit 0 pe `reclame-*-bun` ține doar cu `--reclame`.
        Fără flag, H1-ul markdown de 3 cuvinte e etichetă pentru stratul SEO
        (`titlu_eticheta` minor → exit 1) — comportament intenționat."""
        cod, iesire = ruleaza("verifica.py",
                              str(FIXTURES / "reclame-meta-bun.md"))
        self.assertEqual(cod, 1, f"fără --reclame trebuia semnal SEO:\n{iesire}")
        self.assertIn("titlu_eticheta", iesire)

    def test_articol_cu_reclame_pastreaza_seo_pe_titlu(self):
        """B1: doar fișierul CU etichete sare SEO-ul (`elemente > 0`). Un
        articol rulat din greșeală cu `--reclame` (`elemente == 0`) se
        comportă ca înainte — titlul-șablon tot e semnalat."""
        cod, iesire = ruleaza_stdin_cu_flags(
            "verifica.py",
            "# Ghidul suprem pentru centrale termice\n\nUn paragraf despre montaj.",
            "--reclame")
        self.assertIn("titlu_sablon", iesire,
                      f"SEO-ul de titlu a fost ascuns greșit:\n{iesire}")


class TestRitm(unittest.TestCase):

    def test_text_uniform_e_semnalat(self):
        cod, iesire = ruleaza("check-ritm.py", str(FIXTURES / "pereche-inainte.md"))
        self.assertEqual(cod, 1)
        self.assertIn("ritm_uniform", iesire)
        self.assertIn("fraze_egale", iesire)

    def test_raportul_ritm_nu_are_indici_de_linie(self):
        for script, flags in (("check-ritm.py", ()),
                              ("verifica.py", ("--fara-seo",))):
            cod, iesire = ruleaza(script, str(FIXTURES / "pereche-inainte.md"),
                                  *flags)
            self.assertEqual(cod, 1, f"{script}: {iesire}")
            metrici = [l for l in iesire.splitlines()
                       if l.startswith("metrici|")]
            semnale = [l for l in iesire.splitlines()
                       if "|incredere=" in l]
            self.assertTrue(metrici, f"{script}: lipsesc liniile metrici")
            self.assertTrue(semnale, f"{script}: lipsesc liniile de semnal")
            self.assertTrue(all("|L" not in l for l in metrici + semnale),
                            f"{script}: formatul ritmului nu folosește L<n>\n{iesire}")

    def test_text_variat_nu_e_semnalat(self):
        cod, iesire = ruleaza("check-ritm.py", str(FIXTURES / "bun-articol.md"))
        self.assertEqual(cod, 0, f"proza umana semnalata gresit:\n{iesire}")

    def test_rescrierea_iese_din_zona_uniforma(self):
        """Perechea inainte/dupa: rescrierea trebuie sa scoata textul din zona
        semnalata, nu sa atinga un multiplu de CV. Un prag de tip «CV-ul se
        dubleaza» ar premia taierea frazelor la intamplare — exact ce nu vrem."""
        def cv(fisier):
            _, iesire = ruleaza("check-ritm.py", str(FIXTURES / fisier))
            linie = next(l for l in iesire.splitlines() if l.startswith("metrici|fraze"))
            return float(linie.split("cv=")[1].split("|")[0])
        self.assertLess(cv("pereche-inainte.md"), 0.16, "fixture-ul inainte nu mai e uniform")
        self.assertGreater(cv("pereche-dupa.md"), 0.22,
                           "rescrierea a ramas in zona nedecisa")

    def test_capcana_concluziei(self):
        cod, iesire = ruleaza("check-ritm.py", str(FIXTURES / "pereche-inainte.md"))
        self.assertIn("capcana_concluziei", iesire)

    def test_text_scurt_nu_da_verdict(self):
        cod, iesire = ruleaza_stdin("check-ritm.py", "O propozitie. Si inca una.")
        self.assertEqual(cod, 0)
        self.assertIn("prea scurt", iesire)


class TestModelisme(unittest.TestCase):

    def test_pleonasm_detectat_cu_sugestie(self):
        cod, iesire = ruleaza_stdin("check-modelisme.py",
                                    "A avut o hemoragie de sânge severă.")
        self.assertEqual(cod, 1)
        self.assertIn("pleonasm_etimologic", iesire)
        self.assertIn("→ hemoragie", iesire)

    def test_text_curat_trece(self):
        cod, iesire = ruleaza("check-modelisme.py", str(FIXTURES / "bun-articol.md"))
        self.assertEqual(cod, 0, f"text curat semnalat gresit:\n{iesire}")

    def test_paronimia_e_informativa_nu_eroare(self):
        """Ambele cuvinte sunt folosite corect aici. Scriptul vede coaparitia,
        nu sensul, deci raporteaza `minor` si nu blocheaza livrarea (exit 0)."""
        cod, iesire = ruleaza_stdin("check-modelisme.py",
                                    "Un savant eminent a anuntat un pericol iminent.")
        self.assertEqual(cod, 0, f"paronimia corecta a blocat livrarea:\n{iesire}")
        self.assertIn("minor|paronimie", iesire)
        self.assertIn("eminent=remarcabil", iesire)

    def test_paronimia_nu_intra_in_scor(self):
        cod, iesire = ruleaza_stdin_cu_flags(
            "check-modelisme.py",
            "Un savant eminent a anuntat un pericol iminent.", "--scor")
        self.assertIn("scor_automat=0/4", iesire)

    def test_pleonasmul_nu_sare_granita_de_propozitie(self):
        """Regresie: fereastra de 80 de caractere prindea doua clauze diferite."""
        cod, iesire = ruleaza_stdin(
            "check-modelisme.py",
            "Hemoragia a fost oprita in zece minute, dar pacientul pierduse "
            "deja o cantitate mare de sange.")
        self.assertEqual(cod, 0, f"constructie corecta semnalata:\n{iesire}")

    def test_ortografia_corecta_a_unui_cuvant_nu_e_pleonasm(self):
        cod, iesire = ruleaza_stdin(
            "check-modelisme.py",
            "Elevii invata ortografia corecta a cuvintelor cu diftong.")
        self.assertEqual(cod, 0, f"uz didactic normal semnalat:\n{iesire}")

    def test_ortografie_corecta_nud_ramane_pleonasm(self):
        cod, iesire = ruleaza_stdin("check-modelisme.py",
                                    "Textul are o ortografie corecta.")
        self.assertEqual(cod, 1)
        self.assertIn("pleonasm_etimologic", iesire)

    def test_fara_diacritice_e_prins(self):
        cod, iesire = ruleaza_stdin("check-modelisme.py",
                                    "Mijloacele mass-media au relatat totul.")
        self.assertEqual(cod, 1)
        self.assertIn("pleonasm", iesire)

    def test_fals_pozitive_reparate(self):
        """Regresie: 'caut sa adopt' si 'de aceea' erau semnalate desi sunt corecte."""
        cod, iesire = ruleaza_stdin(
            "check-modelisme.py",
            "Caut să adopt un câine. De aceea am venit abia acum la adăpost.")
        self.assertEqual(cod, 0, f"text corect semnalat:\n{iesire}")


class TestVerifica(unittest.TestCase):

    def test_agrega_scorurile(self):
        cod, iesire = ruleaza("verifica.py", str(FIXTURES / "rau-cu-diacritice.md"))
        self.assertEqual(cod, 1)
        self.assertIn("== tipare AI", iesire)
        self.assertIn("scor_automat=", iesire)
        self.assertIn("/13", iesire)

    def test_text_curat_da_exit_0(self):
        cod, iesire = ruleaza("verifica.py", str(FIXTURES / "bun-articol.md"))
        self.assertEqual(cod, 0, f"text curat semnalat:\n{iesire}")
        self.assertIn("0 semnale automate", iesire)
        self.assertIn("de evaluat manual", iesire,
                      "raportul curat nu trebuie sa incurajeze livrarea imediata")

    def test_ordinea_flag_uri_si_fisier_nu_conteaza(self):
        cod, iesire = ruleaza("verifica.py", "--fara-seo", "--human-voice",
                              str(FIXTURES / "bun-articol.md"))
        self.assertEqual(cod, 0,
                         f"flag-urile inaintea fisierului au stricat input-ul:\n{iesire}")
        self.assertIn("AI_PATTERN_SCORE=", iesire)

    def test_prag_inaintea_fisierului_nu_confunda_valoarea_cu_inputul(self):
        cod, iesire = ruleaza("verifica.py", "--prag", "5",
                              str(FIXTURES / "bun-articol.md"))
        self.assertEqual(cod, 0, f"--prag inaintea fisierului a stricat input-ul:\n{iesire}")

    def test_lipsa_fisierului_e_eroare_de_input(self):
        r = subprocess.run(
            [sys.executable, str(SCRIPTS / "verifica.py"), "--fara-seo"],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("eroare", r.stderr)

    def test_json_e_valid_si_are_sugestii(self):
        import json
        cod, iesire = ruleaza_stdin_cu_flags("verifica.py", "Asta face sens.", "--json")
        date = json.loads(iesire)
        self.assertEqual(cod, 1)
        self.assertEqual(date["scor_maxim"], 13)
        romgleza = [t for t in date["tipare"] if t["categorie"] == "romgleza"]
        self.assertTrue(romgleza)
        self.assertEqual(romgleza[0]["sugestie"], "are sens")

    def test_fara_seo_sare_verificarea_seo(self):
        text = "# Unu\n\ntext\n\n# Doi\n\ntext"  # doua H1 = problema SEO
        cod_cu, iesire_cu = ruleaza_stdin("verifica.py", text)
        self.assertIn("heading", iesire_cu)
        cod_fara, iesire_fara = ruleaza_stdin_cu_flags("verifica.py", text, "--fara-seo")
        self.assertNotIn("heading|", iesire_fara)

    def test_fara_seo_sare_si_verificarile_de_titlu(self):
        text = "# Ghidul suprem pentru centrale termice\n\nUn paragraf."
        _, iesire_cu = ruleaza_stdin("verifica.py", text)
        self.assertIn("titlu_sablon", iesire_cu)
        _, iesire_fara = ruleaza_stdin_cu_flags("verifica.py", text, "--fara-seo")
        self.assertNotIn("titlu_sablon", iesire_fara)

    def test_json_seo_are_severitate(self):
        import json
        text = "# Unu\n\ntext\n\n# Doi\n\ntext"
        cod, iesire = ruleaza_stdin_cu_flags("verifica.py", text, "--json")
        date = json.loads(iesire)
        self.assertEqual(cod, 1)
        self.assertTrue(date["seo"])
        self.assertIn("severitate", date["seo"][0])
        self.assertEqual(date["seo"][0]["severitate"], "important")

    def test_scor_compact(self):
        cod, iesire = ruleaza_stdin_cu_flags(
            "verifica.py", "Un text scurt si cuminte despre nimic.", "--scor")
        self.assertIn("scor_automat=0/13", iesire)
        self.assertEqual(cod, 0)

    def test_fara_seo_raporteaza_sedila(self):
        """Regresie A2: sedila se verifică mereu, indiferent de --fara-seo."""
        cod, iesire = ruleaza_stdin_cu_flags(
            "verifica.py", "Acesta eşte textul cu ţară.", "--fara-seo")
        self.assertEqual(cod, 1, f"sedila trecută nedetectată:\n{iesire}")
        self.assertIn("critic|sedila", iesire)

    def test_fara_seo_pe_text_curat_da_exit_0(self):
        cod, iesire = ruleaza_stdin_cu_flags(
            "verifica.py", "Un text scurt si cuminte despre nimic.", "--fara-seo")
        self.assertEqual(cod, 0, f"text curat semnalat:\n{iesire}")

    def test_fisier_non_utf8_e_eroare_de_input(self):
        """Regresie A8+I1: bytes non-UTF-8 → exit 2 cu `eroare:` pe stderr,
        fără traceback, pe toate cele 7 scripturi (exit 1 = semnale,
        exit 2 = eroare de input)."""
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            f.write(b"salut \xe9\n")
            cale = f.name
        try:
            scripturi = ("verifica.py", "check-tipare.py", "check-ritm.py",
                         "check-modelisme.py", "check-seo.py",
                         "check-human-voice.py", "check-reclame.py")
            for script in scripturi:
                cod, stdout, stderr = ruleaza_tot(script, cale)
                self.assertEqual(cod, 2,
                                 f"{script}: stdout:\n{stdout}\nstderr:\n{stderr}")
                self.assertIn("eroare", stderr, script)
                self.assertNotIn("Traceback", stdout + stderr, script)
        finally:
            Path(cale).unlink()

    def test_stdin_non_utf8_e_eroare_determinista(self):
        """I2: stdin se decodează strict din buffer (`utf-8`), nu prin
        `sys.stdin.read()` cu surrogateescape — intrarea invalidă dă exit 2
        identic indiferent de locale."""
        import os
        for locale in ("C", "C.UTF-8"):
            env = dict(os.environ)
            env["LC_ALL"] = locale
            r = subprocess.run(
                [sys.executable, str(SCRIPTS / "verifica.py"), "-"],
                input=b"salut \xe9\n", capture_output=True, env=env)
            stdout = r.stdout.decode("utf-8", errors="replace")
            stderr = r.stderr.decode("utf-8", errors="replace")
            self.assertEqual(r.returncode, 2,
                             f"LC_ALL={locale}: stdout:\n{stdout}\nstderr:\n{stderr}")
            self.assertIn("eroare", stderr, f"LC_ALL={locale}")
            self.assertNotIn("Traceback", stdout + stderr, f"LC_ALL={locale}")

    def test_flag_cu_valoare_lipsa_da_exit_2(self):
        """I1: `--platform`/`--brand`/`--prag` fără valoare → exit 2 cu
        `eroare:`, nu IndexError + traceback. În verifica.py (toate trei)
        și check-reclame.py (flag-urile lui cu valoare)."""
        cazuri = ([("verifica.py", f) for f in ("--platform", "--brand", "--prag")] +
                  [("check-reclame.py", f) for f in ("--platform", "--brand")] +
                  [("check-tipare.py", "--prag"),
                   ("check-modelisme.py", "--prag")])
        for script, flag in cazuri:
            cod, stdout, stderr = ruleaza_tot(script, "-", flag, text="Text scurt.")
            self.assertEqual(cod, 2,
                             f"{script} {flag}: stdout:\n{stdout}\nstderr:\n{stderr}")
            self.assertIn("eroare", stderr, f"{script} {flag}")
            self.assertNotIn("Traceback", stdout + stderr, f"{script} {flag}")

    def test_flag_necunoscut_da_exit_2_si_mesaj_exact(self):
        scripturi = ("verifica.py", "check-tipare.py", "check-modelisme.py",
                     "check-ritm.py", "check-seo.py", "check-human-voice.py",
                     "check-reclame.py")
        for script in scripturi:
            for argumente in (("-", "--x"), ("--x", "-")):
                cod, stdout, stderr = ruleaza_tot(
                    script, *argumente, text="Text scurt.")
                self.assertEqual(cod, 2,
                                 f"{script} {argumente}: stdout:\n{stdout}\nstderr:\n{stderr}")
                self.assertIn("eroare: optiune necunoscuta: --x", stderr, script)

    def test_argument_pozitional_in_plus_da_exit_2(self):
        for script in ("verifica.py", "check-tipare.py", "check-modelisme.py",
                       "check-ritm.py", "check-seo.py", "check-human-voice.py",
                       "check-reclame.py"):
            cod, stdout, stderr = ruleaza_tot(script, "-", "alt.md", text="Text scurt.")
            self.assertEqual(cod, 2,
                             f"{script}: stdout:\n{stdout}\nstderr:\n{stderr}")
            self.assertIn("eroare", stderr, script)

    def test_optiunile_pot_sta_inaintea_fisierului(self):
        cazuri = (
            ("verifica.py", ("--fara-seo", "--scor", "-"), "Text scurt."),
            ("check-tipare.py", ("--scor", "-"), "Text scurt."),
            ("check-modelisme.py", ("--scor", "-"), "Text scurt."),
            ("check-ritm.py", ("--scor", "-"), "Text scurt."),
            ("check-seo.py", ("-",), "# Titlu\n\nUn text scurt."),
            ("check-human-voice.py", ("--json", "-"), "Text scurt."),
            ("check-reclame.py", ("--platform", "meta", "-"), "Text: Cafea."),
        )
        for script, argumente, text in cazuri:
            cod, stdout, stderr = ruleaza_tot(script, *argumente, text=text)
            self.assertNotEqual(cod, 2,
                                f"{script} {argumente}: stdout:\n{stdout}\nstderr:\n{stderr}")

    def test_cod_mort_nefolosit_eliminat(self):
        ritm = (SCRIPTS / "check-ritm.py").read_text(encoding="utf-8")
        reclame = (SCRIPTS / "check-reclame.py").read_text(encoding="utf-8")
        self.assertNotIn("DEV_VARIATA", ritm)
        self.assertNotIn("ORDINE =", reclame)

    def test_construieste_lexicon_flag_fara_valoare_da_exit_2(self):
        for flag in ("--unmunch", "--out"):
            cod, stdout, stderr = ruleaza_tot(
                "construieste-lexicon.py", "dummy.dic", "dummy.aff", flag)
            self.assertEqual(cod, 2, f"{flag}: stdout:\n{stdout}\nstderr:\n{stderr}")
            self.assertIn("eroare", stderr, flag)
            self.assertIn(flag, stderr, flag)
            self.assertNotIn("Traceback", stdout + stderr, flag)


class TestHumanVoice(unittest.TestCase):

    def test_cazurile_rele_sunt_semnalate(self):
        cod, iesire = ruleaza("check-human-voice.py",
                              str(FIXTURES / "human-voice-rau.md"))
        self.assertEqual(cod, 1)
        for categorie in ("filler", "promotional", "metafora_copywriter",
                          "punchline"):
            self.assertIn(categorie, iesire)
        self.assertIn("AI_PATTERN_SCORE=11/30", iesire)
        self.assertIn("STATUS=REWRITE", iesire)

    def test_textul_curat_trece(self):
        cod, iesire = ruleaza("check-human-voice.py",
                              str(FIXTURES / "human-voice-curat.md"))
        self.assertEqual(cod, 0, iesire)
        self.assertIn("AI_PATTERN_SCORE=0/30", iesire)
        self.assertIn("STATUS=PASS", iesire)

    def test_metafora_literara_legitima_nu_e_prinsa(self):
        cod, iesire = ruleaza("check-human-voice.py",
                              str(FIXTURES / "human-voice-metafora-legitima.md"))
        self.assertEqual(cod, 0, iesire)
        self.assertNotIn("metafora_copywriter", iesire)

    def test_autobiografia_cu_reper_nu_e_prinsa(self):
        cod, iesire = ruleaza("check-human-voice.py",
                              str(FIXTURES / "human-voice-autobiografie.md"))
        self.assertEqual(cod, 0, iesire)
        self.assertNotIn("autobiografie_nesustinuta", iesire)
        cod, iesire = ruleaza_stdin("check-human-voice.py",
                                    "Din experiența mea, munca se învață greu.")
        self.assertEqual(cod, 1)
        self.assertIn("autobiografie_nesustinuta", iesire)

    def test_contaminarea_si_placeholderul_sunt_blocere(self):
        cod, iesire = ruleaza("check-human-voice.py",
                              str(FIXTURES / "human-voice-contaminare.md"))
        self.assertEqual(cod, 1)
        self.assertIn("contaminare", iesire)
        self.assertIn("placeholder", iesire)
        self.assertIn("STATUS=REWRITE", iesire)
        self.assertIn("CONTAMINATION_FOUND=YES", iesire)
        self.assertIn("HUMAN_VOICE_BLOCKERS=contaminare,placeholder", iesire)

    def test_prompt_si_rolurile_de_conversatie(self):
        for text in ("Am primit un răspuns prompt de la service.",
                     "System: Windows 11",
                     "User: admin"):
            cod, iesire = ruleaza_stdin("check-human-voice.py", text)
            self.assertEqual(cod, 0, f"{text!r} semnalat greșit:\n{iesire}")
            self.assertNotIn("|contaminare|", iesire, text)
        for text in ("Prompt: scrie un email.",
                     "Promptul de mai sus spune altceva.",
                     "Promptul inițial rămâne valabil.",
                     "Promptul tău nu se vede.",
                     "System: You are a helpful assistant.",
                     "System: ești un asistent util.",
                     "User: bună\nSystem: Windows 11"):
            cod, iesire = ruleaza_stdin("check-human-voice.py", text)
            self.assertEqual(cod, 1, f"{text!r} neprins:\n{iesire}")
            self.assertIn("|J|contaminare|", iesire, text)

    def test_verifica_pastreaza_scorul_si_adauga_human_voice_json(self):
        import json
        cod, iesire = ruleaza_stdin_cu_flags(
            "verifica.py", "assistant: [DE COMPLETAT: nume]", "--human-voice", "--json")
        date = json.loads(iesire)
        self.assertEqual(cod, 1)
        self.assertEqual(date["scor_maxim"], 13)
        self.assertEqual(date["human_voice"]["ai_pattern_maxim"], 30)
        self.assertEqual(date["human_voice"]["STATUS"], "REWRITE")
        self.assertEqual(date["human_voice"]["CONTAMINATION_FOUND"], "YES")
        self.assertEqual(date["human_voice"]["blockers"],
                         ["contaminare", "placeholder"])

    def test_variantele_din_feedback_sunt_acoperite(self):
        cazuri = {
            "Hai să începem.": ("A", "filler"),
            "Să lămurim un lucru.": ("A", "filler"),
            "Merită menționat faptul că plouă.": ("A", "filler"),
            "Ține minte regula.": ("A", "filler"),
            "În esență, e simplu.": ("F", "concluzie_redundanta"),
            "Răspunsul se vede singur.": ("F", "concluzie_redundanta"),
            "Regretele devin scumpe.": ("B", "punchline"),
            "Prompt: scrie un rezumat.": ("J", "contaminare"),
            '{"prompt": "rescrie"}': ("J", "contaminare"),
            "[PLACEHOLDER]": ("J", "placeholder"),
            "ACESTA ESTE UN TITLU CAPS.": ("J", "caps"),
        }
        for text, (categorie, subcategorie) in cazuri.items():
            cod, iesire = ruleaza_stdin("check-human-voice.py", text)
            self.assertEqual(cod, 1, text)
            self.assertIn(f"|{categorie}|{subcategorie}|", iesire, text)

    def test_pragurile_de_status_si_blocker_override(self):
        # A (2) + B (3) = 5: PASS.
        _, iesire = ruleaza_stdin("check-human-voice.py",
                                  "Hai să. Asta e tot ce contează.")
        self.assertIn("AI_PATTERN_SCORE=5/30", iesire)
        self.assertIn("STATUS=PASS", iesire)
        # A (2) + C (3) + F (3) = 8: EDITED.
        _, iesire = ruleaza_stdin(
            "check-human-voice.py",
            "Hai să. Busola ta arată drumul. Pe scurt, alegi simplu.")
        self.assertIn("AI_PATTERN_SCORE=8/30", iesire)
        self.assertIn("STATUS=EDITED", iesire)
        # J=3 ar intra numeric la PASS, dar contaminarea forțează REWRITE.
        _, iesire = ruleaza_stdin("check-human-voice.py", "assistant: salut")
        self.assertIn("AI_PATTERN_SCORE=3/30", iesire)
        self.assertIn("STATUS=REWRITE", iesire)
        # CAPS rămâne un semnal J, fără greutate suplimentară.
        _, iesire = ruleaza_stdin("check-human-voice.py", "ACESTA ESTE UN TITLU CAPS.")
        self.assertIn("|J|caps|", iesire)
        self.assertIn("AI_PATTERN_SCORE=0/30", iesire)
        self.assertIn("STATUS=PASS", iesire)


class TestIgienaTiparelor(unittest.TestCase):
    """Tiparele din CATEGORII ruleaza pe text pliat — diacriticele din regex
    sunt ramuri moarte care nu se potrivesc niciodata."""

    DIACRITICE = set("ăâîșțĂÂÎȘȚşţŞŢ")

    def _verifica_modul(self, nume_script):
        import importlib.util
        cale = SCRIPTS / nume_script
        spec = importlib.util.spec_from_file_location(
            nume_script.replace("-", "_").replace(".py", ""), cale)
        modul = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(SCRIPTS))
        try:
            spec.loader.exec_module(modul)
        finally:
            sys.path.remove(str(SCRIPTS))
        for categorie, (_sev, tipare) in modul.CATEGORII.items():
            for intrare in tipare:
                tipar = intrare[0]
                gasite = self.DIACRITICE & set(tipar)
                self.assertFalse(
                    gasite,
                    f"{nume_script}:{categorie}: diacritice moarte {gasite} in {tipar!r}")

    def test_check_tipare_fara_diacritice(self):
        self._verifica_modul("check-tipare.py")

    def test_check_modelisme_fara_diacritice(self):
        self._verifica_modul("check-modelisme.py")


class TestDriftGuard(unittest.TestCase):
    """Expresiile interzise promise in SKILL.md trebuie sa fie prinse de
    detectorul potrivit — altfel documentatia si scriptul au divergat.

    Corpul trece prin check-tipare.py. Titlurile-șablon („ghidul suprem",
    „tot ce trebuie să știi") sunt prinse de check-seo.py, și doar în titlu.
    """

    EXPRESII = [
        "În concluzie, asta e tot.",
        "Trăim în era digitală.",
        "Este important de menționat că plouă.",
        # M8: regex-ul cere „că" (opțional „faptul că") — forma izolată
        # „Merită subliniat" nu e detectabilă și nu trebuie pretinsă.
        "Merită subliniat faptul că plouă tare azi.",
        "Compania are o abordare holistică.",
        "Oferim o multitudine de servicii.",
        "Asta face sens pentru noi.",
        "Vrem să adresăm această problemă rapid.",
        "Mai mult decât atât, e ieftin.",
    ]

    # Titlurile-șablon promise la Interzis sunt prinse de titlu_sablon,
    # doar dacă apar în titlu — nu în corp.
    EXPRESII_TITLU = [
        "# Ghidul suprem pentru centrale termice\n\nUn paragraf despre montaj.",
        "# Tot ce trebuie să știi despre pompe de căldură\n\nUn paragraf despre montaj.",
    ]

    def test_expresiile_din_skill_sunt_acoperite(self):
        for text in self.EXPRESII:
            cod, iesire = ruleaza_stdin("check-tipare.py", text)
            self.assertEqual(
                cod, 1, f"expresie interzisa neprinsă: {text!r}\n{iesire}")

    def test_titlurile_sablon_din_skill_sunt_acoperite(self):
        for text in self.EXPRESII_TITLU:
            cod, iesire = ruleaza_stdin("check-seo.py", text)
            self.assertEqual(
                cod, 1, f"titlu-șablon neprins: {text!r}\n{iesire}")
            self.assertIn("titlu_sablon", iesire, text)

    # Restul listei Interzis e pe densitate (la_aglomerare): o apariție
    # izolată tace intenționat, repetiția declanșează pragul
    # (vezi _comun.PRAG_DENSITATE_IMPLICIT și A4 în PLAN-audit-skill.md).
    EXPRESII_DENSITATE = [
        ("Prin urmare, lucrarea merge bine și rezultatul e clar.", "structura"),
        ("Totodată, lucrarea merge bine și rezultatul e clar.", "structura"),
        ("De asemenea, lucrarea merge bine și rezultatul e clar.", "structura"),
        ("Un rezultat impresionant pentru lucrarea noastră de laborator.",
         "vocabular_corporatist"),
        ("Am primit o serie de sesizări de la cititori atenți.",
         "cuantificari_vagi"),
        ("Este posibil ca lucrarea să întârzie o săptămână întreagă.",
         "hedging"),
        ("S-ar putea ca lucrarea să întârzie o săptămână întreagă.",
         "hedging"),
    ]

    def _text_dens(self, propozitie):
        return ((propozitie + " ") * 8
                + ("Vremea era bună și drumul lung. " * 20))

    def test_expresiile_cu_prag_sunt_prinse_la_repetitie(self):
        for propozitie, categorie in self.EXPRESII_DENSITATE:
            cod, iesire = ruleaza_stdin(
                "check-tipare.py", self._text_dens(propozitie))
            self.assertEqual(
                cod, 1,
                f"expresie neprinsă la repetiție: {propozitie!r}\n{iesire}")
            self.assertIn(categorie, iesire, propozitie)

    def test_o_aparitie_izolata_de_hedging_nu_declanseaza_prag(self):
        """Comportament intenționat: o singură apariție sub pragul de
        densitate nu apare în raport."""
        text = ("Este posibil ca lucrarea să întârzie. "
                + "Vremea era bună și drumul lung. " * 60)
        cod, iesire = ruleaza_stdin("check-tipare.py", text)
        self.assertNotIn("hedging", iesire,
                         f"o apariție izolată a fost semnalată:\n{iesire}")


class TestGenuriLegitime(unittest.TestCase):
    """Text formal si literar corect nu trebuie stricat de detectoare.

    Fixture-urile contin deliberat constructiile pe care le detectam — „constituie"
    de trei ori in cel juridic, „acest aspect"/„aceasta abordare"/„acest lucru" in
    cel academic, repetitie intentionata si dialog in cel literar. Un fixture care
    le evita n-ar demonstra nimic.

    Invariantul: detectoarele de continut (tipare, modelisme) tac. Familiile pot
    raporta `minor` — asta e rolul lor, semnal de recitire fara consecinta. Ritmul
    poate raporta: pragurile lui vin din corpusuri englezesti si dau fals pozitiv
    pe registru formal, motiv pentru care nu blocheaza livrarea (vezi
    `references/limba/scoring-checklist.md` §2).
    """

    GENURI = ("legit-juridic.md", "legit-academic.md", "legit-literar.md")

    def test_detectoarele_de_continut_tac(self):
        for fixture in self.GENURI:
            cod, iesire = ruleaza("verifica.py", str(FIXTURES / fixture), "--fara-seo")
            linie = next(l for l in iesire.splitlines() if l.startswith("scor_automat"))
            self.assertIn("tipare=0/6", linie, f"{fixture}: {iesire}")
            self.assertIn("modelisme=0/4", linie, f"{fixture}: {iesire}")

    def test_nicio_eroare_critica(self):
        """I4: legit-* ies cu 1 intenționat (semnale minore de familie) —
        criteriul e zero linii `critic|`/`important|`, nu exit 0."""
        for fixture in self.GENURI:
            cod, iesire = ruleaza("verifica.py", str(FIXTURES / fixture), "--fara-seo")
            grave = [l for l in iesire.splitlines()
                     if l.startswith(("critic|", "important|"))]
            self.assertEqual(grave, [], f"{fixture}: text legitim semnalat ca eroare")

    def test_familiile_raporteaza_fara_sa_penalizeze(self):
        """Juridicul foloseste «constituie» de trei ori, academicul are trei
        referinte pronominale. Ambele se raporteaza, niciuna nu costa un punct."""
        for fixture, categorie in (("legit-juridic.md", "copula_evitata"),
                                   ("legit-academic.md", "referinta_vaga")):
            cod, iesire = ruleaza("verifica.py", str(FIXTURES / fixture), "--fara-seo")
            self.assertIn(f"minor|{categorie}", iesire, f"{fixture}: {iesire}")
            linie = next(l for l in iesire.splitlines() if l.startswith("scor_automat"))
            self.assertIn("tipare=0/6", linie,
                          f"{fixture}: familia a ajuns in scor")

    def test_proza_literara_ramane_intacta(self):
        """Repetitie intentionata, paralelism si dialog cu linie de pauza —
        niciunul nu e tipar de model. Criteriul e I4 (zero linii grave),
        nu exit 0."""
        cod, iesire = ruleaza("verifica.py", str(FIXTURES / "legit-literar.md"),
                              "--fara-seo")
        grave = [l for l in iesire.splitlines()
                 if l.startswith(("critic|", "important|"))]
        self.assertEqual(grave, [], f"proza literara semnalata grav:\n{iesire}")


class TestVechimeLimitePlatforme(unittest.TestCase):
    """Limitele platformelor se schimbă: data verificării din `platforme.md` trebuie
    să existe, iar peste 6 luni primim avertisment (nu eșec: nu blocăm CI pentru
    trecerea timpului)."""

    def test_data_verificarii_exista_si_nu_e_in_viitor(self):
        text = (RADACINA / "references" / "reclame" / "platforme.md").read_text(
            encoding="utf-8")
        antet = " ".join(text.splitlines()[:8])
        date_gasite = [date.fromisoformat(d)
                       for d in re.findall(r"\b(\d{4}-\d{2}-\d{2})\b", antet)]
        self.assertTrue(date_gasite, "platforme.md: lipsește data verificării în antet")
        self.assertLessEqual(max(date_gasite), date.today() + timedelta(days=1),
                             "data verificării e în viitor")
        cea_mai_veche = min(date_gasite)
        if date.today() - cea_mai_veche > timedelta(days=183):
            warnings.warn(
                f"platforme.md: limitele au fost verificate ultima oară la {cea_mai_veche}; "
                "reverifică sursele oficiale și actualizează data",
                stacklevel=1)

    def test_platforme_documenteaza_plafoanele_meta_neverificate(self):
        text = (RADACINA / "references" / "reclame" / "platforme.md").read_text(
            encoding="utf-8")
        self.assertIn("limita neverificata oficial", text)
        self.assertIn("important", text)
        self.assertIn("critic", text)


class TestTrimiteriDocumentatie(unittest.TestCase):
    """Trimiterile din SKILL.md si references/ trebuie sa duca undeva.

    Un agent care urmeaza o trimitere moarta fie se blocheaza, fie inventeaza
    continutul fisierului lipsa. Clasa asta de bug a aparut de doua ori: dupa
    spargerea lui `seo-geo.md` in references/seo/, si dupa renumerotarea
    sectiunilor SEO (trimiteri ramase la §8, §11).
    """

    # Fisiere ale proiectului utilizatorului sau exemple de nume, nu fisiere
    # ale skill-ului: nu au cum sa existe aici.
    EXTERNE = {"CLAUDE.md", "AGENTS.md", "README.md",
               "BRIEF.md", "CONTEXT.md", "brand.md"}

    def _surse(self):
        cai = [RADACINA / "SKILL.md"]
        cai.extend(sorted((RADACINA / "references").rglob("*.md")))
        return cai

    def _rezolva(self, sursa, referinta):
        """Intai relativ la fisierul sursa, apoi la radacina, apoi dupa nume.

        Cautarea dupa nume e deliberata: skill-ul foloseste peste tot nume nude
        („incarca `core.md`"), iar un agent le rezolva la fel — cauta fisierul
        cu numele ala in skill.
        """
        for candidat in ((sursa.parent / referinta).resolve(),
                         (RADACINA / referinta).resolve()):
            if candidat.exists():
                return candidat
        nume = Path(referinta).name
        return next((f for f in RADACINA.rglob(nume) if ".git" not in f.parts), None)

    def test_fisierele_referite_exista(self):
        import re
        tipar = re.compile(r"`([\w./-]+\.md)`")
        lipsa = []
        for sursa in self._surse():
            for referinta in tipar.findall(sursa.read_text(encoding="utf-8")):
                if Path(referinta).name in self.EXTERNE:
                    continue
                if self._rezolva(sursa, referinta) is None:
                    lipsa.append(f"{sursa.relative_to(RADACINA)} -> {referinta}")
        self.assertEqual(lipsa, [], "trimiteri catre fisiere inexistente:\n" +
                         "\n".join(lipsa))

    def test_sectiunile_referite_exista(self):
        """`fisier.md` §N trebuie sa aiba un heading care incepe cu N."""
        import re
        tipar = re.compile(r"`([\w./-]+\.md)`\s*(?:,\s*)?§([\w.]+)")
        headinguri = re.compile(r"^#{1,6}\s+(\S+)", re.MULTILINE)
        lipsa = []
        for sursa in self._surse():
            text = sursa.read_text(encoding="utf-8")
            for referinta, sectiune in tipar.findall(text):
                if Path(referinta).name in self.EXTERNE:
                    continue
                tinta = self._rezolva(sursa, referinta)
                if tinta is None:
                    continue  # raportat de testul de mai sus
                etichete = {e.rstrip(".") for e in
                            headinguri.findall(tinta.read_text(encoding="utf-8"))}
                # „§1.1-1.5" trimite la un interval — verifica primul capat.
                capat = sectiune.split("-")[0].rstrip(".")
                if capat not in etichete:
                    lipsa.append(f"{sursa.relative_to(RADACINA)} -> {referinta} §{sectiune}")
        self.assertEqual(lipsa, [], "trimiteri catre sectiuni inexistente:\n" +
                         "\n".join(lipsa))

    def test_fisierele_din_references_sunt_toate_rutate(self):
        """Un fisier pe care SKILL.md nu-l pomeneste nu va fi incarcat niciodata."""
        skill = (RADACINA / "SKILL.md").read_text(encoding="utf-8")
        orfane = [f.name for f in (RADACINA / "references").rglob("*.md")
                  if f.name not in skill]
        self.assertEqual(orfane, [], f"fisiere nereferite in SKILL.md: {orfane}")

    def test_manualul_cli_are_rutare_conditionata(self):
        skill = (RADACINA / "SKILL.md").read_text(encoding="utf-8")
        scripts = skill.split("## scripts/", 1)[1]
        rutare = scripts.split("### Manual CLI — încărcare condiționată", 1)[1]
        rutare = " ".join(rutare.split("### Cum citești raportul", 1)[0].split())
        self.assertIn("references/limba/cli-verificare.md", rutare)
        self.assertIn("înainte", rutare)
        self.assertIn("Nu încărca manualul", rutare)

    def test_modurile_ruteaza_referintele_inainte_de_folosire(self):
        skill = (RADACINA / "SKILL.md").read_text(encoding="utf-8")
        moduri = skill.split("## Moduri", 1)[1].split("## Profil de voce", 1)[0]
        audit = moduri.split("- **audit**", 1)[1].split("- **editare**", 1)[0]
        self.assertLess(audit.index("scripts/verifica.py"),
                        audit.index("references/"))
        self.assertIn("doar ce-ți trebuie", audit)
        human_voice = moduri.split("- **human-voice**", 1)[1]
        self.assertIn("references/limba/human-voice-validator.md", human_voice)
        self.assertIn("Nu rescrie", human_voice)

    def test_scrierea_conditioneaza_referintele_si_sare_seo_la_literar(self):
        skill = (RADACINA / "SKILL.md").read_text(encoding="utf-8")
        flux = skill.split("## Fluxul de lucru", 1)[1]
        load = flux.split("1. **LOAD**", 1)[1].split("2. **CONTRACT**", 1)[0]
        self.assertIn("references/limba/anti-tipare-ai.md", load)
        self.assertIn("references/limba/exemple-voce.md", load)
        self.assertIn("text pur literar", load)
        self.assertIn("sari peste partea SEO", load)
        self.assertIn("references/limba/revizie-contextuala.md", flux)
        self.assertLess(flux.index("references/limba/revizie-contextuala.md"),
                        flux.index("7. **POARTA DE LIVRARE**"))

    def test_rutarea_seo_ramane_specifica_taskului(self):
        skill = (RADACINA / "SKILL.md").read_text(encoding="utf-8")
        rutare = skill.split("## Rutare și structura", 1)[1].split("## scripts/", 1)[0]
        # Rândul implicit de articol/blog încarcă doar titluri, flux și revizie contextuală —
        # NU încarcă automat GEO, keyword research sau SEO tehnic core.
        rand_blog = next(
            (l for l in rutare.splitlines() if "articol simplu / blog" in l), None)
        self.assertIsNotNone(rand_blog, "lipsește rândul implicit de articol/blog")
        for inclus in ("seo/titluri.md", "seo/flux-articol.md",
                       "limba/revizie-contextuala.md", "limba/verbe-potrivite.md"):
            self.assertIn(inclus, rand_blog, f"lipsește din rândul implicit de blog: {inclus}")
        for exclus in ("seo/geo.md", "seo/blog-keyword.md", "seo/core.md", "seo/grounding.md"):
            self.assertNotIn(exclus, rand_blog,
                             f"rândul implicit de blog nu trebuie să încarce {exclus}")
        # Extra-urile au propriile triggere separate și rămân rutate.
        for separat in ("seo/core.md", "seo/blog-keyword.md", "seo/geo.md",
                        "seo/grounding.md", "reclame/platforme.md",
                        "social/README.md", "seo/markup.md", "limba/cli-verificare.md"):
            self.assertIn(separat, rutare, f"lipsește din tabelul de rutare: {separat}")
        self.assertIn("nu e nevoie să citești tot `references/`", skill)

    def test_formatul_ritmului_documenteaza_lipsa_liniilor(self):
        skill = " ".join((RADACINA / "SKILL.md").read_text(encoding="utf-8").split())
        manual = (RADACINA / "references/limba/cli-verificare.md").read_text(
            encoding="utf-8")
        self.assertIn("`ritm` emite `metrici|...` și `<semnal>|incredere=...|detaliu`, fără `L<n>`",
                      skill)
        self.assertIn("`ritm`: `metrici|...` și `<semnal>|incredere=<nivel>|<detaliu>`, fără `L<n>`.",
                      manual)

    def test_skill_ramane_compact_cu_rute_explicite(self):
        skill_path = RADACINA / "SKILL.md"
        skill = skill_path.read_text(encoding="utf-8")
        self.assertLessEqual(skill_path.stat().st_size, 18000,
                             f"SKILL.md depășește bugetul de 18000 bytes: {skill_path.stat().st_size}")
        for ruta in ("editare/rescriere scurtă", "audit", "articol simplu / blog",
                     "reclame/", "social/", "markup.md",
                     "cli-verificare.md", "revizie-contextuala.md", "verbe-potrivite.md"):
            self.assertIn(ruta, skill, f"rută lipsă din SKILL.md: {ruta}")
        # Proiecția markup are prioritate față de verifica.py crud, inclusiv în audit și pe drafturi lungi.
        self.assertIn("inclusiv în modul `audit` și pe drafturi lungi", skill)

    def test_revizie_pe_campuri_si_markup_sunt_documentate(self):
        revizie = (RADACINA / "references/limba/revizie-contextuala.md").read_text(
            encoding="utf-8")
        for termen in ("SEO title", "H1", "meta", "excerpt", "H2", "H3",
                       "SEO title și H1 pot coincide legitim",
                       "nu cere și nu inventa o înlocuire",
                       "context proaspăt", "auto-review", "nu editează markup crud",
                       "doar metadate/heading-uri"):
            self.assertIn(termen, revizie, f"lipsește din revizie-contextuala.md: {termen}")
        markup = (RADACINA / "references/seo/markup.md").read_text(encoding="utf-8")
        for termen in ("check-markup.py", "--mode page|fragment|wp-body",
                       "gutenberg_compatibility", "--fara-seo",
                       "numai în modul `page`",
                       "marcatori de bloc WordPress recunoscuți",
                       "validitatea HTML generală",
                       "versiunea țintă de WordPress",
                       "unverified", "producție"):
            self.assertIn(termen, markup, f"lipsește din markup.md: {termen}")

    def test_manualul_distinge_verdictele_evaluatorului_de_bucketuri(self):
        manual = (RADACINA / "references/limba/cli-verificare.md").read_text(
            encoding="utf-8")
        for valoare in ("eroare", "suspiciune", "pastreaza", "neclar"):
            self.assertIn(f"`{valoare}`", manual)
        for bucket in ("potrivit", "semnal_acceptabil", "escaladat", "ratat",
                       "neclar_ratat", "fals_pozitiv"):
            self.assertIn(f"`{bucket}`", manual)
        self.assertIn("Acestea sunt etichete de intrare, nu bucket-uri.", manual)

    def test_exit2_hunspell_documentat_la_check_cuvinte(self):
        skill = (RADACINA / "SKILL.md").read_text(encoding="utf-8")
        sectiune = skill.split("### Rețeta minimă și contracte critice", 1)[1]
        sectiune = sectiune.split("### Manual CLI", 1)[0]
        self.assertIn("`--sugestii`, exit 2", sectiune)
        self.assertIn("Hunspell sau dicționarul indisponibil/defect", sectiune)

    def test_manualul_cli_documenteaza_exit2_flag_necunoscut_si_severitati(self):
        manual = (RADACINA / "references/limba/cli-verificare.md").read_text(
            encoding="utf-8")
        self.assertIn("optiune necunoscuta", manual)
        self.assertIn("calc_discutabil", manual)
        self.assertIn("limita neverificata oficial", manual)
        self.assertIn("important", manual)

    def test_exemplele_stdin_si_fisier_sunt_alternative_in_blocuri_separate(self):
        import re
        skill = (RADACINA / "SKILL.md").read_text(encoding="utf-8")
        reteta = skill.split("### Rețeta minimă și contracte critice", 1)[1]
        reteta = reteta.split("### Manual CLI", 1)[0]
        manual = (RADACINA / "references/limba/cli-verificare.md").read_text(
            encoding="utf-8")
        exemple = manual.split("## Cum le rulezi", 1)[1]
        exemple = exemple.split("## Cum citești raportul", 1)[0]
        tipar = r"(?s)```bash\s+.*?verifica\.py - <<'TEXT'.*?```\s+sau,.*?```bash\s+.*?verifica\.py drafts/articol\.md.*?```"
        self.assertRegex(reteta, tipar)
        self.assertRegex(exemple, tipar)
        self.assertIn("\n\n### Cum citești raportul", skill)


class TestSeo(unittest.TestCase):

    def test_text_curat_nu_e_semnalat(self):
        cod, iesire = ruleaza("check-seo.py", str(FIXTURES / "bun-articol.md"))
        self.assertEqual(cod, 0, f"articol corect semnalat gresit:\n{iesire}")
        self.assertIn("0 probleme SEO", iesire)

    def test_h1_multiplu(self):
        cod, iesire = ruleaza_stdin("check-seo.py", "# Unu\n\ntext\n\n# Doi\n\ntext")
        self.assertEqual(cod, 1)
        self.assertIn("2 H1", iesire)

    def test_salt_de_nivel(self):
        cod, iesire = ruleaza_stdin("check-seo.py", "# Unu\n\ntext\n\n### Trei\n\ntext")
        self.assertEqual(cod, 1)
        self.assertIn("salt H1->H3", iesire)

    def test_sedila_e_semnalata(self):
        """Sedila (U+015F) in loc de virgula (U+0219) — greseala de norma."""
        cod, iesire = ruleaza_stdin("check-seo.py", "# Titlu\n\nAcesta eşte textul.")
        self.assertEqual(cod, 1)
        self.assertIn("sedila", iesire)

    def test_bom_nu_ascunde_h1(self):
        """M4: fișierul cu BOM UTF-8 se citește la fel ca fără BOM — H1-ul
        e detectat, fără fals `lipsă H1`."""
        import tempfile
        continut = ("# Titlu despre centrale termice bune\n\n"
                    "text despre montaj aici.\n\n"
                    "## Montajul la bloc\n\nAlte detalii aici.\n")
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            f.write(b"\xef\xbb\xbf" + continut.encode("utf-8"))
            cale_bom = f.name
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False,
                                          mode="w", encoding="utf-8") as f:
            f.write(continut)
            cale_curat = f.name
        try:
            cod_bom, iesire_bom = ruleaza("check-seo.py", cale_bom)
            _, iesire_curat = ruleaza("check-seo.py", cale_curat)
        finally:
            Path(cale_bom).unlink()
            Path(cale_curat).unlink()
        self.assertEqual(iesire_bom, iesire_curat,
                         f"BOM-ul schimbă raportul SEO:\n{iesire_bom}\n---\n{iesire_curat}")
        self.assertNotIn("lipsă H1", iesire_bom)

    def test_virgula_corecta_nu_e_semnalata(self):
        cod, iesire = ruleaza_stdin("check-seo.py", "# Titlu\n\nAceșția sunt corecți.")
        self.assertNotIn("sedila", iesire, f"diacritice corecte semnalate:\n{iesire}")

    def test_diacritice_in_url(self):
        text = "# Titlu\n\nVezi [ghidul](https://exemplu.ro/mașină-de-spălat) aici."
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertEqual(cod, 1)
        self.assertIn("url_diacritice", iesire)

    def test_url_transliterat_e_acceptat(self):
        text = "# Titlu\n\nVezi [ghidul](https://exemplu.ro/masina-de-spalat) aici."
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertNotIn("url_diacritice", iesire,
                         f"slug ASCII corect semnalat:\n{iesire}")

    def test_sectiune_prea_lunga(self):
        text = "# Titlu\n\n" + ("cuvant " * 500)
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertEqual(cod, 1)
        self.assertIn("sectiune_lunga", iesire)

    def test_sectiune_de_dimensiune_buna(self):
        text = "# Titlu\n\n" + ("cuvant " * 150) + "\n\n## Alta\n\n" + ("cuvant " * 150)
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertNotIn("sectiune_lunga", iesire,
                         f"sectiune de dimensiune optima semnalata:\n{iesire}")

    def test_keyword_stuffing(self):
        text = "# Titlu\n\n" + ("cea mai buna oferta de vara. " * 12)
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertEqual(cod, 1)
        self.assertIn("keyword_stuffing", iesire)

    def test_headinguri_html(self):
        text = "<h1>Unu</h1><p>text</p><h3>Trei</h3><p>text</p>"
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertIn("salt H1->H3", iesire)

    def test_titlu_clickbait(self):
        text = "# Nu-ți vine să crezi ce a urmat la montaj\n\nUn paragraf.\n"
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertEqual(cod, 1)
        self.assertIn("titlu_clickbait", iesire)

    def test_titlu_clickbait_semne_de_exclamare(self):
        text = "# Centrală termică la bloc, acum!!\n\nUn paragraf.\n"
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertEqual(cod, 1)
        self.assertIn("titlu_clickbait", iesire)

    def test_titlu_clickbait_cuvant_caps(self):
        text = "# ATENȚIE la montajul centralei pe gaz\n\nUn paragraf.\n"
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertEqual(cod, 1)
        self.assertIn("titlu_clickbait", iesire)

    def test_titlu_bun_nu_e_clickbait(self):
        text = ("# Cum alegi o centrală termică pentru un apartament de 60 mp"
                "\n\nUn paragraf despre montaj.\n")
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertNotIn("titlu_clickbait", iesire, iesire)
        self.assertNotIn("titlu_sablon", iesire, iesire)
        self.assertNotIn("titlu_eticheta", iesire, iesire)
        self.assertNotIn("titlu_lung", iesire, iesire)

    def test_titlu_sablon(self):
        text = "# Ghidul suprem pentru centrale termice pe gaz\n\nUn paragraf.\n"
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertEqual(cod, 1)
        self.assertIn("titlu_sablon", iesire)

    def test_titlu_sablon_top(self):
        text = "# Top 10 cele mai bune centrale termice\n\nUn paragraf.\n"
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertEqual(cod, 1)
        self.assertIn("titlu_sablon", iesire)

    def test_sablon_in_corp_nu_e_semnalat(self):
        """Șablonul e problemă de titlu, nu de corp."""
        text = ("# Cum alegi o centrală termică pentru un apartament de 60 mp"
                "\n\nNu e ghidul suprem și nici tot ce trebuie să știi.\n")
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertNotIn("titlu_sablon", iesire, iesire)

    def test_titlu_lung(self):
        lung = "Cum alegi o centrală termică în 2026 pentru un apartament mic de 60 mp"
        self.assertGreater(len(lung), 65)
        text = f"# {lung}\n\nUn paragraf.\n"
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertEqual(cod, 1)
        self.assertIn("titlu_lung", iesire)

    def test_titlu_eticheta(self):
        text = "# Centrale termice\n\nUn paragraf despre montaj.\n"
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertEqual(cod, 1)
        self.assertIn("titlu_eticheta", iesire)

    def test_subtitluri_plate(self):
        text = ("# Cum alegi o centrală termică pentru un apartament de 60 mp\n\n"
                "Intro.\n\n## Beneficii\n\ntext\n\n## Caracteristici\n\n"
                "text\n\n## Preț\n\ntext\n")
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertEqual(cod, 1)
        self.assertIn("subtitluri_plate", iesire)

    def test_subtitluri_normale_nu_sunt_semnalate(self):
        text = ("# Cum alegi o centrală termică pentru un apartament de 60 mp\n\n"
                "Intro.\n\n## Ce costă o centrală de 24 kW la bloc\n\ntext\n\n"
                "## Dacă stai la casă, racordul decide\n\ntext\n\n"
                "## Ce se strică în anul trei de funcționare\n\ntext\n")
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertNotIn("subtitluri_plate", iesire, iesire)

    def test_fara_titlu_sare_verificarile_de_titlu(self):
        text = "Un paragraf fără heading și fără frontmatter.\n"
        cod, iesire = ruleaza_stdin("check-seo.py", text)
        self.assertNotIn("titlu_", iesire, iesire)

    def test_fixture_rau_titlu(self):
        cod, iesire = ruleaza("check-seo.py", str(FIXTURES / "rau-titlu.md"))
        self.assertEqual(cod, 1)
        self.assertIn("titlu_clickbait", iesire)
        self.assertIn("titlu_sablon", iesire)
        self.assertIn("subtitluri_plate", iesire)
        self.assertIn("important|", iesire)
        self.assertIn("minor|", iesire)


class TestContractCLI(unittest.TestCase):

    TOATE = ("check-tipare.py", "check-ritm.py", "check-seo.py",
             "check-modelisme.py", "check-human-voice.py", "check-reclame.py",
             "verifica.py", "check-calcuri.py")

    def test_help_pe_toate(self):
        for script in self.TOATE:
            cod, iesire = ruleaza(script, "--help")
            self.assertEqual(cod, 0, script)
            self.assertIn("Usage", iesire, script)

    def test_fisier_lipsa_da_exit_2(self):
        for script in self.TOATE:
            cod, _ = ruleaza(script, "/nu/exista.md")
            self.assertEqual(cod, 2, script)


class TestParitateFlaguri(unittest.TestCase):
    """Flag-urile CLI sunt consecvente în SKILL și în ambele README-uri.

    Pentru README-uri, comparația se limitează la secțiunea dedicată scripturilor:
    restul documentului conține flaguri ale altor unelte (de ex. `--read` la Aider).
    """

    SCRIPTURI = ("verifica", "check-tipare", "check-ritm", "check-modelisme",
                 "check-seo", "check-human-voice", "check-reclame", "check-cuvinte",
                 "check-calcuri", "check-markup", "evaluare-contextuala")  # evaluatorul:
                 # contract de exit propriu, nu e în TOATE; check-calcuri și check-markup sunt opt-in

    def _flaguri_help(self):
        import re
        cod, iesire = ruleaza("verifica.py", "--help")
        self.assertEqual(cod, 0)
        return set(re.findall(r"--[a-z][a-z-]*", iesire))

    def _flaguri_toate_scripturile(self):
        import re
        unite = set()
        for script in self.SCRIPTURI:
            cod, iesire = ruleaza(script + ".py", "--help")
            self.assertEqual(cod, 0, script)
            unite |= set(re.findall(r"--[a-z][a-z-]*", iesire))
        return unite

    def _flaguri_doc(self, cale, doar_bloc=False):
        import re
        text = cale.read_text(encoding="utf-8")
        if doar_bloc:
            m = re.search(
                r"(?:<a id=\"verification-scripts\"></a>\n)?"
                r"## (?:Verification scripts|Scripturi de verificare)\n"
                r"(.*?)(?=\n## )", text, re.S)
            self.assertIsNotNone(m, f"{cale.name}: lipsește secțiunea scripturilor")
            text = m.group(1)
        return set(re.findall(r"--[a-z][a-z-]*", text))

    def _flaguri_doc_cli_complet(self):
        return (self._flaguri_doc(RADACINA / "SKILL.md")
                | self._flaguri_doc(RADACINA / "references/limba/cli-verificare.md"))

    def test_flagurile_din_help_sunt_in_skill(self):
        lipsa = sorted(self._flaguri_help() - {"--help"}
                       - self._flaguri_doc(RADACINA / "SKILL.md"))
        self.assertEqual(lipsa, [],
                         f"flag-uri nedocumentate în SKILL.md: {lipsa}")

    def test_flagurile_din_help_sunt_in_ambele_readme(self):
        for nume in ("README.md", "README.en.md"):
            lipsa = sorted(self._flaguri_help() - {"--help"}
                           - self._flaguri_doc(RADACINA / nume, doar_bloc=True))
            self.assertEqual(lipsa, [], f"flag-uri nedocumentate în {nume}: {lipsa}")

    def test_flagurile_din_skill_exista_in_help(self):
        in_plus = sorted(self._flaguri_doc(RADACINA / "SKILL.md")
                         - self._flaguri_toate_scripturile())
        self.assertEqual(in_plus, [],
                         f"flag-uri din SKILL.md inexistente în --help: {in_plus}")

    def test_flagurile_din_ambele_readme_exista_in_help(self):
        for nume in ("README.md", "README.en.md"):
            in_plus = sorted(self._flaguri_doc(RADACINA / nume, doar_bloc=True)
                             - self._flaguri_toate_scripturile())
            self.assertEqual(in_plus, [],
                             f"flag-uri din {nume} inexistente în --help: {in_plus}")

    def test_flagurile_documentate_sunt_in_paritate_intre_readme(self):
        ro = self._flaguri_doc(RADACINA / "README.md", doar_bloc=True)
        en = self._flaguri_doc(RADACINA / "README.en.md", doar_bloc=True)
        self.assertEqual(ro, en)

    def test_flagurile_scripturilor_sunt_documentate_in_skill_sau_manual(self):
        lipsa = sorted(self._flaguri_toate_scripturile() - {"--help"}
                       - self._flaguri_doc_cli_complet())
        self.assertEqual(lipsa, [],
                         f"flag-uri CLI nedocumentate: {lipsa}")

    def test_manualul_cli_nu_promite_flaguri_inexistente(self):
        in_plus = sorted(self._flaguri_doc(
            RADACINA / "references/limba/cli-verificare.md")
            - self._flaguri_toate_scripturile())
        self.assertEqual(in_plus, [],
                         f"flag-uri CLI inexistente în manual: {in_plus}")

    def test_readme_uri_trimit_unul_la_altul_si_au_ancorele_vechi(self):
        import re
        ro = (RADACINA / "README.md").read_text(encoding="utf-8")
        en = (RADACINA / "README.en.md").read_text(encoding="utf-8")
        self.assertIn("[English](README.en.md)", ro)
        self.assertIn("[Română](README.md)", en)
        # Ancorele englezești istorice rămân stabile și în titlurile traduse.
        ancore = {
            "what-it-does", "key-features", "installation",
            "optional-hunspell-setup", "file-structure", "verification-scripts",
            "spelling-suggestions-opt-in-hunspell", "collocation-review-opt-in",
            "offline-evaluation-contextual-revision-pilot", "releasing", "version",
            "license",
        }
        for doc, nume in ((ro, "README.md"), (en, "README.en.md")):
            ids = set(re.findall(r'<a id="([^"]+)"></a>', doc))
            self.assertTrue(ancore <= ids, f"ancore lipsă în {nume}: {sorted(ancore - ids)}")
            for ancora in re.findall(r"\]\(#([^)]+)\)", doc):
                self.assertIn(ancora, ids, f"ancoră ruptă în {nume}: #{ancora}")

    def test_legaturile_locale_din_readme_uri_rezolvate(self):
        import re
        for nume in ("README.md", "README.en.md"):
            text = (RADACINA / nume).read_text(encoding="utf-8")
            for href in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
                tinta = href.split("#", 1)[0]
                if not tinta or "://" in tinta or tinta.startswith("mailto:"):
                    continue
                self.assertTrue((RADACINA / tinta).exists(),
                                f"legătură locală ruptă în {nume}: {href}")

    def test_referintele_catre_fisiere_din_readme_uri_exista(self):
        import glob
        import re
        for nume in ("README.md", "README.en.md"):
            text = (RADACINA / nume).read_text(encoding="utf-8")
            paths = set(re.findall(
                r"`((?:references|scripts|tests)/[A-Za-z0-9_./*+-]+)`", text))
            for path in paths:
                potriviri = glob.glob(str(RADACINA / path))
                self.assertTrue(potriviri or (RADACINA / path).exists(),
                                f"referință locală inexistentă în {nume}: {path}")


def ruleaza_stdin(script, text):
    r = subprocess.run(
        [sys.executable, str(SCRIPTS / script), "-"],
        input=text, capture_output=True, text=True, encoding="utf-8")
    _fara_traceback(script, ("-",), r.stderr)
    return r.returncode, r.stdout


class TestMatriceFixtureuri(unittest.TestCase):
    """Orice script pe orice fixture are voie să dea doar exit 0 sau 1.

    Exit 2 înseamnă eroare de input — adică scriptul nu suportă un fișier
    valid din propriul corpus de test. Asta e defect, indiferent de verdict.
    I3: tot defect e și un traceback pe stderr — iese tot cu exit 1, deci
    condiția de exit nu-l prinde; se cere explicit absența lui.
    """

    SCRIPTURI = ["check-tipare.py", "check-ritm.py", "check-modelisme.py",
                 "check-seo.py", "check-human-voice.py", "check-reclame.py",
                 "check-calcuri.py"]

    def test_orice_script_ruleaza_pe_orice_fixture(self):
        erori = []
        for fisier in sorted(FIXTURES.glob("*.md")):
            for script in self.SCRIPTURI:
                cod, iesire, stderr = ruleaza_tot(script, str(fisier))
                if cod >= 2:
                    erori.append(f"{script} pe {fisier.name}: exit {cod}\n{iesire}")
                if "Traceback" in stderr:
                    erori.append(f"{script} pe {fisier.name}: "
                                 f"traceback pe stderr\n{stderr}")
            cod, iesire, stderr = ruleaza_tot(
                "verifica.py", "--fara-seo", "--human-voice", str(fisier))
            if cod >= 2:
                erori.append(f"verifica.py --fara-seo --human-voice "
                             f"pe {fisier.name}: exit {cod}\n{iesire}")
            if "Traceback" in stderr:
                erori.append(f"verifica.py --fara-seo --human-voice "
                             f"pe {fisier.name}: traceback pe stderr\n{stderr}")
        self.assertEqual(erori, [],
                         "scripturile au dat eroare de input pe fixture-uri valide:\n"
                         + "\n".join(erori))

    def test_fixtureurile_rau_au_nevoie_de_macar_un_semnal(self):
        """Un fixture numit rau_* trebuie prins de cel puțin un detector."""
        for fisier in sorted(FIXTURES.glob("rau-*.md")):
            cod, _ = ruleaza("verifica.py", str(fisier))
            self.assertEqual(cod, 1,
                             f"{fisier.name} ar trebui semnalat de macar o verificare")


def ruleaza_stdin_cu_flags(script, text, *flags):
    r = subprocess.run(
        [sys.executable, str(SCRIPTS / script), "-", *flags],
        input=text, capture_output=True, text=True, encoding="utf-8")
    _fara_traceback(script, ("-", *flags), r.stderr)
    return r.returncode, r.stdout


def ruleaza_tot(script, *argumente, text=None):
    """Variantă cu stderr inclus, fără aserțiune — pentru testele care
    verifică explicit stderr (I3, A8, I1)."""
    r = subprocess.run(
        [sys.executable, str(SCRIPTS / script), *argumente],
        input=text, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout, r.stderr


class TestCuvinte(unittest.TestCase):
    """check-cuvinte.py: listă de forme de verificat, nu verdict."""

    @classmethod
    def setUpClass(cls):
        import gzip
        import tempfile
        cls.tmp = tempfile.TemporaryDirectory()
        cls.lex = Path(cls.tmp.name) / "lex.txt.gz"
        # forme pliate, ca în lexiconul real
        forme = ["pereti", "erau", "tavanul", "purta", "urma", "etajul", "clientii",
                 "echipa", "proiectul", "timp", "livrat", "lansat", "vezi"]
        with gzip.open(cls.lex, "wt", encoding="utf-8") as f:
            f.write("\n".join(sorted(forme)))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _ruleaza(self, text, *extra, nume="t.md"):
        cale = Path(self.tmp.name) / nume
        cale.write_text(text, encoding="utf-8")
        return ruleaza("check-cuvinte.py", str(cale), "--lexicon", str(self.lex), *extra)

    def test_forma_lipsa_e_listata_cu_url_dexonline(self):
        cod, iesire = self._ruleaza("Pereții erau zzgrumpf.\n")
        self.assertEqual(cod, 1)
        self.assertIn("important|cuvant_de_verificat|L1|zzgrumpf|"
                      "→ https://dexonline.ro/definitie/zzgrumpf", iesire)

    def test_diacriticele_nu_conteaza(self):
        cod, iesire = self._ruleaza("Pereti erau; clienții purta; urma.\n")
        self.assertEqual(cod, 0, iesire)
        self.assertIn("0 forme de verificat", iesire)

    def test_cuvantul_inventat_la_inceput_de_propozitie_e_verificat(self):
        cod, iesire = self._ruleaza("Urma erau.\n\nZzgrumpfarea purta urma.\n")
        self.assertEqual(cod, 1)
        self.assertIn("|Zzgrumpfarea|", iesire)
        cod, iesire = self._ruleaza("- Zzgrumpfarea\n# Zzfrumpfarea titlu\n„Zzgrimpfarea” purta.\n")
        for f in ("Zzgrumpfarea", "Zzfrumpfarea", "Zzgrimpfarea"):
            self.assertIn(f"|{f}", iesire)

    def test_numele_proprii_raman_ignorate_si_la_inceput_de_propozitie(self):
        text = ("Urma erau. Zzgrumpf a lansat ceva. Ieri a vorbit Zzgrumpf. "
                "SlashGear a scris. Zzqxvt Labs a plecat.\nTechCrunch purta.\n")
        cod, iesire = self._ruleaza(text)
        # Zzgrumpf apare cu majusculă și în mijlocul propoziției → nume
        self.assertNotIn("|Zzgrumpf", iesire)
        self.assertNotIn("SlashGear", iesire)
        self.assertNotIn("TechCrunch", iesire)

    def test_ignora_majuscule_cod_url_scurte(self):
        text = ("Urma a lansat Google si Zzqxv. Vezi https://exemplu.ro/qqwwee si "
                "`qqwweea` si ARNN.\n```\nqqwweeb zzqq\n```\nPurta urma.\n")
        cod, iesire = self._ruleaza(text)
        self.assertEqual(cod, 0, iesire)

    def test_numara_aparitiile_si_da_linia_primei(self):
        cod, iesire = self._ruleaza("Urma.\nzzgrumpf si zzgrumpf, zzgrumpf.\n")
        self.assertIn("|L2|zzgrumpf x3|", iesire)

    def test_compusul_se_verifica_pe_parti(self):
        cod, iesire = self._ruleaza("Urma zzgrumpf-urile.\n")
        self.assertIn("|zzgrumpf-urile|→ https://dexonline.ro/definitie/zzgrumpf",
                      iesire)

    def test_allow_scoate_termenul(self):
        allow = Path(self.tmp.name) / "allow.txt"
        allow.write_text("# brand\nZzgrumpf\n", encoding="utf-8")
        cod, iesire = self._ruleaza("Urma zzgrumpf.\n", "--allow", str(allow))
        self.assertEqual(cod, 0, iesire)

    def test_plafon_de_afisare_si_tot(self):
        text = " ".join(f"qqwwe{c}{c}x" for c in "abcdefghijklmn") + "\n"
        _, scurt = self._ruleaza(text)
        self.assertEqual(scurt.count("important|cuvant_de_verificat"), 10)
        self.assertIn("mai_sunt|4 forme neafișate", scurt)
        _, lung = self._ruleaza(text, "--tot")
        self.assertEqual(lung.count("important|cuvant_de_verificat"), 14)

    def test_iesire_deterministica(self):
        t = "zzbbq zzaaq zzccq zzbbq\n"
        rulari = [self._ruleaza(t) for _ in range(2)]
        self.assertEqual(rulari[0], rulari[1])
        ordine = [l.split("|")[3] for l in rulari[0][1].splitlines()
                  if l.startswith("important|")]
        self.assertEqual(ordine, ["zzbbq x2", "zzaaq", "zzccq"])

    def test_stdin(self):
        r = subprocess.run(
            [sys.executable, str(SCRIPTS / "check-cuvinte.py"), "-", "--lexicon",
             str(self.lex)], input="Urma zzgrumpf.\n".encode("utf-8"),
            capture_output=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("zzgrumpf", r.stdout.decode("utf-8"))

    def test_lexicon_lipsa_e_exit_2_fara_traceback(self):
        cod, _ = ruleaza("check-cuvinte.py", str(FIXTURES / "bun-articol.md"),
                         "--lexicon", "/nu/exista.gz")
        self.assertEqual(cod, 2)

    def test_flag_fara_valoare_e_exit_2(self):
        cod, _ = ruleaza("check-cuvinte.py", str(FIXTURES / "bun-articol.md"),
                         "--allow")
        self.assertEqual(cod, 2)

    def test_procedura_dexonline_e_in_doc(self):
        """Verdictul dexonline decide; înlocuirea se verifică și ea."""
        tipare = " ".join((RADACINA / "references" / "limba" / "tipare-ro.md")
                          .read_text(encoding="utf-8").split())
        skill = (RADACINA / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Ce faci după verdictul dexonline", tipare)
        self.assertIn("înlocuirea se verifică și ea", tipare)
        for formulare in ("Niciun rezultat pentru", "termen englezesc pur",
                          "text predominant neromânesc", "Un sens doar apropiat"):
            self.assertIn(formulare, tipare)
        self.assertIn("check-cuvinte.py", skill)
        self.assertIn("§cuvant_inexistent", skill)

    def test_text_predominant_neromanesc_da_o_singura_linie(self):
        ro = ["pereti", "erau", "tavanul", "purta", "urma", "etajul"]
        engleza = " ".join(f"engword{c}{d}x" for c in "abcdefg" for d in "abcdefg")
        cod, iesire = self._ruleaza(engleza + " " + " ".join(ro[:3]) + "\n")
        self.assertEqual(cod, 1)
        self.assertEqual(iesire.splitlines(), [
            "info|cuvinte|text predominant neromânesc: 49 din 52 forme unice (94%) "
            "lipsesc din lexicon; lista nu se afișează (--tot o dă)",
            "---",
            "total=49 forme de verificat | 52 cuvinte | lexicon=13 forme",
        ])
        self.assertNotIn("nota:", iesire)

    def test_tot_listeaza_chiar_si_textul_neromanesc(self):
        engleza = " ".join(f"engword{c}{d}x" for c in "abcdefg" for d in "abcdefg")
        _, iesire = self._ruleaza(engleza + "\n", "--tot")
        self.assertIn("important|cuvant_de_verificat", iesire)
        self.assertNotIn("text predominant neromânesc", iesire)

    def test_text_scurt_nu_e_declarat_neromanesc(self):
        cod, iesire = self._ruleaza("zzgrumpf zzfrumpf zzgrimpf zzgrompf\n")
        self.assertNotIn("predominant neromânesc", iesire)
        self.assertIn("important|cuvant_de_verificat", iesire)

    def test_completarile_implicite_se_aplica_doar_cu_lexiconul_implicit(self):
        # dronele lipsește din Rospell, dar e în completari.txt
        cale = Path(self.tmp.name) / "d.md"
        cale.write_text("Vedem dronele zburau deasupra, iar chatbotul tacea.\n",
                        encoding="utf-8")
        cod, iesire = ruleaza("check-cuvinte.py", str(cale))
        self.assertEqual(cod, 0, iesire)
        # cu lexicon propriu (mic), completările implicite nu se aplică
        cod, iesire = ruleaza("check-cuvinte.py", str(cale), "--lexicon",
                              str(self.lex))
        self.assertEqual(cod, 1)
        self.assertIn("|dronele|", iesire)

    def test_completarile_nu_contin_marci_sau_duplicate(self):
        linii = [l.split("#", 1)[0].strip() for l in
                 (SCRIPTS / "lexicon" / "completari.txt").read_text(
                     encoding="utf-8").splitlines()]
        forme = [l for l in linii if l]
        self.assertEqual(len(forme), len(set(forme)), "forme duplicate")
        self.assertTrue(all(f == f.lower() for f in forme),
                        "mărcile/numele (cu majusculă) merg în --allow, nu aici")

    def test_lexiconul_real_prinde_mostrele_si_lasa_textul_curat(self):
        cod, iesire = ruleaza("check-cuvinte.py",
                              str(FIXTURES / "cuvinte-inventate.md"))
        self.assertEqual(cod, 1)
        self.assertIn("|arămriu|", iesire)
        self.assertIn("|petechelui|", iesire)
        self.assertNotIn("|clienții", iesire)
        cod, iesire = ruleaza("check-cuvinte.py", str(FIXTURES / "bun-articol.md"))
        self.assertEqual(cod, 0, iesire)
        cod, iesire = ruleaza("check-cuvinte.py",
                              str(FIXTURES / "rau-fara-diacritice.md"))
        self.assertNotIn("|daca|", iesire)
        self.assertNotIn("|clienti|", iesire)

    def test_invenții_plauzibile_si_romgleza_din_textele_grele_sunt_listate(self):
        # Adevărul de bază: pentru fiecare formă, pagina dexonline spune „nu este
        # în dicționar" (verificat în corpul răspunsului, nu după statusul HTTP). Sunt derivate care sună a română,
        # nu mostre evidente. Capcanele valide absente din Rospell apar și ele în
        # listă: lista e de verificat, nu verdict.
        asteptate = {
            1: ["descărcabilitatea", "portabilizarea", "performanțialul",
                "încălzibil", "brandingul"],
            2: ["deconectivitatea", "afișabilitatea", "conectivizarea",
                "apăsabilitatea", "scrollarea"],
            3: ["întreținibil", "ergonomicitatea", "agățabilul", "sunetistica",
                "setupul", "clickuiește"],
        }
        for nr, formele in asteptate.items():
            cod, iesire = ruleaza("check-cuvinte.py",
                                  str(FIXTURES / f"cuvinte-grele-{nr}.md"))
            self.assertEqual(cod, 1, iesire)
            linii = [l.lower() for l in iesire.splitlines()]
            for forma in formele:
                self.assertTrue(any(f"|{forma}|" in l or f"|{forma} x" in l
                                    for l in linii),
                                f"cuvinte-grele-{nr}: lipsește {forma}\n{iesire}")

    def _ruleaza_stderr(self, *argumente):
        r = subprocess.run(
            [sys.executable, str(SCRIPTS / "check-cuvinte.py"), *argumente],
            capture_output=True, text=True, encoding="utf-8")
        _fara_traceback("check-cuvinte.py", argumente, r.stderr)
        return r.returncode, r.stderr

    def test_lexicon_gzip_non_utf8_e_exit_2_fara_traceback(self):
        import gzip
        cale = Path(self.tmp.name) / "lex-bad-utf8.txt.gz"
        with gzip.open(cale, "wb") as f:
            f.write(b"\xff\xfe\n")
        cod, eroare = self._ruleaza_stderr(str(FIXTURES / "bun-articol.md"),
                                           "--lexicon", str(cale))
        self.assertEqual(cod, 2)
        self.assertIn("eroare: lexiconul", eroare)
        self.assertIn(str(cale), eroare)

    def test_lexicon_gzip_stricat_e_exit_2_fara_traceback(self):
        cale = Path(self.tmp.name) / "lex-nu-e-gzip.txt.gz"
        cale.write_bytes(b"nu sunt gzip\n")
        cod, eroare = self._ruleaza_stderr(str(FIXTURES / "bun-articol.md"),
                                           "--lexicon", str(cale))
        self.assertEqual(cod, 2)
        self.assertIn("eroare: lexiconul", eroare)

    def test_lexicon_gzip_cu_date_corupte_e_exit_2_fara_traceback(self):
        import gzip as _gz
        brut = bytearray(_gz.compress(b"abc " * 5000))
        brut[20:30] = b"\xff" * 10
        cale = Path(self.tmp.name) / "lex-corupt.txt.gz"
        cale.write_bytes(bytes(brut))
        cod, eroare = self._ruleaza_stderr(str(FIXTURES / "bun-articol.md"),
                                           "--lexicon", str(cale))
        self.assertEqual(cod, 2)
        self.assertIn("eroare: lexiconul", eroare)
        self.assertNotIn("Traceback", eroare)

    def test_allow_non_utf8_e_exit_2_fara_traceback(self):
        cale = Path(self.tmp.name) / "allow-bad.txt"
        cale.write_bytes(b"\xff\xfe")
        cod, eroare = self._ruleaza_stderr(str(FIXTURES / "bun-articol.md"),
                                           "--lexicon", str(self.lex),
                                           "--allow", str(cale))
        self.assertEqual(cod, 2)
        self.assertIn("eroare: fișierul --allow", eroare)
        self.assertIn(str(cale), eroare)

    def test_replica_cu_liniuta_dialog_e_inceput_de_propozitie(self):
        text = "— Zzgrumpfarea purta urma.\n– Zzfrumpfarea purta.\n- Zzgrimpfarea purta.\n"
        cod, iesire = self._ruleaza(text)
        self.assertEqual(cod, 1)
        for f in ("Zzgrumpfarea", "Zzfrumpfarea", "Zzgrimpfarea"):
            self.assertIn(f"|{f}", iesire)

    def test_compus_cu_capitala_la_inceput_de_propozitie_e_verificat(self):
        cod, iesire = self._ruleaza("Zzgrumpf-Zzfrumpf a venit.\n")
        self.assertEqual(cod, 1)
        self.assertIn("|Zzgrumpf-Zzfrumpf|", iesire)
        self.assertIn("|→ https://dexonline.ro/definitie/zzgrumpf", iesire)

    def test_brand_cu_majuscula_interna_intr_o_parte_ramane_ignorat(self):
        cod, iesire = self._ruleaza("SlashGear-Zzfrumpf a venit. Urma.\n")
        self.assertNotIn("SlashGear", iesire)
        self.assertNotIn("Zzfrumpf", iesire)

    def test_termen_compus_din_allow_e_suprimat_intreg(self):
        allow = Path(self.tmp.name) / "allow-compus.txt"
        allow.write_text("cold-pressed\n", encoding="utf-8")
        cod, iesire = self._ruleaza("Urma cold-pressed.\n", "--allow", str(allow))
        self.assertEqual(cod, 0, iesire)

    def test_parti_din_allow_scot_compusul(self):
        allow = Path(self.tmp.name) / "allow-parti.txt"
        allow.write_text("cold\npressed\n", encoding="utf-8")
        cod, iesire = self._ruleaza("Urma cold-pressed.\n", "--allow", str(allow))
        self.assertEqual(cod, 0, iesire)


if __name__ == "__main__":
    unittest.main()
