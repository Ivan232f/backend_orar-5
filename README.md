# Generator de orar pentru liceu (backend)

Genereaza un orar scolar cu 3 algoritmi: genetic, greedy si recoacere simulata (annealing).

## Rulare (VS Code)
Deschide folderul in VS Code, apoi in terminal, pe rand:
```
python3 -m venv .venv                 # pe Windows: python -m venv .venv
source .venv/bin/activate             # pe Windows: .venv\Scripts\activate
pip install -r requirements.txt
python start.py
```
`start.py` porneste aplicatia si deschide browserul la http://127.0.0.1:5050/

Alte comenzi:
```
python main.py                              # rulare in consola
python -m unittest discover -s tests -v     # teste (backend + frontend)
python start_api.py                         # doar API-ul FastAPI, documentatie la http://127.0.0.1:8000/docs
```

## Frontend (folderul `frontend/`)
Aplicatie Flask in 6 pasi: 1. date generale (zile, ore pe zi, cati profesori / clase / sali / obiecte),
2. numele profesorilor (cu ore preferate, optional), 3. clase si sali, 4. obiectele (profesor, clasa, ore pe saptamana),
5. alegerea algoritmului (Greedy, Genetic sau Recoacere simulata), 6. orarul generat (pe clase, pe profesori sau lista completa, export CSV).
Frontend-ul foloseste aceleasi functii ca API-ul (`construieste_date_din_json` si `genereaza_orar_din_date`),
deci verificarile si mesajele de eroare sunt cele din backend.

## API
| Metoda | Ruta | Ce face |
|---|---|---|
| GET | `/api/date-test` | Arata un exemplu de date de intrare (formatul pe care il trimite frontendul) |
| POST | `/api/orar` | Primeste datele utilizatorului (profesori, clase, sali, cursuri) si returneaza orarul |
| GET | `/api/orar?algoritm=genetic` | Orar pe datele de test (genetic / greedy / annealing) |

### Date de intrare (POST /api/orar)
```json
{
  "algoritm": "genetic",
  "zile": ["Luni", "Marti", "Miercuri", "Joi", "Vineri"],
  "ore_pe_zi": 6,
  "profesori": [{"id": 1, "nume": "Prof. Popescu", "preferinte_ore": [["Luni", 1], ["Luni", 2]]}],
  "clase": [{"id": 1, "denumire": "X-A", "numar_elevi": 26}],
  "sali": [{"id": 1, "denumire": "Sala 101", "capacitate": 30}],
  "cursuri": [{"id": 1, "denumire": "Matematica", "id_profesor": 1, "id_clasa": 1, "ore_pe_saptamana": 4}]
}
```
`zile`, `ore_pe_zi` si `preferinte_ore` sunt optionale. `algoritm` poate fi `genetic`, `greedy` sau `annealing`.
Daca datele sunt gresite sau imposibil de programat, API-ul raspunde cu eroare 422 si un mesaj clar in `detail`.

### Raspuns
```json
{
  "algoritm": "genetic",
  "fitness": 9810,
  "conflicte_dure": 0,
  "penalizari_moi": 19,
  "timp_executie": 0.42,
  "orar": [
    {"zi": "Luni", "ora": 1, "clasa": "XI-A", "disciplina": "Fizica",
     "profesor": "Prof. Dumitrescu", "sala": "Sala 101"}
  ]
}
```
`conflicte_dure = 0` inseamna orar valid. Daca nu e 0, frontendul ar trebui sa afiseze un avertisment.

## Structura
- `algorithms/` fitness.py (restrictii si punctaj), genetic.py, greedy.py, annealing.py
- `models/` entitati.py, cromozom.py
- `data/` date_test.py (date de test), incarcare_json.py (date introduse de utilizator)
- `tests/` teste automate
