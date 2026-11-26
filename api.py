"""API pentru frontend. Pornire: butonul Run pe start.py (sau: uvicorn api:app --reload)
Documentatie: http://127.0.0.1:8000/docs"""
from fastapi import Body, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from main import genereaza_orar_din_date
from data.incarcare_json import construieste_date_din_json, date_test_ca_json

ALGORITMI = ("genetic", "greedy", "annealing")

app = FastAPI(title="Generator orar liceu")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])

EXEMPLU_INTRARE = date_test_ca_json()


def _verifica_algoritm(algoritm):
    if algoritm not in ALGORITMI:
        raise HTTPException(400, "algoritm trebuie sa fie 'genetic', 'greedy' sau 'annealing'")


@app.get("/api/date-test")
def date_test():
    """Un exemplu de date de intrare (acelasi format ca la POST /api/orar)."""
    return EXEMPLU_INTRARE


@app.get("/api/orar")
def orar_test(algoritm: str = "genetic"):
    """Genereaza orarul pe datele de test."""
    _verifica_algoritm(algoritm)
    return genereaza_orar_din_date(algoritm=algoritm, verbose=False)


@app.post("/api/orar")
def orar_din_date(date: dict = Body(..., examples=[EXEMPLU_INTRARE])):
    """Genereaza orarul din datele introduse de utilizator."""
    algoritm = date.get("algoritm", "genetic")
    _verifica_algoritm(algoritm)
    try:
        cursuri, intervale, sali = construieste_date_din_json(date)
    except ValueError as e:
        raise HTTPException(422, str(e))
    return genereaza_orar_din_date(algoritm=algoritm, cursuri=cursuri,
                                   intervale=intervale, sali=sali, verbose=False)
