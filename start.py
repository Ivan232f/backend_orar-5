"""Porneste aplicatia (formular + generator de orar) cu un singur click.
Deschide singur browserul la pagina de start. Oprire: Ctrl+C in terminal."""
import threading
import time
import webbrowser

from frontend.app import app

ADRESA = "127.0.0.1"
PORT = 5050  # nu folosim 5000, pe macOS e ocupat de AirPlay


def deschide_browser():
    time.sleep(1.2)
    webbrowser.open(f"http://{ADRESA}:{PORT}/")


if __name__ == "__main__":
    print(f"Aplicatia ruleaza la http://{ADRESA}:{PORT}/  (Ctrl+C pentru oprire)")
    threading.Thread(target=deschide_browser, daemon=True).start()
    app.run(host=ADRESA, port=PORT, debug=False)
