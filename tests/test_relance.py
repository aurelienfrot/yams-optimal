"""Tests de yams/relance.py."""

import numpy as np

from reference import P_YATZY_3_LANCERS
from yams.des import EST_YATZY, N_ROLLS, P_ROLL, SUBSET
from yams.relance import relance


def test_probabilite_de_yatzy_en_3_lancers():
    """Test de bout en bout avec un résultat déjà établi : 347 897 / 7 558 272."""
    W3 = EST_YATZY.astype(float)          # 1 si Yatzy, 0 sinon
    W2, _ = relance(W3)
    W1, _ = relance(W2)
    assert abs(P_ROLL @ W1 - P_YATZY_3_LANCERS) < 1e-12


def test_relancer_ne_fait_jamais_perdre():
    """Garder les 5 dés fait partie des choix, donc W_avant >= W."""
    W = np.random.default_rng(0).normal(size=N_ROLLS)
    W_avant, _ = relance(W)
    assert np.all(W_avant >= W - 1e-12)


def test_la_garde_choisie_est_contenue_dans_le_jet():
    W = np.random.default_rng(1).normal(size=N_ROLLS)
    _, garde = relance(W)
    assert np.all(SUBSET[np.arange(N_ROLLS), garde])
