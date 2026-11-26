import time
from models.cromozom import OrarIndividual
from algorithms.fitness import evalueaza_fitness


class AlgoritmGreedyOrar:
    def __init__(self, cursuri, intervale, sali):
        self.cursuri = cursuri
        self.intervale = intervale
        self.sali = sali

    def _cost_alocare(self, curs, interval, sala, gene_existente):
        # Estimeaza rapid conflictele dure si preferintele pentru o singura gena
        cost = 0

        if sala.capacitate < curs.clasa.numar_elevi:
            cost += 1000

        for g in gene_existente:
            g_interval = (g['interval'].zi, g['interval'].ora)
            nou_interval = (interval.zi, interval.ora)

            if g_interval == nou_interval:
                if g['curs'].profesor.id_profesor == curs.profesor.id_profesor:
                    cost += 1000
                if g['curs'].clasa.id_clasa == curs.clasa.id_clasa:
                    cost += 1000
                if g['sala'].id_sala == sala.id_sala:
                    cost += 1000

        if curs.profesor.preferinte_ore and (interval.zi, interval.ora) not in curs.profesor.preferinte_ore:
            cost += 10

        return cost

    def ruleaza(self):
        start_time = time.time()
        gene = []

        for curs in self.cursuri:
            for _ in range(curs.ore_pe_saptamana):
                cea_mai_buna_alegere = None
                cel_mai_mic_cost = float('inf')

                for interval in self.intervale:
                    for sala in self.sali:
                        cost = self._cost_alocare(curs, interval, sala, gene)
                        if cost < cel_mai_mic_cost:
                            cel_mai_mic_cost = cost
                            cea_mai_buna_alegere = (interval, sala)
                        if cel_mai_mic_cost == 0:
                            break
                    if cel_mai_mic_cost == 0:
                        break

                interval_ales, sala_aleasa = cea_mai_buna_alegere
                gene.append({
                    'curs': curs,
                    'interval': interval_ales,
                    'sala': sala_aleasa
                })

        individ = OrarIndividual(gene, self.cursuri, self.intervale, self.sali)
        individ.fitness = evalueaza_fitness(individ.gene)

        end_time = time.time()
        timp_executie = end_time - start_time
        print(f"Timp de executie (Greedy): {timp_executie:.4f} secunde | Fitness: {individ.fitness}")
        return individ, timp_executie