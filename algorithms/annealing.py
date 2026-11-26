import math
import random
import time

from models.cromozom import OrarIndividual
from algorithms.fitness import evalueaza_fitness


class AlgoritmRecoaptereSimulata:
    """Recoacere simulata (simulated annealing).

    Pornim de la un orar aleatoriu si facem mici schimbari (alta zi/ora sau alta sala
    pentru o singura ora). O schimbare mai buna se accepta mereu. O schimbare mai
    proasta se accepta uneori, cu o probabilitate care scade pe masura ce
    "temperatura" scade. Asa evitam sa ramanem blocati intr-un orar mediocru.
    """

    def __init__(self, cursuri, intervale, sali, temperatura_start=300.0,
                 temperatura_final=1.0, seed=None):
        self.cursuri = cursuri
        self.intervale = intervale
        self.sali = sali
        self.temperatura_start = temperatura_start
        self.temperatura_final = temperatura_final
        self.rng = random.Random(seed)

    def _alege_sala(self, curs):
        potrivite = [s for s in self.sali if s.capacitate >= curs.clasa.numar_elevi]
        return self.rng.choice(potrivite) if potrivite else self.rng.choice(self.sali)

    def _orar_initial(self):
        gene = []
        for curs in self.cursuri:
            for _ in range(curs.ore_pe_saptamana):
                gene.append({
                    'curs': curs,
                    'interval': self.rng.choice(self.intervale),
                    'sala': self._alege_sala(curs),
                })
        return gene

    def ruleaza(self, max_iteratii=20000, rabdare=4000, verbose=True):
        """Se opreste dupa max_iteratii sau cand nu exista conflicte dure
        si cel mai bun scor nu s-a mai imbunatatit de `rabdare` iteratii."""
        start_time = time.time()
        gene = self._orar_initial()
        fitness_curent = evalueaza_fitness(gene)

        cel_mai_bun_gene = [dict(g) for g in gene]
        cel_mai_bun_fitness = fitness_curent
        fara_progres = 0

        # Temperatura scade geometric de la start la final
        factor = (self.temperatura_final / self.temperatura_start) ** (1.0 / max(1, max_iteratii))
        temperatura = self.temperatura_start

        for _ in range(max_iteratii):
            g = self.rng.choice(gene)
            vechi_interval, veche_sala = g['interval'], g['sala']

            # schimbare mica: alt interval sau alta sala
            if self.rng.random() < 0.5:
                g['interval'] = self.rng.choice(self.intervale)
            else:
                g['sala'] = self._alege_sala(g['curs'])

            fitness_nou = evalueaza_fitness(gene)
            diferenta = fitness_nou - fitness_curent

            if diferenta >= 0 or self.rng.random() < math.exp(diferenta / temperatura):
                fitness_curent = fitness_nou  # acceptam schimbarea
                if fitness_curent > cel_mai_bun_fitness:
                    cel_mai_bun_fitness = fitness_curent
                    cel_mai_bun_gene = [dict(x) for x in gene]
                    fara_progres = 0
                else:
                    fara_progres += 1
            else:
                g['interval'], g['sala'] = vechi_interval, veche_sala  # anulam
                fara_progres += 1

            temperatura *= factor

            if fara_progres >= rabdare and cel_mai_bun_fitness > 9000:
                break  # fara conflicte dure si scor stabil

        individ = OrarIndividual(cel_mai_bun_gene, self.cursuri, self.intervale, self.sali)
        timp_executie = time.time() - start_time
        if verbose:
            print(f"Timp de executie (Recoacere): {timp_executie:.4f}s | Fitness: {individ.fitness}")
        return individ, timp_executie
