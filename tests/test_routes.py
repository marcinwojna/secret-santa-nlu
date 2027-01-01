"""Testy warstwy webowej."""
import pytest

from app.routes import utworz_aplikacje


@pytest.fixture
def klient():
    aplikacja = utworz_aplikacje()
    aplikacja.config.update(TESTING=True)
    return aplikacja.test_client()


def test_health_zwraca_ok(klient):
    odpowiedz = klient.get("/health")
    assert odpowiedz.status_code == 200
    assert odpowiedz.get_json()["status"] == "ok"


def test_strona_glowna_pokazuje_konto_studenta(klient):
    odpowiedz = klient.get("/")
    assert odpowiedz.status_code == 200
    assert b"marcinwojna" in odpowiedz.data


def test_losowanie_zwraca_pary(klient):
    odpowiedz = klient.post("/losuj", data={"uczestnicy": "Ala\nBartek\nCelina\nDarek"})
    assert odpowiedz.status_code == 200
    assert "Darczynca".encode() in odpowiedz.data


def test_za_malo_uczestnikow_zwraca_400(klient):
    odpowiedz = klient.post("/losuj", data={"uczestnicy": "Ala\nBartek"})
    assert odpowiedz.status_code == 400
    assert "co najmniej".encode() in odpowiedz.data


def test_zly_format_wykluczenia_zwraca_400(klient):
    odpowiedz = klient.post(
        "/losuj",
        data={"uczestnicy": "Ala\nBartek\nCelina", "wykluczenia": "Ala Bartek"},
    )
    assert odpowiedz.status_code == 400
