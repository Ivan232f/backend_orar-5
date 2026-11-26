class IntervalOrar:
    def __init__(self, zi, ora):
        self.zi = zi
        self.ora = ora
    def __repr__(self):
        return f"{self.zi} - Ora {self.ora}"

class Profesor:
    def __init__(self, id_profesor, nume, preferinte_ore=None):
        self.id_profesor = id_profesor
        self.nume = nume
        self.preferinte_ore = preferinte_ore or []

class Clasa:
    def __init__(self, id_clasa, denumire, numar_elevi):
        self.id_clasa = id_clasa
        self.denumire = denumire
        self.numar_elevi = numar_elevi

class Sala:
    def __init__(self, id_sala, denumire, capacitate):
        self.id_sala = id_sala
        self.denumire = denumire
        self.capacitate = capacitate

class Curs:
    def __init__(self, id_curs, denumire, profesor, clasa, ore_pe_saptamana):
        self.id_curs = id_curs
        self.denumire = denumire
        self.profesor = profesor
        self.clasa = clasa
        self.ore_pe_saptamana = ore_pe_saptamana