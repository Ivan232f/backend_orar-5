"""Transforma datele introduse de utilizator (JSON) in obiectele programului
si verifica ca orarul este fezabil (destule ore, destule sali etc.)."""
from models.entitati import IntervalOrar, Profesor, Clasa, Sala, Curs

ZILE_IMPLICITE = ["Luni", "Marti", "Miercuri", "Joi", "Vineri"]


def construieste_date_din_json(date):
    """Returneaza (cursuri, intervale, sali). Ridica ValueError cu mesaj clar
    daca datele lipsesc sau sunt imposibil de programat."""
    try:
        zile = date.get("zile") or ZILE_IMPLICITE
        ore_pe_zi = int(date.get("ore_pe_zi", 6))
        intervale = [IntervalOrar(zi, ora) for zi in zile for ora in range(1, ore_pe_zi + 1)]

        profesori = {
            p["id"]: Profesor(
                p["id"], p["nume"],
                preferinte_ore=[(zi, int(ora)) for zi, ora in p.get("preferinte_ore", [])],
            )
            for p in date["profesori"]
        }
        clase = {c["id"]: Clasa(c["id"], c["denumire"], int(c["numar_elevi"])) for c in date["clase"]}
        sali = [Sala(s["id"], s["denumire"], int(s["capacitate"])) for s in date["sali"]]

        cursuri = []
        for c in date["cursuri"]:
            if c["id_profesor"] not in profesori:
                raise ValueError(f"Cursul '{c['denumire']}' are un profesor inexistent (id {c['id_profesor']}).")
            if c["id_clasa"] not in clase:
                raise ValueError(f"Cursul '{c['denumire']}' are o clasa inexistenta (id {c['id_clasa']}).")
            cursuri.append(Curs(c["id"], c["denumire"], profesori[c["id_profesor"]],
                                clase[c["id_clasa"]], int(c["ore_pe_saptamana"])))
    except KeyError as e:
        raise ValueError(f"Lipseste un camp din datele de intrare: {e}") from e
    except (TypeError, AttributeError) as e:
        raise ValueError("Datele de intrare nu au formatul corect.") from e

    _verifica_fezabilitate(cursuri, intervale, sali)
    return cursuri, intervale, sali


def _verifica_fezabilitate(cursuri, intervale, sali):
    """Mesaje clare pentru cazurile in care orarul nu poate exista deloc."""
    if not sali:
        raise ValueError("Trebuie sa existe cel putin o sala.")
    if not cursuri:
        raise ValueError("Trebuie sa existe cel putin un curs.")

    sloturi = len(intervale)
    ore_prof, ore_clasa = {}, {}
    for c in cursuri:
        if c.ore_pe_saptamana < 1:
            raise ValueError(f"Cursul '{c.denumire}' trebuie sa aiba cel putin o ora pe saptamana.")
        ore_prof[c.profesor.nume] = ore_prof.get(c.profesor.nume, 0) + c.ore_pe_saptamana
        ore_clasa[c.clasa.denumire] = ore_clasa.get(c.clasa.denumire, 0) + c.ore_pe_saptamana

    for nume, ore in ore_prof.items():
        if ore > sloturi:
            raise ValueError(f"{nume} are {ore} ore pe saptamana, dar saptamana are doar {sloturi} intervale.")
    for nume, ore in ore_clasa.items():
        if ore > sloturi:
            raise ValueError(f"Clasa {nume} are {ore} ore pe saptamana, dar saptamana are doar {sloturi} intervale.")
    total = sum(c.ore_pe_saptamana for c in cursuri)
    if total > sloturi * len(sali):
        raise ValueError(f"Sunt {total} ore de programat, dar salile ofera doar {sloturi * len(sali)} locuri pe saptamana.")


def date_test_ca_json():
    """Datele de test in formatul acceptat de API (exemplu de intrare pentru frontend)."""
    from data.date_test import incarca_date_test
    cursuri, intervale, sali = incarca_date_test()
    profesori, clase = {}, {}
    for c in cursuri:
        profesori[c.profesor.id_profesor] = c.profesor
        clase[c.clasa.id_clasa] = c.clasa
    return {
        "algoritm": "genetic",
        "zile": ZILE_IMPLICITE,
        "ore_pe_zi": 6,
        "profesori": [{"id": p.id_profesor, "nume": p.nume,
                       "preferinte_ore": [list(x) for x in p.preferinte_ore]}
                      for p in profesori.values()],
        "clase": [{"id": c.id_clasa, "denumire": c.denumire, "numar_elevi": c.numar_elevi}
                  for c in clase.values()],
        "sali": [{"id": s.id_sala, "denumire": s.denumire, "capacitate": s.capacitate}
                 for s in sali],
        "cursuri": [{"id": c.id_curs, "denumire": c.denumire,
                     "id_profesor": c.profesor.id_profesor, "id_clasa": c.clasa.id_clasa,
                     "ore_pe_saptamana": c.ore_pe_saptamana} for c in cursuri],
    }
