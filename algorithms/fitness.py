"""Functia de fitness: restrictii dure (conflicte) si moi (preferinte, ferestre)."""

PENALIZARE_CONFLICT_DUR = 1000
PENALIZARE_MOALE = 10
SCOR_MAXIM = 10000


def analizeaza_orar(gene):
    """Returneaza (conflicte_dure, penalizari_moi) pentru o lista de gene."""
    conflicte_dure = 0
    penalizari_moi = 0

    profesori_ocupati = {}
    clase_ocupate = {}
    sali_ocupate = {}
    orar_pe_clase = {}

    for g in gene:
        curs = g['curs']
        interval = (g['interval'].zi, g['interval'].ora)
        sala = g['sala']

        # 1. Dura: capacitate sala
        if sala.capacitate < curs.clasa.numar_elevi:
            conflicte_dure += 1

        # 2. Dura: suprapunere profesor
        ocupati = profesori_ocupati.setdefault(interval, set())
        if curs.profesor.id_profesor in ocupati:
            conflicte_dure += 1
        else:
            ocupati.add(curs.profesor.id_profesor)

        # 3. Dura: suprapunere clasa
        ocupate = clase_ocupate.setdefault(interval, set())
        if curs.clasa.id_clasa in ocupate:
            conflicte_dure += 1
        else:
            ocupate.add(curs.clasa.id_clasa)

        # 4. Dura: suprapunere sala
        ocupate_s = sali_ocupate.setdefault(interval, set())
        if sala.id_sala in ocupate_s:
            conflicte_dure += 1
        else:
            ocupate_s.add(sala.id_sala)

        # Date pentru ferestre (restrictie moale)
        zile = orar_pe_clase.setdefault(curs.clasa.id_clasa, {})
        zile.setdefault(g['interval'].zi, []).append(g['interval'].ora)

        # 5. Moale: preferinte profesor
        if curs.profesor.preferinte_ore and interval not in curs.profesor.preferinte_ore:
            penalizari_moi += 1

    # Ferestre libere pentru clase
    for zile in orar_pe_clase.values():
        for ore in zile.values():
            ore_sortate = sorted(set(ore))
            if len(ore_sortate) > 1:
                ferestre = (ore_sortate[-1] - ore_sortate[0] + 1) - len(ore_sortate)
                penalizari_moi += ferestre * 2

    return conflicte_dure, penalizari_moi


def numara_conflicte_dure(gene):
    """Numarul de conflicte dure (0 = orar valid)."""
    return analizeaza_orar(gene)[0]


def numara_penalizari_moi(gene):
    return analizeaza_orar(gene)[1]


def evalueaza_fitness(gene):
    """Scor mai mare = orar mai bun. Nu mai este taiat la 0, ca sa existe gradient."""
    dure, moi = analizeaza_orar(gene)
    return SCOR_MAXIM - dure * PENALIZARE_CONFLICT_DUR - moi * PENALIZARE_MOALE
