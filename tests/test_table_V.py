"""
Contrôles sur la table V complète (anciens contrôles de yams_calcul.py).

Ces tests sont sautés tant que resultats/yams_V.npy n'existe pas.
"""

import numpy as np
import pytest

from reference import P_YATZY_3_LANCERS, valeur_face_seule
from yams.etats import GRILLE_VIDE, N_MASQUES, masque, yatzy_libre
from yams.score import HAUT_MAX
from yams.stockage import FICHIER_V, charger_V
from yams.tour import resoudre_tour

pytestmark = pytest.mark.skipif(not FICHIER_V.exists(),
                                reason="resultats/yams_V.npy pas encore calculé")


@pytest.fixture(scope="module")
def V():
    return charger_V()


def test_forme_et_grille_pleine(V):
    assert V.shape == (N_MASQUES, HAUT_MAX + 1, 2)
    assert np.all(V[0] == 0)


def test_esperance_d_une_partie_complete(V):
    assert abs(V[GRILLE_VIDE, 0, 0] - 310.4754) < 1e-4


def test_formules_exactes_a_une_case(V):
    assert abs(V[masque(["Yatzy"]), 0, 0] - 50 * P_YATZY_3_LANCERS) < 1e-10
    assert abs(V[masque(["Chance"]), 0, 0] - 70 / 3) < 1e-10
    for f in range(1, 7):
        for haut in range(HAUT_MAX + 1):
            assert abs(V[masque([str(f)]), haut, 0] - valeur_face_seule(f, haut)) < 1e-10


def test_recalcul_d_etats_tires_au_hasard(V):
    """La table doit être cohérente avec resoudre_tour sur 200 états au hasard."""
    rng = np.random.default_rng(0)
    for _ in range(200):
        m = int(rng.integers(1, N_MASQUES))
        haut = int(rng.integers(0, HAUT_MAX + 1))
        y = 0 if yatzy_libre(m) else int(rng.integers(0, 2))
        assert abs(V[m, haut, y] - resoudre_tour(m, haut, y, V)) < 1e-9, (m, haut, y)
