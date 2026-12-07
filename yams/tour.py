"""
Résolution d'un tour pour un état donné.

Résolution à rebours :
  W3(D) = max sur les cases libres c de [points(D, c) + bonus + V(état suivant)]
  W2    = relance(W3)
  W1    = relance(W2)
  V(état) = moyenne de W1 sur le premier lancer (P_ROLL)

Bonus :
  +35 quand une case de 1 à 6 fait passer le total haut de moins de 63 à 63 ou plus
  +50 si le jet est un Yatzy et que la case Yatzy vaut déjà 50 (quelle que soit la case remplie)

resoudre_tour lit V pour les états suivants mais ne la remplit pas :
c'est le rôle de calcul.py. Pour résoudre un état, il suffit que V soit déjà
calculée pour les états qui ont une case libre de moins.
"""

import numpy as np

from yams.des import EST_YATZY, KEEPS, N_ROLLS, P_ROLL, ROLL_INDEX, counts_from_dice, dice
from yams.etats import cases_libres
from yams.relance import relance
from yams.score import BONUS_HAUT, BONUS_YATZY, CASES, HAUT_MAX, SCORES, UPPER, YATZY


def valeurs_fin_de_tour(m, haut, y, V):
    """Renvoie (Q, libres) :
      libres : liste des cases libres
      Q      : (252, len(libres)), Q[r, j] = points + bonus + V(état suivant)
               si on inscrit le jet r dans la case libres[j]
    """
    libres = cases_libres(m)
    if not libres:
        raise ValueError("Aucune case libre : la partie est finie.")
    if y == 1 and YATZY in libres:
        raise ValueError("État impossible : y = 1 alors que la case Yatzy est libre.")

    bonus_y = BONUS_YATZY * EST_YATZY if y == 1 else np.zeros(N_ROLLS)

    Q = np.empty((N_ROLLS, len(libres)))
    for j, c in enumerate(libres):
        pts = SCORES[:, c]
        m2 = m & ~(1 << c)                               # la case c n'est plus libre
        if c in UPPER:
            nouveau = haut + pts
            haut2 = np.minimum(nouveau, HAUT_MAX)
            bonus_h = np.where((haut < HAUT_MAX) & (nouveau >= HAUT_MAX), BONUS_HAUT, 0)
            futur = V[m2, haut2, y]
        elif c == YATZY:
            bonus_h = 0
            y2 = (pts == 50).astype(np.int64)           # Yatzy marqué 50 ou barré
            futur = V[m2, haut, y2]
        else:
            bonus_h = 0
            futur = V[m2, haut, y]
        Q[:, j] = pts + bonus_h + bonus_y + futur
    return Q, libres


def resoudre_tour(m, haut, y, V, details=False):
    """Valeur V(m, haut, y), à partir de V déjà remplie pour les états suivants.

    Avec details=True, renvoie aussi un dictionnaire :
      W1, W2, W3 : (252,) valeur de chaque jet après le 1er, 2e et 3e lancer
      garde1     : (252,) numéro dans KEEPS de la meilleure garde après le 1er lancer
      garde2     : (252,) idem après le 2e lancer
      case3      : (252,) numéro de la case où inscrire le jet après le 3e lancer
    """
    Q, libres = valeurs_fin_de_tour(m, haut, y, V)
    j = Q.argmax(axis=1)
    W3 = Q[np.arange(N_ROLLS), j]
    W2, garde2 = relance(W3)
    W1, garde1 = relance(W2)
    valeur = float(P_ROLL @ W1)
    if not details:
        return valeur
    return valeur, {"W1": W1, "W2": W2, "W3": W3,
                    "garde1": garde1, "garde2": garde2,
                    "case3": np.array(libres)[j]}


def conseil(m, haut, y, V, des, lancer):
    """Décision optimale pour un jet donné (en faces) après le lancer 1, 2 ou 3.

    Lancer 1 ou 2 : renvoie les dés à garder (tous gardés = on s'arrête).
    Lancer 3      : renvoie le nom de la case où inscrire le jet.
    """
    _, d = resoudre_tour(m, haut, y, V, details=True)
    r = ROLL_INDEX[counts_from_dice(des)]
    if lancer == 1:
        return dice(KEEPS[d["garde1"][r]])
    if lancer == 2:
        return dice(KEEPS[d["garde2"][r]])
    if lancer == 3:
        return CASES[d["case3"][r]]
    raise ValueError("lancer doit valoir 1, 2 ou 3")
