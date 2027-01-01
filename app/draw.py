"""Logika losowania Secret Santa.

Losowanie musi spelniac dwa warunki:
1. nikt nie moze wylosowac samego siebie,
2. kazdy uczestnik obdarowuje dokladnie jedna osobe i jest obdarowany raz.

Permutacja bez punktow stalych nazywa sie nieporzadkiem (derangement).
Uzywamy algorytmu Sattolo, ktory generuje losowy cykl obejmujacy wszystkie
elementy - z definicji nie ma w nim punktu stalego.
"""
import random

MIN_UCZESTNIKOW = 3
MAX_UCZESTNIKOW = 50
MAX_DLUGOSC_IMIENIA = 30


class BladLosowania(Exception):
    """Zglaszany, gdy losowanie nie jest mozliwe przy podanych ograniczeniach."""


def sprawdz_uczestnikow(uczestnicy):
    """Waliduje liste uczestnikow i zwraca ja w postaci oczyszczonej."""
    oczyszczeni = [u.strip() for u in uczestnicy if u and u.strip()]
    if len(oczyszczeni) < MIN_UCZESTNIKOW:
        raise BladLosowania(
            f"Potrzeba co najmniej {MIN_UCZESTNIKOW} uczestnikow, podano {len(oczyszczeni)}."
        )
    if len(oczyszczeni) > MAX_UCZESTNIKOW:
        raise BladLosowania(f"Maksymalna liczba uczestnikow to {MAX_UCZESTNIKOW}.")
    for imie in oczyszczeni:
        if len(imie) > MAX_DLUGOSC_IMIENIA:
            raise BladLosowania(f"Imie '{imie[:20]}...' jest za dlugie.")
    male = [u.lower() for u in oczyszczeni]
    if len(set(male)) != len(male):
        raise BladLosowania("Imiona uczestnikow musza byc unikatowe.")
    return oczyszczeni


def sattolo(elementy, rng):
    """Zwraca losowy cykl obejmujacy wszystkie elementy (algorytm Sattolo)."""
    wynik = list(elementy)
    for i in range(len(wynik) - 1, 0, -1):
        j = rng.randrange(i)
        wynik[i], wynik[j] = wynik[j], wynik[i]
    return wynik


def losuj(uczestnicy, wykluczenia=None, rng=None, proby=200):
    """Losuje pary darczynca -> obdarowany.

    wykluczenia: zbior par (a, b) oznaczajacych, ze a nie moze obdarowac b.
    Pary sa traktowane symetrycznie.
    """
    osoby = sprawdz_uczestnikow(uczestnicy)
    rng = rng or random.Random()
    zakazane = set()
    for a, b in (wykluczenia or []):
        zakazane.add((a.strip(), b.strip()))
        zakazane.add((b.strip(), a.strip()))

    for _ in range(proby):
        przetasowani = sattolo(osoby, rng)
        pary = {
            przetasowani[i]: przetasowani[(i + 1) % len(przetasowani)]
            for i in range(len(przetasowani))
        }
        if not any((d, o) in zakazane for d, o in pary.items()):
            return pary
    raise BladLosowania(
        "Nie udalo sie wylosowac ukladu spelniajacego wykluczenia. "
        "Zmniejsz liczbe wykluczen albo dodaj uczestnikow."
    )
