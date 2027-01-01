"""Testy logiki losowania."""
import random

import pytest

from app.draw import BladLosowania, losuj, sprawdz_uczestnikow

UCZESTNICY = ["Ala", "Bartek", "Celina", "Darek", "Ewa"]


def test_nikt_nie_losuje_samego_siebie():
    """Najwazniejsza wlasciwosc Secret Santa - brak punktu stalego."""
    for ziarno in range(100):
        pary = losuj(UCZESTNICY, rng=random.Random(ziarno))
        for darczynca, obdarowany in pary.items():
            assert darczynca != obdarowany


def test_kazdy_obdarowuje_i_jest_obdarowany_dokladnie_raz():
    pary = losuj(UCZESTNICY, rng=random.Random(7))
    assert sorted(pary.keys()) == sorted(UCZESTNICY)
    assert sorted(pary.values()) == sorted(UCZESTNICY)


def test_za_malo_uczestnikow_konczy_sie_bledem():
    with pytest.raises(BladLosowania):
        losuj(["Ala", "Bartek"])


def test_powtorzone_imiona_sa_odrzucane():
    with pytest.raises(BladLosowania):
        sprawdz_uczestnikow(["Ala", "ala", "Bartek"])


def test_puste_wiersze_sa_pomijane():
    assert sprawdz_uczestnikow(["Ala", "  ", "Bartek", "", "Celina"]) == ["Ala", "Bartek", "Celina"]


def test_wykluczenia_sa_respektowane():
    pary = losuj(UCZESTNICY, wykluczenia=[("Ala", "Bartek")], rng=random.Random(3))
    assert pary["Ala"] != "Bartek"
    assert pary["Bartek"] != "Ala"


def test_niemozliwe_wykluczenia_zglaszaja_blad():
    with pytest.raises(BladLosowania):
        losuj(["Ala", "Bartek", "Celina"],
              wykluczenia=[("Ala", "Bartek"), ("Bartek", "Celina"), ("Celina", "Ala")])
