"""
Validation sur de petits cas (ancienne étape 4).

  A. Formules exactes pour les tours à une seule case libre
     (Yatzy, Chance, et chaque case de 1 à 6 avec le bonus de la partie haute).
  B. Inégalités qui doivent toujours être vraies :
     - V({A, B}) >= V({A}) + V({B})  (jouer A puis B est une stratégie possible,
       la stratégie optimale fait au moins aussi bien)
     - V croît avec le total de la partie haute entre 0 et 62
     - V avec y = 1 >= V avec y = 0 (le bonus Yatzy ne peut qu'aider)
  C. Simulation : on joue des parties en suivant la stratégie calculée, et on
     compare le score moyen à V (marqué « lent » : `pytest -m "not lent"` pour le sauter).

Pour les états à plusieurs cases libres, V est d'abord remplie pour tous les
états suivants avec remplir_sous_jeu.
"""

import numpy as np
import pytest

from reference import P_YATZY_3_LANCERS, simuler_depuis, valeur_face_seule
from yams.calcul import remplir_sous_jeu
from yams.etats import masque, nouvelle_table_V, yatzy_libre
from yams.score import HAUT_MAX
from yams.tour import resoudre_tour

PAIRES = [("Chance", "Yatzy"), ("6", "Chance"), ("Petite suite", "Grande suite"),
          ("Brelan", "Carré"), ("Full", "Yatzy"), ("1", "6")]
TRIPLET = ("5", "6", "Chance")            # sous-jeu où le bonus de la partie haute joue

ETATS_SIMULES = [
    (["Grande suite"], 0, 0),
    (["6"], 45, 0),
    (["Chance"], 0, 1),
    (["Chance", "Yatzy"], 0, 0),
    (["Full", "Yatzy"], 0, 0),
    (["5", "6", "Chance"], 40, 0),
]


@pytest.fixture(scope="module")
def sous_jeux():
    """V remplie pour les sous-jeux PAIRES et TRIPLET, et la liste des masques remplis."""
    V = nouvelle_table_V()
    masques = set()
    for cases in PAIRES + [TRIPLET]:
        masques.update(remplir_sous_jeu(cases, V))
    return V, masques


# ---------------------------------------------------------------------------
# A. Formules exactes
# ---------------------------------------------------------------------------

def test_formules_yatzy_et_chance():
    V = nouvelle_table_V()
    assert abs(resoudre_tour(masque(["Yatzy"]), 0, 0, V) - 50 * P_YATZY_3_LANCERS) < 1e-10
    assert abs(resoudre_tour(masque(["Chance"]), 0, 0, V) - 70 / 3) < 1e-10


@pytest.mark.parametrize("f", range(1, 7))
def test_formule_une_face_avec_bonus(f):
    """Chaque face, chaque total haut : 6 × 64 = 384 cas."""
    V = nouvelle_table_V()
    m = masque([str(f)])
    for haut in range(HAUT_MAX + 1):
        assert abs(resoudre_tour(m, haut, 0, V) - valeur_face_seule(f, haut)) < 1e-10, haut


def test_chance_avec_bonus_yatzy_encadree():
    # Plus que la Chance seule, moins que Chance seule + Yatzy seul
    V = nouvelle_table_V()
    v = resoudre_tour(masque(["Chance"]), 0, 1, V)
    assert 70 / 3 < v <= 70 / 3 + 50 * P_YATZY_3_LANCERS + 1e-10


# ---------------------------------------------------------------------------
# B. Inégalités
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("a, b", PAIRES)
def test_deux_cases_valent_au_moins_la_somme(sous_jeux, a, b):
    """V({A, B}) >= V({A}) + V({B}) au départ (haut = 0)."""
    V, _ = sous_jeux
    v_ab = V[masque([a, b]), 0, 0]
    v_a, v_b = V[masque([a]), 0, 0], V[masque([b]), 0, 0]
    assert v_ab >= v_a + v_b - 1e-10


def test_croissance_en_haut_et_effet_de_y(sous_jeux):
    # Attention : pas de croissance entre 62 et 63. À 63 le bonus a déjà été compté
    # au moment du franchissement, il n'est donc plus dans V ; à 62 il peut encore y être.
    V, masques = sous_jeux
    for s in masques:
        for y in (0, 1):
            if y == 1 and yatzy_libre(s):
                continue
            assert np.all(np.diff(V[s, :HAUT_MAX, y]) >= -1e-10), (s, y)
        if not yatzy_libre(s):
            assert np.all(V[s, :, 1] >= V[s, :, 0] - 1e-10), s


# ---------------------------------------------------------------------------
# C. Simulation
# ---------------------------------------------------------------------------

@pytest.mark.lent
@pytest.mark.parametrize("k", range(len(ETATS_SIMULES)),
                         ids=[" + ".join(e[0]) for e in ETATS_SIMULES])
def test_simulation_retrouve_V(sous_jeux, k):
    """20 000 parties par état, tolérance 4 écarts-types."""
    V, _ = sous_jeux
    cases, haut, y = ETATS_SIMULES[k]
    m = masque(cases)
    v = resoudre_tour(m, haut, y, V)       # les états suivants sont déjà remplis
    x = simuler_depuis(m, haut, y, V, graine=k)
    moy, et = x.mean(), x.std() / np.sqrt(len(x))
    assert abs(moy - v) < 4 * et, (v, moy, et)
