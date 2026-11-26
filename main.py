from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from algorithms.fitness import analizeaza_orar
from algorithms.genetic import AlgoritmGeneticOrar
from algorithms.greedy import AlgoritmGreedyOrar
from algorithms.annealing import AlgoritmRecoaptereSimulata
from data.date_test import incarca_date_test


def formateaza_orar(gene):
    rezultat = []
    for g in gene:
        curs = g["curs"]
        interval = g["interval"]
        sala = g["sala"]
        rezultat.append({
            "zi": interval.zi,
            "ora": interval.ora,
            "clasa": curs.clasa.denumire,
            "disciplina": curs.denumire,
            "profesor": curs.profesor.nume,
            "sala": sala.denumire,
        })
    ordine_zile = {"Luni": 0, "Marti": 1, "Miercuri": 2, "Joi": 3, "Vineri": 4}
    rezultat.sort(key=lambda x: (ordine_zile.get(x["zi"], 99), x["ora"], x["clasa"]))
    return rezultat


def genereaza_orar_din_date(
    algoritm="genetic",
    cursuri=None,
    intervale=None,
    sali=None,
    marime_populatie=50,
    rata_mutatie=0.2,
    max_generatii=100,
    seed=None,
    verbose=True,
):
    if cursuri is None or intervale is None or sali is None:
        cursuri, intervale, sali = incarca_date_test()

    if algoritm == "greedy":
        solver = AlgoritmGreedyOrar(cursuri, intervale, sali)
        individ, timp = solver.ruleaza()
    elif algoritm == "annealing":
        solver = AlgoritmRecoaptereSimulata(cursuri, intervale, sali, seed=seed)
        individ, timp = solver.ruleaza(verbose=verbose)
    else:
        solver = AlgoritmGeneticOrar(
            cursuri, intervale, sali,
            marime_populatie=marime_populatie,
            rata_mutatie=rata_mutatie,
            seed=seed,
        )
        individ, timp = solver.ruleaza(max_generatii=max_generatii, verbose=verbose)

    conflicte_dure, penalizari_moi = analizeaza_orar(individ.gene)
    return {
        "algoritm": algoritm,
        "fitness": individ.fitness,
        "conflicte_dure": conflicte_dure,
        "penalizari_moi": penalizari_moi,
        "timp_executie": round(timp, 4),
        "orar": formateaza_orar(individ.gene),
    }


if __name__ == "__main__":
    print("--- Pornire Motor Back-End (Arhitectura Modulara) ---")

    res_greedy = genereaza_orar_din_date(algoritm="greedy")
    print(f"Greedy  -> Fitness: {res_greedy['fitness']} | Conflicte dure: "
          f"{res_greedy['conflicte_dure']} | Timp: {res_greedy['timp_executie']}s")

    res_genetic = genereaza_orar_din_date(algoritm="genetic")
    print(f"Genetic -> Fitness: {res_genetic['fitness']} | Conflicte dure: "
          f"{res_genetic['conflicte_dure']} | Timp: {res_genetic['timp_executie']}s")

    res_annealing = genereaza_orar_din_date(algoritm="annealing")
    print(f"Recoacere -> Fitness: {res_annealing['fitness']} | Conflicte dure: "
          f"{res_annealing['conflicte_dure']} | Timp: {res_annealing['timp_executie']}s")

    print("\n--- Exemplu de alocare din orarul generat (Genetic) ---")
    for linie in res_genetic["orar"][:10]:
        print(
            f"Clasa: {linie['clasa']} | Disciplina: {linie['disciplina']} | "
            f"Prof: {linie['profesor']} --> {linie['zi']} - Ora {linie['ora']} | Sala: {linie['sala']}"
        )
