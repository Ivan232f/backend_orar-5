"""Logica frontend-ului: datele introduse de utilizator, validarea fiecarui pas
si legatura cu backend-ul (aceleasi functii pe care le foloseste si api.py)."""
import hashlib
import json
import sys
from pathlib import Path

RADACINA = Path(__file__).resolve().parent.parent
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

from data.incarcare_json import construieste_date_din_json, date_test_ca_json
from main import genereaza_orar_din_date

ZILE_POSIBILE = ["Luni", "Marti", "Miercuri", "Joi", "Vineri", "Sambata"]
ETICHETE_ZILE = {"Marti": "Marți", "Sambata": "Sâmbătă"}

ALGORITMI = [
    {
        "cod": "greedy",
        "nume": "Greedy",
        "descriere": "Așază orele pe rând, fiecare în primul loc fără conflicte. "
                     "Nu mai revine asupra alegerilor făcute.",
    },
    {
        "cod": "genetic",
        "nume": "Genetic",
        "descriere": "Pornește de la mai multe orare aleatorii și le îmbunătățește generație "
                     "cu generație, prin selecție, încrucișare și mutație.",
    },
    {
        "cod": "annealing",
        "nume": "Recoacere simulată",
        "descriere": "Pornește de la un orar aleatoriu și face mici schimbări. Acceptă uneori "
                     "și schimbări mai slabe, ca să nu rămână blocat într-un orar mediocru.",
    },
]
NUME_ALGORITM = {a["cod"]: a["nume"] for a in ALGORITMI}

LIMITE = {"ore_pe_zi": (1, 12), "n_prof": (1, 50), "n_clase": (1, 30),
          "n_sali": (1, 30), "n_obiecte": (1, 100)}


# ---------------------------------------------------------------- stare

def stare_noua():
    stare = {
        "zile": ZILE_POSIBILE[:5],
        "ore_pe_zi": 6,
        "n_prof": 3, "n_clase": 2, "n_sali": 2, "n_obiecte": 4,
        "profesori": [], "clase": [], "sali": [], "obiecte": [],
        "algoritm": "genetic",
        "avansat": {"populatie": 50, "generatii": 100, "mutatie": 20},
        "pas_ok": 0,          # ultimul pas validat (0 = niciunul)
        "rezultat": None,
        "istoric": [],        # rezultatele algoritmilor rulati pe aceleasi date
        "istoric_sig": None,
    }
    redimensioneaza(stare)
    return stare


def _potriveste(lista, n, fabrica):
    while len(lista) < n:
        lista.append(fabrica())
    del lista[n:]


def redimensioneaza(stare):
    """Adapteaza listele la numerele din pasul 1, fara sa piarda ce a fost deja scris."""
    _potriveste(stare["profesori"], stare["n_prof"], lambda: {"nume": "", "pref": []})
    _potriveste(stare["clase"], stare["n_clase"], lambda: {"denumire": "", "numar_elevi": ""})
    _potriveste(stare["sali"], stare["n_sali"], lambda: {"denumire": "", "capacitate": ""})
    _potriveste(stare["obiecte"], stare["n_obiecte"],
                lambda: {"denumire": "", "prof": "", "clasa": "", "ore": ""})

    valide = _intervale_valide(stare)
    for p in stare["profesori"]:
        p["pref"] = [x for x in p["pref"] if x in valide]
    for o in stare["obiecte"]:
        if not _id_valid(o["prof"], stare["n_prof"]):
            o["prof"] = ""
        if not _id_valid(o["clasa"], stare["n_clase"]):
            o["clasa"] = ""


def _id_valid(valoare, n):
    return str(valoare).isdigit() and 1 <= int(valoare) <= n


def _intervale_valide(stare):
    return {f"{z}|{o}" for z in stare["zile"] for o in range(1, stare["ore_pe_zi"] + 1)}


def _intreg(text, minim, maxim, eticheta, erori):
    try:
        valoare = int(str(text).strip())
    except ValueError:
        erori.append(f"{eticheta}: scrie un număr întreg.")
        return None
    if not minim <= valoare <= maxim:
        erori.append(f"{eticheta}: valoarea trebuie să fie între {minim} și {maxim}.")
        return None
    return valoare


def _verifica_nume_unice(nume, ce, erori):
    vazute = set()
    for n in nume:
        cheie = n.strip().lower()
        if cheie and cheie in vazute:
            erori.append(f"{ce} „{n.strip()}” apare de două ori. Fiecare trebuie să aibă un nume diferit.")
            return
        vazute.add(cheie)


# ---------------------------------------------------------------- pasul 1

def valori_generale(stare):
    return {
        "zile": list(stare["zile"]), "ore_pe_zi": stare["ore_pe_zi"],
        "n_prof": stare["n_prof"], "n_clase": stare["n_clase"],
        "n_sali": stare["n_sali"], "n_obiecte": stare["n_obiecte"],
    }


def citeste_generale(form):
    zile = [z for z in ZILE_POSIBILE if z in form.getlist("zile")]
    v = {"zile": zile}
    for cheie in LIMITE:
        v[cheie] = form.get(cheie, "")
    erori = []
    if not zile:
        erori.append("Alege cel puțin o zi de școală.")
    etichete = {"ore_pe_zi": "Ore pe zi", "n_prof": "Număr de profesori",
                "n_clase": "Număr de clase", "n_sali": "Număr de săli",
                "n_obiecte": "Număr de obiecte"}
    for cheie, (mn, mx) in LIMITE.items():
        _intreg(v[cheie], mn, mx, etichete[cheie], erori)
    return v, erori


def aplica_generale(stare, v):
    stare["zile"] = v["zile"]
    for cheie in LIMITE:
        stare[cheie] = int(v[cheie])
    redimensioneaza(stare)


# ---------------------------------------------------------------- pasul 2

def citeste_profesori(stare, form):
    valide = _intervale_valide(stare)
    for i, p in enumerate(stare["profesori"]):
        p["nume"] = form.get(f"nume_{i}", "").strip()
        p["pref"] = [x for x in form.getlist(f"pref_{i}") if x in valide]
    erori = []
    for i, p in enumerate(stare["profesori"], start=1):
        if not p["nume"]:
            erori.append(f"Profesorul {i} nu are nume.")
    _verifica_nume_unice([p["nume"] for p in stare["profesori"]], "Profesorul", erori)
    return erori


# ---------------------------------------------------------------- pasul 3

def citeste_clase_sali(stare, form):
    for i, c in enumerate(stare["clase"]):
        c["denumire"] = form.get(f"clasa_nume_{i}", "").strip()
        c["numar_elevi"] = form.get(f"clasa_elevi_{i}", "").strip()
    for i, s in enumerate(stare["sali"]):
        s["denumire"] = form.get(f"sala_nume_{i}", "").strip()
        s["capacitate"] = form.get(f"sala_cap_{i}", "").strip()

    erori = []
    elevi, capacitati = {}, []
    for i, c in enumerate(stare["clase"], start=1):
        if not c["denumire"]:
            erori.append(f"Clasa {i} nu are denumire.")
        nr = _intreg(c["numar_elevi"], 1, 100, f"Clasa {i}, număr de elevi", erori)
        if nr is not None:
            elevi[c["denumire"] or f"Clasa {i}"] = nr
    for i, s in enumerate(stare["sali"], start=1):
        if not s["denumire"]:
            erori.append(f"Sala {i} nu are denumire.")
        cap = _intreg(s["capacitate"], 1, 500, f"Sala {i}, capacitate", erori)
        if cap is not None:
            capacitati.append(cap)
    _verifica_nume_unice([c["denumire"] for c in stare["clase"]], "Clasa", erori)
    _verifica_nume_unice([s["denumire"] for s in stare["sali"]], "Sala", erori)

    if capacitati and not erori:
        cea_mai_mare = max(capacitati)
        for nume, nr in elevi.items():
            if nr > cea_mai_mare:
                erori.append(f"Nicio sală nu are loc pentru clasa {nume} ({nr} elevi). "
                             f"Cea mai mare sală are {cea_mai_mare} locuri.")
    return erori


# ---------------------------------------------------------------- pasul 4

def citeste_obiecte(stare, form):
    for i, o in enumerate(stare["obiecte"]):
        o["denumire"] = form.get(f"obiect_nume_{i}", "").strip()
        o["prof"] = form.get(f"obiect_prof_{i}", "")
        o["clasa"] = form.get(f"obiect_clasa_{i}", "")
        o["ore"] = form.get(f"obiect_ore_{i}", "").strip()

    erori = []
    ore_maxime = len(stare["zile"]) * stare["ore_pe_zi"]
    for i, o in enumerate(stare["obiecte"], start=1):
        if not o["denumire"]:
            erori.append(f"Obiectul {i} nu are denumire.")
        if not _id_valid(o["prof"], stare["n_prof"]):
            erori.append(f"Obiectul {i}: alege profesorul.")
        if not _id_valid(o["clasa"], stare["n_clase"]):
            erori.append(f"Obiectul {i}: alege clasa.")
        _intreg(o["ore"], 1, ore_maxime, f"Obiectul {i}, ore pe săptămână", erori)
    return erori


# ---------------------------------------------------------------- pasul 5

def citeste_algoritm(stare, form):
    erori = []
    algoritm = form.get("algoritm", "")
    if algoritm not in NUME_ALGORITM:
        erori.append("Alege unul dintre cei 3 algoritmi.")
        return erori
    stare["algoritm"] = algoritm

    if algoritm == "genetic":
        av = stare["avansat"]
        av["populatie"] = form.get("populatie", av["populatie"])
        av["generatii"] = form.get("generatii", av["generatii"])
        av["mutatie"] = form.get("mutatie", av["mutatie"])
        p = _intreg(av["populatie"], 10, 500, "Mărimea populației", erori)
        g = _intreg(av["generatii"], 10, 1000, "Numărul de generații", erori)
        m = _intreg(av["mutatie"], 1, 100, "Rata de mutație (%)", erori)
        if not erori:
            av["populatie"], av["generatii"], av["mutatie"] = p, g, m
    return erori


# ---------------------------------------------------------------- legatura cu backend-ul

def construieste_json(stare):
    """Datele introduse, in formatul pe care il asteapta backend-ul (vezi README)."""
    ore = stare["ore_pe_zi"]
    valide = _intervale_valide(stare)
    profesori = []
    for i, p in enumerate(stare["profesori"], start=1):
        pref = []
        for cheie in p["pref"]:
            if cheie in valide:
                zi, ora = cheie.split("|")
                pref.append([zi, int(ora)])
        profesori.append({"id": i, "nume": p["nume"], "preferinte_ore": pref})
    return {
        "algoritm": stare["algoritm"],
        "zile": list(stare["zile"]),
        "ore_pe_zi": ore,
        "profesori": profesori,
        "clase": [{"id": i, "denumire": c["denumire"], "numar_elevi": int(c["numar_elevi"])}
                  for i, c in enumerate(stare["clase"], start=1)],
        "sali": [{"id": i, "denumire": s["denumire"], "capacitate": int(s["capacitate"])}
                 for i, s in enumerate(stare["sali"], start=1)],
        "cursuri": [{"id": i, "denumire": o["denumire"], "id_profesor": int(o["prof"]),
                     "id_clasa": int(o["clasa"]), "ore_pe_saptamana": int(o["ore"])}
                    for i, o in enumerate(stare["obiecte"], start=1)],
    }


def _semnatura(stare):
    date = construieste_json(stare)
    date.pop("algoritm")
    return hashlib.md5(json.dumps(date, sort_keys=True).encode()).hexdigest()


def genereaza(stare):
    """Ruleaza algoritmul ales. Ridica ValueError (mesaj clar) daca datele nu pot forma un orar."""
    date = construieste_json(stare)
    cursuri, intervale, sali = construieste_date_din_json(date)  # verifica fezabilitatea

    algoritm = stare["algoritm"]
    parametri = {}
    if algoritm == "genetic":
        av = stare["avansat"]
        parametri = {"marime_populatie": int(av["populatie"]),
                     "max_generatii": int(av["generatii"]),
                     "rata_mutatie": int(av["mutatie"]) / 100}

    rez = genereaza_orar_din_date(algoritm=algoritm, cursuri=cursuri, intervale=intervale,
                                  sali=sali, verbose=False, **parametri)

    # copie a datelor la momentul generarii, ca rezultatul sa ramana coerent
    rez["zile"] = list(stare["zile"])
    rez["ore_pe_zi"] = stare["ore_pe_zi"]
    rez["clase"] = [c["denumire"] for c in stare["clase"]]
    rez["profesori"] = [p["nume"] for p in stare["profesori"]]
    rez["conflicte"] = gaseste_conflicte(rez["orar"], stare)
    stare["rezultat"] = rez

    sig = _semnatura(stare)
    if stare["istoric_sig"] != sig:
        stare["istoric"], stare["istoric_sig"] = [], sig
    stare["istoric"] = [x for x in stare["istoric"] if x["algoritm"] != algoritm]
    stare["istoric"].append({k: rez[k] for k in
                             ("algoritm", "fitness", "conflicte_dure", "penalizari_moi", "timp_executie")})
    return rez


def gaseste_conflicte(orar, stare):
    """Explica in cuvinte conflictele dure ramase in orar (ca sa stie utilizatorul ce sa schimbe)."""
    ordine = {z: i for i, z in enumerate(ZILE_POSIBILE)}
    grupe = {"profesor": {}, "clasa": {}, "sala": {}}
    for r in orar:
        for camp, grup in grupe.items():
            grup.setdefault((r["zi"], r["ora"], r[camp]), 0)
            grup[(r["zi"], r["ora"], r[camp])] += 1

    mesaje = []  # (zi, ora, text)
    sabloane = {
        "profesor": "{nume} are {n} ore în același timp.",
        "clasa": "clasa {nume} are {n} ore în același timp.",
        "sala": "{nume} este folosită de {n} clase în același timp.",
    }
    for camp, grup in grupe.items():
        for (zi, ora, nume), n in grup.items():
            if n > 1:
                mesaje.append((zi, ora, sabloane[camp].format(nume=nume, n=n)))

    capacitati = {s["denumire"]: int(s["capacitate"]) for s in stare["sali"]}
    elevi = {c["denumire"]: int(c["numar_elevi"]) for c in stare["clase"]}
    for r in orar:
        cap, nr = capacitati.get(r["sala"]), elevi.get(r["clasa"])
        if cap is not None and nr is not None and cap < nr:
            mesaje.append((r["zi"], r["ora"],
                           f"clasa {r['clasa']} ({nr} elevi) nu încape în {r['sala']} (capacitate {cap})."))

    mesaje.sort(key=lambda m: (ordine.get(m[0], 99), m[1]))
    return [f"{ETICHETE_ZILE.get(zi, zi)}, ora {ora}: {text}" for zi, ora, text in mesaje]


# ---------------------------------------------------------------- date exemplu

def incarca_exemplu(stare):
    """Pune in formular datele de test ale backend-ului (acelasi exemplu ca GET /api/date-test)."""
    ex = date_test_ca_json()
    nou = stare_noua()
    nou["zile"] = list(ex["zile"])
    nou["ore_pe_zi"] = ex["ore_pe_zi"]

    harta_prof = {p["id"]: str(i) for i, p in enumerate(ex["profesori"], start=1)}
    harta_clasa = {c["id"]: str(i) for i, c in enumerate(ex["clase"], start=1)}
    nou["profesori"] = [{"nume": p["nume"], "pref": [f"{z}|{o}" for z, o in p["preferinte_ore"]]}
                        for p in ex["profesori"]]
    nou["clase"] = [{"denumire": c["denumire"], "numar_elevi": str(c["numar_elevi"])} for c in ex["clase"]]
    nou["sali"] = [{"denumire": s["denumire"], "capacitate": str(s["capacitate"])} for s in ex["sali"]]
    nou["obiecte"] = [{"denumire": c["denumire"], "prof": harta_prof[c["id_profesor"]],
                       "clasa": harta_clasa[c["id_clasa"]], "ore": str(c["ore_pe_saptamana"])}
                      for c in ex["cursuri"]]
    nou["n_prof"], nou["n_clase"] = len(nou["profesori"]), len(nou["clase"])
    nou["n_sali"], nou["n_obiecte"] = len(nou["sali"]), len(nou["obiecte"])
    nou["pas_ok"] = 4
    stare.clear()
    stare.update(nou)


# ---------------------------------------------------------------- afisare

def rezumat(stare):
    """Cifrele afisate in pasul 5, inainte de generare."""
    intervale = len(stare["zile"]) * stare["ore_pe_zi"]
    ore = sum(int(o["ore"]) for o in stare["obiecte"] if str(o["ore"]).isdigit())
    return {"intervale": intervale, "ore": ore, "locuri": intervale * len(stare["sali"])}


def grila(orar, filtru):
    """{(zi, ora): [randuri]} pentru randurile care trec de filtru."""
    rezultat = {}
    for r in orar:
        if filtru(r):
            rezultat.setdefault((r["zi"], r["ora"]), []).append(r)
    return rezultat


def culoare(nume):
    """Nuanta (0-359) stabila pentru o disciplina, ca aceeasi materie sa aiba aceeasi culoare."""
    return sum(ord(c) * (i + 3) for i, c in enumerate(nume or "")) * 37 % 360
