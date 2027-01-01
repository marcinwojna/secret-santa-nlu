"""Warstwa webowa aplikacji Secret Santa NLU."""
from flask import Flask, render_template, request

from app import WERSJA
from app.draw import BladLosowania, losuj, sprawdz_uczestnikow

STUDENT = "marcinwojna"
UCZELNIA = "WSB-NLU"


def utworz_aplikacje():
    aplikacja = Flask(__name__, template_folder="../templates", static_folder="../static")

    @aplikacja.context_processor
    def wspolne():
        return {"wersja": WERSJA, "student": STUDENT, "uczelnia": UCZELNIA}

    @aplikacja.get("/health")
    def health():
        return {"status": "ok", "wersja": WERSJA}, 200

    @aplikacja.get("/")
    def strona_glowna():
        return render_template("index.html", uczestnicy_tekst="", wykluczenia_tekst="")

    @aplikacja.post("/losuj")
    def wykonaj_losowanie():
        uczestnicy_tekst = request.form.get("uczestnicy", "")
        wykluczenia_tekst = request.form.get("wykluczenia", "")
        uczestnicy = [w for w in uczestnicy_tekst.splitlines()]
        wykluczenia = []
        for nr, linia in enumerate(wykluczenia_tekst.splitlines(), start=1):
            if not linia.strip():
                continue
            czesci = [c.strip() for c in linia.split(",")]
            if len(czesci) != 2 or not all(czesci):
                return (
                    render_template(
                        "index.html",
                        blad=f"Wiersz {nr} wykluczen ma zly format. Oczekiwano: Imie1, Imie2",
                        uczestnicy_tekst=uczestnicy_tekst,
                        wykluczenia_tekst=wykluczenia_tekst,
                    ),
                    400,
                )
            wykluczenia.append((czesci[0], czesci[1]))

        try:
            znani = set(sprawdz_uczestnikow(uczestnicy))
            for a, b in wykluczenia:
                for imie in (a, b):
                    if imie not in znani:
                        raise BladLosowania(
                            f"Wykluczenie wskazuje na '{imie}', kogo nie ma na liscie uczestnikow."
                        )
            pary = losuj(uczestnicy, wykluczenia)
        except BladLosowania as e:
            return (
                render_template(
                    "index.html",
                    blad=str(e),
                    uczestnicy_tekst=uczestnicy_tekst,
                    wykluczenia_tekst=wykluczenia_tekst,
                ),
                400,
            )

        return render_template(
            "index.html",
            pary=sorted(pary.items()),
            uczestnicy_tekst=uczestnicy_tekst,
            wykluczenia_tekst=wykluczenia_tekst,
        )

    @aplikacja.errorhandler(404)
    def nie_znaleziono(_):
        return render_template("index.html", blad="Nie ma takiej strony."), 404

    return aplikacja
