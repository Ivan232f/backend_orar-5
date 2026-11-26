import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from algorithms.fitness import numara_conflicte_dure, evalueaza_fitness
from algorithms.genetic import AlgoritmGeneticOrar
from algorithms.greedy import AlgoritmGreedyOrar
from algorithms.annealing import AlgoritmRecoaptereSimulata
from data.date_test import incarca_date_test
from data.incarcare_json import construieste_date_din_json, date_test_ca_json
from main import genereaza_orar_din_date
from models.entitati import IntervalOrar, Profesor, Clasa, Sala, Curs


class TestFitness(unittest.TestCase):
    def setUp(self):
        self.prof = Profesor(1, "P")
        self.clasa = Clasa(1, "X-A", 25)
        self.sala = Sala(1, "S1", 30)
        self.mica = Sala(2, "S2", 10)
        self.curs = Curs(1, "Mate", self.prof, self.clasa, 2)

    def gena(self, zi, ora, sala):
        return {"curs": self.curs, "interval": IntervalOrar(zi, ora), "sala": sala}

    def test_orar_valid(self):
        gene = [self.gena("Luni", 1, self.sala), self.gena("Luni", 2, self.sala)]
        self.assertEqual(numara_conflicte_dure(gene), 0)

    def test_suprapunere_detectata(self):
        # acelasi profesor + aceeasi clasa + aceeasi sala in acelasi slot = 3 conflicte
        gene = [self.gena("Luni", 1, self.sala), self.gena("Luni", 1, self.sala)]
        self.assertEqual(numara_conflicte_dure(gene), 3)

    def test_capacitate_sala(self):
        gene = [self.gena("Luni", 1, self.mica)]
        self.assertEqual(numara_conflicte_dure(gene), 1)

    def test_fitness_scade_cu_conflicte(self):
        bun = [self.gena("Luni", 1, self.sala)]
        rau = [self.gena("Luni", 1, self.mica)]
        self.assertGreater(evalueaza_fitness(bun), evalueaza_fitness(rau))


class TestAlgoritmi(unittest.TestCase):
    def setUp(self):
        self.cursuri, self.intervale, self.sali = incarca_date_test()

    def test_genetic_zero_conflicte_dure(self):
        for seed in (1, 2, 3):
            alg = AlgoritmGeneticOrar(self.cursuri, self.intervale, self.sali,
                                      marime_populatie=50, rata_mutatie=0.2, seed=seed)
            best, _ = alg.ruleaza(max_generatii=150, verbose=False)
            self.assertEqual(numara_conflicte_dure(best.gene), 0, f"seed={seed}")

    def test_greedy_zero_conflicte_dure(self):
        best, _ = AlgoritmGreedyOrar(self.cursuri, self.intervale, self.sali).ruleaza()
        self.assertEqual(numara_conflicte_dure(best.gene), 0)

    def test_recoacere_zero_conflicte_dure(self):
        for seed in (1, 2, 3):
            alg = AlgoritmRecoaptereSimulata(self.cursuri, self.intervale, self.sali, seed=seed)
            best, _ = alg.ruleaza(verbose=False)
            self.assertEqual(numara_conflicte_dure(best.gene), 0, f"seed={seed}")

    def test_numar_total_ore(self):
        total = sum(c.ore_pe_saptamana for c in self.cursuri)
        alg = AlgoritmGeneticOrar(self.cursuri, self.intervale, self.sali, seed=1)
        best, _ = alg.ruleaza(max_generatii=5, verbose=False)
        self.assertEqual(len(best.gene), total)

    def test_incrucisare_nu_modifica_parintii(self):
        alg = AlgoritmGeneticOrar(self.cursuri, self.intervale, self.sali, seed=1)
        p1, p2 = alg.genereaza_cromozom(), alg.genereaza_cromozom()
        snapshot = [(g["interval"], g["sala"]) for g in p1.gene]
        copil = alg.incrucisare(p1, p2)
        alg.rata_mutatie = 1.0
        alg.mutatie(copil)
        self.assertEqual(snapshot, [(g["interval"], g["sala"]) for g in p1.gene])

    def test_reproductibil_cu_seed(self):
        r = []
        for _ in range(2):
            alg = AlgoritmGeneticOrar(self.cursuri, self.intervale, self.sali, seed=42)
            best, _ = alg.ruleaza(max_generatii=30, verbose=False)
            r.append(best.fitness)
        self.assertEqual(r[0], r[1])


class TestDateUtilizator(unittest.TestCase):
    def test_orar_din_json_toti_algoritmii(self):
        date = date_test_ca_json()
        cursuri, intervale, sali = construieste_date_din_json(date)
        self.assertEqual(len(cursuri), 7)
        for alg in ("genetic", "greedy", "annealing"):
            r = genereaza_orar_din_date(algoritm=alg, cursuri=cursuri, intervale=intervale,
                                        sali=sali, seed=1, verbose=False)
            self.assertEqual(r["conflicte_dure"], 0, alg)
            self.assertEqual(len(r["orar"]), 23)

    def test_camp_lipsa(self):
        with self.assertRaises(ValueError):
            construieste_date_din_json({"profesori": []})

    def test_profesor_supraincarcat(self):
        date = date_test_ca_json()
        date["ore_pe_zi"] = 1  # doar 5 intervale, dar Prof. Popescu are 8 ore
        with self.assertRaises(ValueError) as ctx:
            construieste_date_din_json(date)
        self.assertIn("Popescu", str(ctx.exception))

    def test_profesor_inexistent(self):
        date = date_test_ca_json()
        date["cursuri"][0]["id_profesor"] = 999
        with self.assertRaises(ValueError):
            construieste_date_din_json(date)


if __name__ == "__main__":
    unittest.main()
