"""Tests de yams/des.py : tables des jets, des gardes et des transitions."""

import numpy as np

from yams.des import (EST_YATZY, KEEP_INDEX, N_KEEPS, N_ROLLS, P_ROLL, ROLL_ARRAY,
                      ROLL_INDEX, ROLLS, SUBSET, T, counts_from_dice, dice, indices_jets)


def jet(*faces):
    return ROLL_INDEX[counts_from_dice(faces)]


def test_tailles():
    assert N_ROLLS == 252
    assert N_KEEPS == 462


def test_conversions_faces_compteurs():
    assert counts_from_dice((6, 1, 3, 1, 6)) == (2, 0, 1, 0, 0, 2)
    assert dice((2, 0, 1, 0, 0, 2)) == (1, 1, 3, 6, 6)


def test_probabilites_premier_lancer():
    assert abs(P_ROLL.sum() - 1) < 1e-12
    assert abs(P_ROLL[jet(6, 6, 6, 6, 6)] - 1 / 7776) < 1e-15
    assert abs(P_ROLL[jet(1, 2, 3, 4, 5)] - 120 / 7776) < 1e-15
    assert abs(P_ROLL[jet(2, 2, 3, 3, 3)] - 10 / 7776) < 1e-15


def test_chaque_ligne_de_T_est_une_loi_de_probabilite():
    assert np.allclose(T.sum(axis=1), 1, atol=1e-12)


def test_garder_les_5_des_redonne_le_meme_jet():
    for r in ROLLS:
        assert T[KEEP_INDEX[r], ROLL_INDEX[r]] == 1.0


def test_T_positif_si_et_seulement_si_garde_contenue_dans_le_jet():
    assert np.array_equal(T.T > 0, SUBSET)


def test_nombre_de_gardes_possibles_par_jet():
    # Nombre de gardes possibles pour un jet = prod(ni + 1)
    n_sub = SUBSET.sum(axis=1)
    attendu = np.prod(ROLL_ARRAY.astype(int) + 1, axis=1)
    assert np.array_equal(n_sub, attendu)
    assert n_sub[jet(1, 2, 3, 4, 5)] == 32
    assert n_sub[jet(4, 4, 4, 4, 4)] == 6


def test_garder_trois_6_puis_relancer_2_des():
    # P(Yatzy de 6) = 1/36
    k = KEEP_INDEX[counts_from_dice((6, 6, 6))]
    assert abs(T[k, jet(6, 6, 6, 6, 6)] - 1 / 36) < 1e-15


def test_est_yatzy():
    assert EST_YATZY.sum() == 6
    assert EST_YATZY[jet(3, 3, 3, 3, 3)]
    assert not EST_YATZY[jet(3, 3, 3, 3, 4)]


def test_indices_jets_vectorise():
    assert np.array_equal(indices_jets(ROLL_ARRAY), np.arange(N_ROLLS))
