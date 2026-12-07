"""Tests du calcul des conseils de l'appli (web/conseil.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # rend le dossier web/ importable

import numpy as np
import pytest

from web.conseil import NOMS_CASES, Conseiller

LIBRE = None
CHEMIN_V = Path(__file__).resolve().parent.parent / "resultats" / "yams_V.npy"


@pytest.fixture(scope="module")
def zero():
    """Table V nulle : suffit dès que l'état suivant est la fin de partie (V[0] = 0)."""
    return Conseiller(np.zeros((2 ** 15, 64, 2)))


def grille(libres, **remplies):
    """15 cases : None pour les cases libres, 0 sinon, sauf valeurs données (clé = nom de case)."""
    s = [LIBRE if NOMS_CASES[c] in libres else 0 for c in range(15)]
    for nom, v in remplies.items():
        s[NOMS_CASES.index(nom.lstrip("_"))] = v
    return s


# ---- valeurs exactes connues (mêmes que tests/test_tour.py) -----------------
def test_chance_seule_vaut_70_tiers(zero):
    assert zero.valeur_debut_tour(1 << 13, 0, 0) == pytest.approx(70 / 3, abs=1e-9)


def test_yatzy_seul(zero):
    assert zero.valeur_debut_tour(1 << 14, 0, 0) == pytest.approx(50 * 347_897 / 7_558_272, abs=1e-9)


# ---- conseils sur des cas simples -----------------------------------------
def test_chance_garder_5_et_6_au_premier_lancer(zero):
    r = zero.conseil(grille({"chance"}), 0, [1, 2, 3, 5, 6], 2)
    assert r["action"] == "garder" and r["garder"] == [5, 6]


def test_chance_garder_4_5_6_au_deuxieme_lancer(zero):
    r = zero.conseil(grille({"chance"}), 0, [1, 2, 4, 5, 6], 1)
    assert r["action"] == "garder" and r["garder"] == [4, 5, 6]


def test_yatzy_servi_on_s_arrete(zero):
    r = zero.conseil(grille({"yatzy"}), 0, [6, 6, 6, 6, 6], 2)
    assert r["action"] == "case" and r["nom"] == "yatzy" and r.get("arret")
    assert r["esperance"] == pytest.approx(50)


def test_bonus_haut_compte_au_franchissement(zero):
    # Partie haute à 60 (5 + 10 + 15 + 20 + 10), seule la case des 6 reste
    s = grille({"6"}, _1=5, _2=10, _3=15, _4=20, _5=10)
    r = zero.conseil(s, 0, [6, 1, 1, 1, 1], 0)
    assert r["nom"] == "6" and r["esperance"] == pytest.approx(60 + 6 + 35)


def test_bonus_yatzy_si_case_yatzy_a_50(zero):
    s = grille({"chance"}, yatzy=50)
    r = zero.conseil(s, 0, [3, 3, 3, 3, 3], 0)
    assert r["esperance"] == pytest.approx(50 + 15 + 50)


def test_pas_de_bonus_yatzy_si_case_barree(zero):
    s = grille({"chance"})   # case Yatzy barrée (0)
    r = zero.conseil(s, 0, [3, 3, 3, 3, 3], 0)
    assert r["esperance"] == pytest.approx(15)


def test_avant_le_lancer(zero):
    r = zero.conseil(grille({"chance"}), 0, [], 3)
    assert r["action"] == "lancer" and r["esperance"] == pytest.approx(70 / 3, abs=0.01)


def test_entrees_invalides(zero):
    with pytest.raises(ValueError):
        zero.conseil(grille({"chance"}), 0, [1, 2, 3], 1)
    with pytest.raises(ValueError):
        zero.conseil([0] * 15, 0, [1, 2, 3, 4, 5], 1)


# ---- cohérence avec la vraie table V ---------------------------------------
@pytest.mark.skipif(not CHEMIN_V.exists(), reason="table V absente")
def test_retrouve_V_sur_des_etats_au_hasard():
    """Si ce test passe, l'indexation de V (bits, haut, y) et les bonus sont ceux de yams.tour."""
    V = np.load(CHEMIN_V, mmap_mode="r")
    c = Conseiller(V)
    rng = np.random.default_rng(1)
    assert c.valeur_debut_tour(2 ** 15 - 1, 0, 0) == pytest.approx(310.4754, abs=1e-4)
    for _ in range(40):
        masque = int(rng.integers(1, 2 ** 15))
        haut = int(rng.integers(0, 64))
        y = 0 if (masque >> 14) & 1 else int(rng.integers(0, 2))
        assert c.valeur_debut_tour(masque, haut, y) == pytest.approx(float(V[masque, haut, y]), abs=1e-6)
