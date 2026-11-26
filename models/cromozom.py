from algorithms.fitness import evalueaza_fitness, numara_conflicte_dure


class OrarIndividual:
    def __init__(self, gene, cursuri_disponibile, intervale_orare, sali):
        self.gene = gene
        self.cursuri_disponibile = cursuri_disponibile
        self.intervale_orare = intervale_orare
        self.sali = sali
        self.fitness = evalueaza_fitness(self.gene)

    def reevalueaza(self):
        self.fitness = evalueaza_fitness(self.gene)
        return self.fitness

    @property
    def conflicte_dure(self):
        return numara_conflicte_dure(self.gene)
