"""
Simulation de parties complètes en suivant la stratégie optimale.

Simulation « tour par tour » : les n parties avancent ensemble. À chaque tour,
on regroupe les parties qui sont dans le même état (masque, haut, y), on calcule
la stratégie de cet état une seule fois avec resoudre_tour, et on joue le tour
pour tout le groupe d'un coup (dés tirés en tableaux numpy).

Le décompte des points et des bonus est réécrit ici, indépendamment de tour.py,
pour que la comparaison entre moyenne simulée et V soit un vrai contrôle.
"""

import time

import numpy as np

from yams.des import EST_YATZY, KEEPS_ARRAY, indices_jets
from yams.etats import GRILLE_VIDE
from yams.score import BONUS_HAUT, BONUS_YATZY, HAUT_MAX, N_CASES, SCORES, YATZY
from yams.tour import resoudre_tour


def lancer_des(rng, n_des):
    """Pour chaque partie i, lance n_des[i] dés (0 à 5). Renvoie les compteurs (n, 6)."""
    n = len(n_des)
    faces = rng.integers(0, 6, size=(n, 5))
    actifs = np.arange(5)[None, :] < n_des[:, None]        # seuls les n_des[i] premiers dés comptent
    return np.stack([((faces == f) & actifs).sum(axis=1) for f in range(6)], axis=1)


def jouer_tour(d, rng, n):
    """Joue un tour pour n parties dans le même état, avec la stratégie d (de resoudre_tour).
    Renvoie (jet final, case choisie), deux tableaux (n,)."""
    c = lancer_des(rng, np.full(n, 5))                      # 1er lancer
    r = indices_jets(c)
    for garde in (d["garde1"], d["garde2"]):                # 2e et 3e lancers
        k = KEEPS_ARRAY[garde[r]]
        c = k + lancer_des(rng, 5 - k.sum(axis=1))
        r = indices_jets(c)
    return r, d["case3"][r]


def simuler_parties(V, n=100_000, graine=0, afficher=True):
    """Simule n parties complètes depuis la grille vide.

    Renvoie (total, bonus_haut, nb_bonus_yatzy), trois tableaux (n,) :
      total          : score final de chaque partie
      bonus_haut     : True si le bonus de la partie haute a été obtenu
      nb_bonus_yatzy : nombre de bonus Yatzy obtenus
    """
    rng = np.random.default_rng(graine)
    M = np.full(n, GRILLE_VIDE, dtype=np.int64)            # cases libres
    H = np.zeros(n, dtype=np.int64)                        # total partie haute (plafonné à 63)
    Y = np.zeros(n, dtype=np.int64)                        # case Yatzy remplie avec 50 ?
    total = np.zeros(n, dtype=np.int64)
    bonus_haut = np.zeros(n, dtype=bool)
    nb_bonus_yatzy = np.zeros(n, dtype=np.int64)

    t0 = time.perf_counter()
    for tour in range(1, N_CASES + 1):
        # Regrouper les parties par état
        cle = (M * (HAUT_MAX + 1) + H) * 2 + Y
        ordre = np.argsort(cle, kind="stable")
        triees = cle[ordre]
        debuts = np.flatnonzero(np.r_[True, triees[1:] != triees[:-1]])
        fins = np.r_[debuts[1:], n]

        R = np.empty(n, dtype=np.int64)
        C = np.empty(n, dtype=np.int64)
        for a, b in zip(debuts, fins):
            idx = ordre[a:b]
            g = idx[0]
            _, d = resoudre_tour(int(M[g]), int(H[g]), int(Y[g]), V, details=True)
            R[idx], C[idx] = jouer_tour(d, rng, b - a)

        # Appliquer les règles (vectorisé)
        pts = SCORES[R, C]
        gain = pts.copy()
        bonus_y = (Y == 1) & EST_YATZY[R]
        gain += BONUS_YATZY * bonus_y
        nb_bonus_yatzy += bonus_y
        haute = C < 6
        franchit = haute & (H < HAUT_MAX) & (H + pts >= HAUT_MAX)
        gain += BONUS_HAUT * franchit
        bonus_haut |= franchit
        H = np.where(haute, np.minimum(H + pts, HAUT_MAX), H)
        Y = np.where(C == YATZY, (pts == 50).astype(np.int64), Y)
        M = M & ~(1 << C)
        total += gain

        if afficher:
            print(f"   tour {tour:2d} : {len(debuts):6d} états distincts   "
                  f"(écoulé {(time.perf_counter() - t0) / 60:5.1f} min)")

    assert np.all(M == 0)
    return total, bonus_haut, nb_bonus_yatzy
