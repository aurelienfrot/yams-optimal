"""Tests de yams/score.py : points bruts de chaque jet dans chaque case."""

import pytest

from yams.des import P_ROLL
from yams.score import (BRELAN, CARRE, CASES, CHANCE, DOUBLE_PAIRE, FULL, GRANDE_SUITE,
                        PAIRE, PETITE_SUITE, SCORES, YATZY, points)

# (jet, points attendus) : les cases non citées doivent valoir 0
CAS_A_LA_MAIN = [
    # Full : compte aussi comme paire, double paire, brelan
    ((3, 3, 3, 5, 5), {"3": 9, "5": 10, "Paire": 19, "Double paire": 19,
                       "Brelan": 19, "Full": 25, "Chance": 19}),
    # Carré : compte comme paire, double paire, brelan ; pas comme full
    ((4, 4, 4, 4, 2), {"2": 2, "4": 16, "Paire": 18, "Double paire": 18,
                       "Brelan": 18, "Carré": 18, "Chance": 18}),
    # Yatzy : compte comme paire, double paire, brelan, carré, full
    ((6, 6, 6, 6, 6), {"6": 30, "Paire": 30, "Double paire": 30, "Brelan": 30,
                       "Carré": 30, "Full": 25, "Chance": 30, "Yatzy": 50}),
    # Grande suite : compte aussi comme petite suite
    ((1, 2, 3, 4, 5), {"1": 1, "2": 2, "3": 3, "4": 4, "5": 5,
                       "Petite suite": 30, "Grande suite": 40, "Chance": 15}),
    ((2, 3, 4, 5, 6), {"2": 2, "3": 3, "4": 4, "5": 5, "6": 6,
                       "Petite suite": 30, "Grande suite": 40, "Chance": 20}),
    # Petite suite avec une paire
    ((2, 3, 4, 5, 5), {"2": 2, "3": 3, "4": 4, "5": 10, "Paire": 19,
                       "Petite suite": 30, "Chance": 19}),
    # Petite suite 3-4-5-6 avec un 1 isolé
    ((1, 3, 4, 5, 6), {"1": 1, "3": 3, "4": 4, "5": 5, "6": 6,
                       "Petite suite": 30, "Chance": 19}),
    # Pas de suite : 1-2-3-5-6
    ((1, 2, 3, 5, 6), {"1": 1, "2": 2, "3": 3, "5": 5, "6": 6, "Chance": 17}),
    # Double paire simple
    ((1, 1, 2, 2, 6), {"1": 2, "2": 4, "6": 6, "Paire": 12,
                       "Double paire": 12, "Chance": 12}),
    # Brelan sans paire : pas de double paire
    ((5, 5, 5, 1, 2), {"1": 1, "2": 2, "5": 15, "Paire": 18,
                       "Brelan": 18, "Chance": 18}),
]


def test_forme():
    assert SCORES.shape == (252, 15)


@pytest.mark.parametrize("des, attendu", CAS_A_LA_MAIN,
                         ids=["".join(map(str, des)) for des, _ in CAS_A_LA_MAIN])
def test_cas_a_la_main(des, attendu):
    obtenu = points(des)
    for case in CASES:
        assert obtenu[case] == attendu.get(case, 0), case


def test_nombre_de_jets_par_combinaison():
    # Paire : tous sauf 5 faces différentes (C(6,5) = 6)            -> 246
    # Double paire : (2,2,1) 60 + (3,2) 30 + (4,1) 30 + (5) 6       -> 126
    # Brelan : (3,1,1) 60 + (3,2) 30 + (4,1) 30 + (5) 6             -> 126
    # Carré : (4,1) 30 + (5) 6                                      -> 36
    # Petite suite : 3 × 6 jets, moins les 2 grandes suites comptées 2 fois -> 16
    # Grande suite : 2 ; Full : (3,2) 30 + Yatzy 6 -> 36 ; Yatzy : 6
    n = (SCORES > 0).sum(axis=0)
    attendus = {PAIRE: 246, DOUBLE_PAIRE: 126, BRELAN: 126, CARRE: 36,
                PETITE_SUITE: 16, GRANDE_SUITE: 2, FULL: 36, YATZY: 6}
    for c, a in attendus.items():
        assert n[c] == a, CASES[c]


def test_esperances_sur_un_seul_lancer():
    esp = P_ROLL @ SCORES
    assert abs(esp[CHANCE] - 17.5) < 1e-12                     # 5 × 3,5
    for f in range(6):
        assert abs(esp[f] - 5 * (f + 1) / 6) < 1e-12           # 5 dés × P(face) × face
    assert abs(esp[YATZY] - 50 * 6 / 7776) < 1e-12
    assert abs(esp[GRANDE_SUITE] - 40 * 240 / 7776) < 1e-12    # 2 × 5! jets ordonnés
    assert abs(esp[FULL] - 25 * (300 + 6) / 7776) < 1e-12      # 30 × 10 + 6
