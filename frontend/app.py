"""Frontend-ul generatorului de orar (Flask).

Utilizatorul trece prin 5 pasi (date generale, profesori, clase si sali, obiecte,
algoritm) si apoi vede orarul. Datele se tin in memorie, pe sesiunea browserului."""
import csv
import io
import secrets

from flask import (Flask, Response, abort, flash, g, redirect, render_template,
                   request, session, url_for)

from frontend import logica as L

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

SESIUNI = {}  # id sesiune -> datele introduse de utilizator

PASI = [(1, "Date generale"), (2, "Profesori"), (3, "Clase și săli"),
        (4, "Obiecte"), (5, "Algoritm"), (6, "Orar")]


@app.before_request
def incarca_stare():
    if request.endpoint == "static":
        return
    sid = session.get("sid")
    if sid not in SESIUNI:
        sid = secrets.token_hex(8)
        session["sid"] = sid
        SESIUNI[sid] = L.stare_noua()
    g.stare = SESIUNI[sid]


@app.context_processor
def date_comune():
    stare = getattr(g, "stare", None)
    return {"stare": stare, "pasi": PASI, "algoritmi": L.ALGORITMI,
            "nume_algoritm": L.NUME_ALGORITM, "zile_posibile": L.ZILE_POSIBILE}


@app.template_filter("zi")
def zi_afisata(zi):
    return L.ETICHETE_ZILE.get(zi, zi)


app.add_template_filter(L.culoare, "culoare")


def _eroare_pas(sablon, erori, **context):
    return render_template(sablon, erori=erori, **context)


# ---------------------------------------------------------------- navigare

@app.route("/")
def index():
    return redirect(url_for("pas", n=1))


@app.route("/pas/<int:n>", methods=["GET", "POST"])
def pas(n):
    if n not in (1, 2, 3, 4, 5):
        abort(404)
    stare = g.stare
    if n > stare["pas_ok"] + 1:  # nu se poate sari peste pasi
        return redirect(url_for("pas", n=stare["pas_ok"] + 1))
    return {1: pas_1, 2: pas_2, 3: pas_3, 4: pas_4, 5: pas_5}[n](stare)


def _mergi_la_urmatorul(stare, n):
    stare["pas_ok"] = n
    return redirect(url_for("pas", n=n + 1))


def pas_1(stare):
    if request.method == "POST":
        v, erori = L.citeste_generale(request.form)
        if erori:
            return _eroare_pas("pas1.html", erori, pas_curent=1, v=v)
        L.aplica_generale(stare, v)
        return _mergi_la_urmatorul(stare, 1)
    return _eroare_pas("pas1.html", [], pas_curent=1, v=L.valori_generale(stare))


def pas_2(stare):
    if request.method == "POST":
        erori = L.citeste_profesori(stare, request.form)
        if not erori:
            return _mergi_la_urmatorul(stare, 2)
        return _eroare_pas("pas2.html", erori, pas_curent=2)
    return _eroare_pas("pas2.html", [], pas_curent=2)


def pas_3(stare):
    if request.method == "POST":
        erori = L.citeste_clase_sali(stare, request.form)
        if not erori:
            return _mergi_la_urmatorul(stare, 3)
        return _eroare_pas("pas3.html", erori, pas_curent=3)
    return _eroare_pas("pas3.html", [], pas_curent=3)


def pas_4(stare):
    if request.method == "POST":
        erori = L.citeste_obiecte(stare, request.form)
        if not erori:
            return _mergi_la_urmatorul(stare, 4)
        return _eroare_pas("pas4.html", erori, pas_curent=4)
    return _eroare_pas("pas4.html", [], pas_curent=4)


def pas_5(stare):
    context = {"pas_curent": 5, "rez": L.rezumat(stare)}
    if request.method == "POST":
        erori = L.citeste_algoritm(stare, request.form)
        if not erori:
            try:
                L.genereaza(stare)
            except ValueError as e:  # date imposibil de programat (mesaj clar din backend)
                erori.append(str(e))
            except Exception as e:  # nu lasam utilizatorul pe o pagina de eroare goala
                erori.append(f"Generarea a eșuat: {e}")
            else:
                stare["pas_ok"] = 5
                return redirect(url_for("rezultat"))
        return _eroare_pas("pas5.html", erori, **context)
    return _eroare_pas("pas5.html", [], **context)


# ---------------------------------------------------------------- date exemplu / reset

@app.route("/exemplu", methods=["POST"])
def exemplu():
    L.incarca_exemplu(g.stare)
    flash("Am încărcat datele de exemplu. Le poți modifica sau poți continua mai departe.")
    return redirect(url_for("pas", n=1))


@app.route("/reset", methods=["POST"])
def reset():
    g.stare.clear()
    g.stare.update(L.stare_noua())
    return redirect(url_for("pas", n=1))


# ---------------------------------------------------------------- rezultat

@app.route("/rezultat")
def rezultat():
    stare = g.stare
    rez = stare["rezultat"]
    if not rez:
        return redirect(url_for("pas", n=min(stare["pas_ok"] + 1, 5)))

    mod = request.args.get("mod", "clasa")
    if mod not in ("clasa", "profesor", "lista"):
        mod = "clasa"
    elemente = rez["clase"] if mod == "clasa" else rez["profesori"]
    ales = request.args.get("elem")
    if ales not in elemente:
        ales = elemente[0] if elemente else None

    ordine = {z: i for i, z in enumerate(rez["zile"])}
    lista = sorted(rez["orar"], key=lambda r: (ordine.get(r["zi"], 99), r["ora"], r["clasa"]))
    camp = "clasa" if mod == "clasa" else "profesor"
    tabel = L.grila(rez["orar"], lambda r: r[camp] == ales) if mod != "lista" else {}

    return render_template("rezultat.html", pas_curent=6, r=rez, mod=mod, elemente=elemente,
                           ales=ales, tabel=tabel, lista=lista, istoric=stare["istoric"])


@app.route("/rezultat.csv")
def rezultat_csv():
    rez = g.stare["rezultat"]
    if not rez:
        abort(404)
    ordine = {z: i for i, z in enumerate(rez["zile"])}
    iesire = io.StringIO()
    scriitor = csv.writer(iesire)
    scriitor.writerow(["Zi", "Ora", "Clasa", "Disciplina", "Profesor", "Sala"])
    for r in sorted(rez["orar"], key=lambda r: (ordine.get(r["zi"], 99), r["ora"], r["clasa"])):
        scriitor.writerow([L.ETICHETE_ZILE.get(r["zi"], r["zi"]), r["ora"], r["clasa"],
                           r["disciplina"], r["profesor"], r["sala"]])
    # utf-8-sig, ca Excel sa afiseze corect diacriticele
    continut = "\ufeff" + iesire.getvalue()
    return Response(continut, mimetype="text/csv; charset=utf-8",
                    headers={"Content-Disposition": "attachment; filename=orar.csv"})
