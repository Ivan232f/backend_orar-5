# Generator de orar pentru liceu (backend)

Genereaza un orar scolar cu 3 algoritmi: genetic, greedy si recoacere simulata (annealing).

## Rulare
```
pip install -r requirements.txt
python main.py                              # rulare in consola
python -m unittest discover -s tests -v     # teste
python start.py                             # API pentru frontend (sau butonul Run din VS Code)
```
Documentatia API: http://127.0.0.1:8000/docs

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
