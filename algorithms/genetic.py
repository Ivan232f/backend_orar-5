import random
import time

from models.cromozom import OrarIndividual
from algorithms.fitness import evalueaza_fitness


class AlgoritmGeneticOrar:
    def __init__(self, cursuri, intervale, sali, marime_populatie=60,
                 rata_mutatie=0.15, seed=None):
        self.cursuri = cursuri
        self.intervale = intervale
        self.sali = sali
        self.marime_populatie = marime_populatie
        self.rata_mutatie = rata_mutatie
        self.rng = random.Random(seed)  # seed fix => rezultate reproductibile
        self.populatie = []
        self.istoric_fitness = []

    def _alege_sala(self, curs):
        potrivite = [s for s in self.sali if s.capacitate >= curs.clasa.numar_elevi]
        return self.rng.choice(potrivite) if potrivite else self.rng.choice(self.sali)

    def genereaza_cromozom(self):
        gene = []
        for curs in self.cursuri:
            for _ in range(curs.ore_pe_saptamana):
                gene.append({
                    'curs': curs,
                    'interval': self.rng.choice(self.intervale),
                    'sala': self._alege_sala(curs),
                })
        return OrarIndividual(gene, self.cursuri, self.intervale, self.sali)

    def initializeaza_populatia(self):
        self.populatie = [self.genereaza_cromozom() for _ in range(self.marime_populatie)]

    def selectie_turnir(self, k=4):
        k_eficient = min(k, len(self.populatie))
        candidati = self.rng.sample(self.populatie, k_eficient)
        return max(candidati, key=lambda ind: ind.fitness)

    def incrucisare(self, parinte1, parinte2):
        # Genele se COPIAZA, altfel mutatia ar modifica si parintii (bug rezolvat)
        if len(parinte1.gene) < 2:
            gene_copil = [dict(g) for g in parinte1.gene]
        else:
            punct = self.rng.randint(1, len(parinte1.gene) - 1)
            gene_copil = ([dict(g) for g in parinte1.gene[:punct]] +
                          [dict(g) for g in parinte2.gene[punct:]])
        return OrarIndividual(gene_copil, self.cursuri, self.intervale, self.sali)

    def mutatie(self, individ):
        for g in individ.gene:
            if self.rng.random() < self.rata_mutatie:
                g['interval'] = self.rng.choice(self.intervale)
            if self.rng.random() < self.rata_mutatie:
                g['sala'] = self._alege_sala(g['curs'])
        individ.fitness = evalueaza_fitness(individ.gene)

    def ruleaza(self, max_generatii=150, rabdare=30, verbose=True):
        """Se opreste dupa max_generatii sau cand nu exista conflicte dure
        si scorul nu se mai imbunatateste timp de `rabdare` generatii."""
        start_time = time.time()
        self.initializeaza_populatia()
        best_ever = None
        generatii_fara_progres = 0
        self.istoric_fitness = []

        for gen in range(max_generatii):
            self.populatie.sort(key=lambda x: x.fitness, reverse=True)
            cel_mai_bun_curent = self.populatie[0]

            if best_ever is None or cel_mai_bun_curent.fitness > best_ever.fitness:
                best_ever = cel_mai_bun_curent
                generatii_fara_progres = 0
            else:
                generatii_fara_progres += 1

            self.istoric_fitness.append(best_ever.fitness)

            if best_ever.conflicte_dure == 0 and generatii_fara_progres >= rabdare:
                if verbose:
                    print(f"[Succes] 0 conflicte dure, scor stabil la generatia {gen}.")
                break

            noua_populatie = self.populatie[:2]  # elitism
            while len(noua_populatie) < self.marime_populatie:
                p1 = self.selectie_turnir()
                p2 = self.selectie_turnir()
                copil = self.incrucisare(p1, p2)
                self.mutatie(copil)
                noua_populatie.append(copil)

            self.populatie = noua_populatie[:self.marime_populatie]

        timp_executie = time.time() - start_time
        if verbose:
            print(f"Timp de executie: {timp_executie:.4f}s | Cel mai bun Fitness: {best_ever.fitness}")
        return best_ever, timp_executie
