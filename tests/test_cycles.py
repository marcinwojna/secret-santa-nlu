"""Deterministyczne testy cykli i limitu prób."""
from itertools import product
from math import factorial
from unittest.mock import Mock

import pytest

from app.draw import BladLosowania, losuj


@pytest.mark.parametrize("n", [3, 4, 5, 6])
def test_wszystkie_cykle(n):
    osoby = list("ABCDEF"[:n])
    cykle = set()
    for wybory in product(*(range(i) for i in range(n - 1, 0, -1))):
        rng = Mock()
        rng.randrange.side_effect = wybory
        pary = losuj(osoby, rng=rng)
        osoba = osoby[0]
        odwiedzone = set()
        for _ in osoby:
            odwiedzone.add(osoba)
            osoba = pary[osoba]
        assert osoba == osoby[0]
        assert odwiedzone == set(osoby)
        cykle.add(tuple(pary[o] for o in osoby))
    assert len(cykle) == factorial(n - 1)


def test_limit_prob_mimo_istnienia_rozwiazania():
    rng = Mock()
    rng.randrange.return_value = 0
    with pytest.raises(BladLosowania, match="Nie udalo"):
        losuj(list("ABCD"), [("A", "B")], rng=rng)
    assert rng.randrange.call_count == 200 * 3


def test_ponowienie_po_wykluczeniu():
    rng = Mock()
    rng.randrange.side_effect = [0, 0, 0, 1, 0, 0]
    pary = losuj(list("ABCD"), [("A", "B")], rng=rng, proby=2)
    assert rng.randrange.call_count == 6
    assert pary["A"] != "B" and pary["B"] != "A"
