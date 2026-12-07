"""Teste pentru frontend: parcurg formularul pas cu pas, ca un utilizator."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from frontend.app import app


def pas1(**extra):
    date = {"zile": ["Luni", "Marti", "Miercuri", "Joi", "Vineri"], "ore_pe_zi": "6",
            "n_prof": "2", "n_clase": "2", "n_sali": "2", "n_obiecte": "3"}
    date.update(extra)
    return date


class TestFormular(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.c = app.test_client()

    def text(self, r):
        return r.get_data(as_text=True)

    def completeaza_pasii_1_4(self):
        r = self.c.post("/pas/1", data=pas1())
        self.assertEqual(r.status_code, 302)
        r = self.c.post("/pas/2", data={"nume_0": "Prof. A", "nume_1": "Prof. B",
                                        "pref_0": ["Luni|1", "Luni|2"]})
        self.assertEqual(r.status_code, 302)
        r = self.c.post("/pas/3", data={"clasa_nume_0": "X-A", "clasa_elevi_0": "25",
                                        "clasa_nume_1": "X-B", "clasa_elevi_1": "27",
                                        "sala_nume_0": "S1", "sala_cap_0": "30",
                                        "sala_nume_1": "S2", "sala_cap_1": "30"})
        self.assertEqual(r.status_code, 302)
        r = self.c.post("/pas/4", data={
            "obiect_nume_0": "Mate", "obiect_prof_0": "1", "obiect_clasa_0": "1", "obiect_ore_0": "3",
            "obiect_nume_1": "Info", "obiect_prof_1": "2", "obiect_clasa_1": "1", "obiect_ore_1": "2",
            "obiect_nume_2": "Mate", "obiect_prof_2": "1", "obiect_clasa_2": "2", "obiect_ore_2": "3"})
        self.assertEqual(r.status_code, 302)

    def test_nu_se_poate_sari_peste_pasi(self):
        r = self.c.get("/pas/4")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/pas/1"))

    def test_toti_cei_trei_algoritmi_dau_orar_valid(self):
        for algoritm in ("greedy", "genetic", "annealing"):
            with self.subTest(algoritm=algoritm):
                self.completeaza_pasii_1_4()
                r = self.c.post("/pas/5", data={"algoritm": algoritm}, follow_redirects=True)
                html = self.text(r)
                self.assertEqual(r.status_code, 200)
                self.assertIn("Orarul generat", html)
                self.assertIn("Orar valid", html)

    def test_csv_are_toate_orele(self):
        self.completeaza_pasii_1_4()
        self.c.post("/pas/5", data={"algoritm": "greedy"})
        r = self.c.get("/rezultat.csv")
        linii = self.text(r).strip().splitlines()
        self.assertEqual(len(linii), 1 + 3 + 2 + 3)  # antet + orele din pasul 4

    def test_pas1_refuza_date_gresite(self):
        r = self.c.post("/pas/1", data=pas1(n_prof="0", zile=[]))
        html = self.text(r)
        self.assertEqual(r.status_code, 200)
        self.assertIn("Alege cel puțin o zi", html)
        self.assertIn("Număr de profesori", html)

    def test_profesori_cu_acelasi_nume(self):
        self.c.post("/pas/1", data=pas1())
        r = self.c.post("/pas/2", data={"nume_0": "Prof. A", "nume_1": "prof. a"})
        self.assertIn("apare de două ori", self.text(r))

    def test_clasa_prea_mare_pentru_orice_sala(self):
        self.c.post("/pas/1", data=pas1())
        self.c.post("/pas/2", data={"nume_0": "A", "nume_1": "B"})
        r = self.c.post("/pas/3", data={"clasa_nume_0": "X-A", "clasa_elevi_0": "40",
                                        "clasa_nume_1": "X-B", "clasa_elevi_1": "20",
                                        "sala_nume_0": "S1", "sala_cap_0": "30",
                                        "sala_nume_1": "S2", "sala_cap_1": "30"})
        self.assertIn("Nicio sală nu are loc pentru clasa X-A", self.text(r))

    def test_obiect_fara_profesor(self):
        self.c.post("/pas/1", data=pas1())
        self.c.post("/pas/2", data={"nume_0": "A", "nume_1": "B"})
        self.c.post("/pas/3", data={"clasa_nume_0": "X-A", "clasa_elevi_0": "20",
                                    "clasa_nume_1": "X-B", "clasa_elevi_1": "20",
                                    "sala_nume_0": "S1", "sala_cap_0": "30",
                                    "sala_nume_1": "S2", "sala_cap_1": "30"})
        r = self.c.post("/pas/4", data={
            "obiect_nume_0": "Mate", "obiect_prof_0": "", "obiect_clasa_0": "1", "obiect_ore_0": "3",
            "obiect_nume_1": "Info", "obiect_prof_1": "2", "obiect_clasa_1": "1", "obiect_ore_1": "2",
            "obiect_nume_2": "Mate", "obiect_prof_2": "1", "obiect_clasa_2": "2", "obiect_ore_2": "3"})
        self.assertIn("Obiectul 1: alege profesorul", self.text(r))

    def test_date_imposibil_de_programat_arata_mesajul_din_backend(self):
        # un profesor cu 40 de ore intr-o saptamana cu 30 de intervale
        self.c.post("/pas/1", data=pas1(n_prof="1", n_clase="1", n_sali="1", n_obiecte="2"))
        self.c.post("/pas/2", data={"nume_0": "Prof. A"})
        self.c.post("/pas/3", data={"clasa_nume_0": "X-A", "clasa_elevi_0": "20",
                                    "sala_nume_0": "S1", "sala_cap_0": "30"})
        self.c.post("/pas/4", data={
            "obiect_nume_0": "Mate", "obiect_prof_0": "1", "obiect_clasa_0": "1", "obiect_ore_0": "20",
            "obiect_nume_1": "Info", "obiect_prof_1": "1", "obiect_clasa_1": "1", "obiect_ore_1": "20"})
        r = self.c.post("/pas/5", data={"algoritm": "greedy"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("are 40 ore pe saptamana", self.text(r))

    def test_algoritm_necunoscut(self):
        self.completeaza_pasii_1_4()
        r = self.c.post("/pas/5", data={"algoritm": "magie"})
        self.assertIn("Alege unul dintre cei 3 algoritmi", self.text(r))

    def test_setari_genetic_invalide(self):
        self.completeaza_pasii_1_4()
        r = self.c.post("/pas/5", data={"algoritm": "genetic", "populatie": "2",
                                        "generatii": "100", "mutatie": "20"})
        self.assertIn("Mărimea populației", self.text(r))

    def test_micsorarea_numarului_de_profesori_reseteaza_obiectele(self):
        self.completeaza_pasii_1_4()
        self.c.post("/pas/1", data=pas1(n_prof="1"))
        r = self.c.get("/pas/4")  # pas_ok a revenit la 1, deci trebuie refacuti pasii
        self.assertEqual(r.status_code, 302)

    def test_datele_exemplu_merg_cu_toti_algoritmii(self):
        for algoritm in ("greedy", "genetic", "annealing"):
            with self.subTest(algoritm=algoritm):
                self.c.post("/exemplu")
                r = self.c.post("/pas/5", data={"algoritm": algoritm}, follow_redirects=True)
                self.assertIn("Orarul generat", self.text(r))

    def test_comparatie_intre_algoritmi(self):
        self.c.post("/exemplu")
        self.c.post("/pas/5", data={"algoritm": "greedy"})
        self.c.post("/pas/5", data={"algoritm": "annealing"})
        html = self.text(self.c.get("/rezultat"))
        self.assertIn("Algoritmii rulați pe aceste date", html)


if __name__ == "__main__":
    unittest.main()
