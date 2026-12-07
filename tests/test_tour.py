"""Tests rapides de yams/tour.py : tours avec une seule case libre (V suivant = 0)."""

import pytest

from reference import P_YATZY_3_LANCERS
from yams.etats import masque, nouvelle_table_V
from yams.tour import conseil, resoudre_tour


@pytest.fixture(scope="module")
def V():
    return nouvelle_table_V()


def test_yatzy_seul(V):
    # 50 × P(Yatzy en 3 lancers) ≈ 2,301
    assert abs(resoudre_tour(masque(["Yatzy"]), 0, 0, V) - 50 * P_YATZY_3_LANCERS) < 1e-10


def test_chance_seule(V):
    # Les dés sont indépendants. Pour un dé :
    #   1 lancer restant   : 3,5
    #   2 lancers restants : garder 4, 5, 6 -> (4+5+6)/6 + 3/6 × 3,5 = 4,25
    #   3 lancers restants : garder 5, 6    -> (5+6)/6 + 4/6 × 4,25 = 14/3
    # Pour 5 dés : 70/3 ≈ 23,333
    m = masque(["Chance"])
    assert abs(resoudre_tour(m, 0, 0, V) - 70 / 3) < 1e-10
    assert conseil(m, 0, 0, V, (1, 2, 4, 5, 6), lancer=1) == (5, 6)
    assert conseil(m, 0, 0, V, (1, 2, 4, 5, 6), lancer=2) == (4, 5, 6)
    assert conseil(m, 0, 0, V, (1, 2, 4, 5, 6), lancer=3) == "Chance"


def test_six_seuls_sans_bonus_atteignable(V):
    # haut = 0, max 30 : on garde les 6. Nombre moyen de 6 = 5 × 91/216
    assert abs(resoudre_tour(masque(["6"]), 0, 0, V) - 6 * 5 * 91 / 216) < 1e-10


def test_le_bonus_yatzy_augmente_la_valeur(V):
    # Avec y = 1, un Yatzy rapporte 50 de plus, quelle que soit la case.
    assert resoudre_tour(masque(["Chance"]), 0, 1, V) > 70 / 3


def test_etat_impossible_refuse(V):
    with pytest.raises(ValueError):
        resoudre_tour(masque(["Yatzy"]), 0, 1, V)
