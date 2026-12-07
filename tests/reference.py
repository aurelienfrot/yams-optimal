"""
Calculs de référence, écrits indépendamment du paquet, pour les tests.

  P_YATZY_3_LANCERS   probabilité exacte de Yatzy en 3 lancers en jouant au mieux
  valeur_face_seule   formule exacte quand seule une case de 1 à 6 est libre
  jouer_case          décompte des points réécrit sans passer par tour.py
  simuler_depuis      parties jouées une par une, en suivant la stratégie calculée
"""

from math import ceil, comb

import numpy as np

from yams.des import EST_YATZY, KEEPS, ROLL_INDEX, counts_from_dice
from yams.score import BONUS_HAUT, BONUS_YATZY, HAUT_MAX, SCORES, UPPER, YATZY
from yams.tour import resoudre_tour

P_YATZY_3_LANCERS = 347897 / 7558272
P_FACE_3_LANCERS = 91 / 216      # P(un dé finit sur la face visée en 3 essais) = 1 - (5/6)^3


def valeur_face_seule(f, haut):
    """Seule la case des f est libre, total haut déjà marqué = haut.

    Garder tous les f est optimal (plus de f ne nuit jamais, ni aux points ni au bonus).
    Chaque dé finit sur f avec probabilité p = 91/216, indépendamment des autres :
    le nombre N de f suit une loi binomiale(5, p).
      V = f × E[N] + 35 × P(N >= k),  k = nombre de f nécessaires pour atteindre 63
    """
    p = P_FACE_3_LANCERS
    v = f * 5 * p
    if haut < HAUT_MAX:
        k = ceil((HAUT_MAX - haut) / f)
        if k <= 5:
            v += BONUS_HAUT * sum(comb(5, j) * p**j * (1 - p)**(5 - j) for j in range(k, 6))
    return v


def jouer_case(etat, r, c):
    """Inscrit le jet r dans la case c. Renvoie (points gagnés, nouvel état)."""
    m, haut, y = etat
    pts = int(SCORES[r, c])
    gain = pts
    if y == 1 and EST_YATZY[r]:
        gain += BONUS_YATZY
    if c in UPPER:
        if haut < HAUT_MAX and haut + pts >= HAUT_MAX:
            gain += BONUS_HAUT
        haut = min(HAUT_MAX, haut + pts)
    if c == YATZY:
        y = 1 if pts == 50 else 0
    return gain, (m & ~(1 << int(c)), haut, y)


def _lancer(rng, k):
    """Lance k dés, renvoie un tuple de compteurs."""
    return counts_from_dice(rng.integers(1, 7, size=k).tolist())


def simuler_depuis(m, haut, y, V, n=20_000, graine=0):
    """Joue n fins de partie depuis l'état (m, haut, y) en suivant la stratégie optimale.
    Renvoie le tableau des points marqués (n,)."""
    rng = np.random.default_rng(graine)
    cache = {}
    totaux = np.empty(n)
    for i in range(n):
        etat, total = (m, haut, y), 0
        while etat[0] != 0:
            if etat not in cache:
                cache[etat] = resoudre_tour(*etat, V, details=True)[1]
            d = cache[etat]
            c = _lancer(rng, 5)                                  # 1er lancer
            for garde in (d["garde1"], d["garde2"]):             # 2e et 3e lancers
                k = KEEPS[garde[ROLL_INDEX[c]]]
                c = tuple(a + b for a, b in zip(k, _lancer(rng, 5 - sum(k))))
            r = ROLL_INDEX[c]
            gain, etat = jouer_case(etat, r, d["case3"][r])
            total += gain
        totaux[i] = total
    return totaux
