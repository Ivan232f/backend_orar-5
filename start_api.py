"""Porneste doar API-ul (FastAPI), fara formular. Util pentru integrari.
Deschide singur browserul la pagina cu documentatia API."""
import threading
import time
import webbrowser

import uvicorn


def deschide_browser():
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:8000/docs")


if __name__ == "__main__":
    threading.Thread(target=deschide_browser, daemon=True).start()
    uvicorn.run("api:app", host="127.0.0.1", port=8000)
