"""
Dés : représentation des jets et des ensembles de dés gardés,
probabilités de transition « ensemble gardé -> jet ».

Un multi-ensemble de dés est un tuple de 6 compteurs (n1, ..., n6), où ni = nombre
de dés montrant la face i. Par exemple (1, 1, 3, 6, 6) s'écrit (2, 0, 1, 0, 0, 2).
  - Jet   : somme des compteurs = 5      -> 252 jets   (C(10, 5))
  - Garde : somme des compteurs de 0 à 5 -> 462 gardes (C(11, 5))

Dans tout le code, on calcule avec des numéros plutôt qu'avec les dés :
un numéro de jet renvoie à ROLLS, un numéro de garde renvoie à KEEPS.
On ne repasse aux faces (fonction dice) que pour afficher.

Objets exportés (calculés à l'import, en quelques millisecondes) :
  ROLLS        liste des 252 jets (tuples de compteurs)
  KEEPS        liste des 462 ensembles gardés (KEEPS[0] = garde vide = tout relancer)
  ROLL_INDEX   dict jet -> numéro dans ROLLS
  KEEP_INDEX   dict garde -> numéro dans KEEPS
  ROLL_ARRAY   (252, 6)   compteurs des jets en tableau numpy
  KEEPS_ARRAY  (462, 6)   compteurs des gardes en tableau numpy
  P_ROLL       (252,)     probabilité de chaque jet au premier lancer
  T            (462, 252) T[k, r] = P(obtenir le jet r | on garde k et on relance le reste)
  SUBSET       (252, 462) SUBSET[r, k] = True si la garde k est contenue dans le jet r
  EST_YATZY    (252,)     True si le jet est un Yatzy (5 dés identiques)
"""

from itertools import combinations_with_replacement
from math import factorial

import numpy as np

N_FACES = 6
N_DICE = 5


# ---------------------------------------------------------------------------
# Multi-ensembles de dés
# ---------------------------------------------------------------------------

def multisets(m):
    """Tous les multi-ensembles de m dés, sous forme de tuples de compteurs (ordre stable)."""
    out = []
    for combo in combinations_with_replacement(range(N_FACES), m):
        counts = [0] * N_FACES
        for face in combo:
            counts[face] += 1
        out.append(tuple(counts))
    return out


def prob_multiset(counts):
    """Probabilité d'obtenir exactement ce multi-ensemble en lançant sum(counts) dés.

    = m! / (n1! ... n6!) / 6^m
    """
    m = sum(counts)
    coef = factorial(m)
    for c in counts:
        coef //= factorial(c)
    return coef / N_FACES ** m


def dice(counts):
    """Tuple de compteurs -> tuple de faces triées, ex. (2,0,1,0,0,2) -> (1,1,3,6,6)."""
    return tuple(face + 1 for face, c in enumerate(counts) for _ in range(c))


def counts_from_dice(faces):
    """Tuple de faces -> tuple de compteurs, ex. (6,1,3,1,6) -> (2,0,1,0,0,2)."""
    counts = [0] * N_FACES
    for f in faces:
        counts[f - 1] += 1
    return tuple(counts)


# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------

ROLLS = multisets(N_DICE)
KEEPS = [k for m in range(N_DICE + 1) for k in multisets(m)]
ROLL_INDEX = {r: i for i, r in enumerate(ROLLS)}
KEEP_INDEX = {k: i for i, k in enumerate(KEEPS)}
ROLL_ARRAY = np.array(ROLLS, dtype=np.int8)
KEEPS_ARRAY = np.array(KEEPS, dtype=np.int64)

N_ROLLS = len(ROLLS)   # 252
N_KEEPS = len(KEEPS)   # 462

# Pré-calcul : issues possibles quand on relance m dés, avec leurs probabilités
_OUTCOMES = {m: [(o, prob_multiset(o)) for o in multisets(m)] for m in range(N_DICE + 1)}


def _build_transition():
    T = np.zeros((N_KEEPS, N_ROLLS))
    for ki, keep in enumerate(KEEPS):
        n_reroll = N_DICE - sum(keep)
        for outcome, p in _OUTCOMES[n_reroll]:
            roll = tuple(a + b for a, b in zip(keep, outcome))
            T[ki, ROLL_INDEX[roll]] += p
    return T


def _build_subset():
    keeps = np.array(KEEPS, dtype=np.int8)                            # (462, 6)
    return (keeps[None, :, :] <= ROLL_ARRAY[:, None, :]).all(axis=2)  # (252, 462)


T = _build_transition()
SUBSET = _build_subset()
P_ROLL = T[KEEP_INDEX[(0,) * N_FACES]].copy()   # garder 0 dé = premier lancer
EST_YATZY = ROLL_ARRAY.max(axis=1) == N_DICE    # (252,) booléens


# ---------------------------------------------------------------------------
# Conversion vectorisée « compteurs -> numéro du jet » (utile aux simulations)
# ---------------------------------------------------------------------------
# On code les 6 compteurs en base 6 et on lit le numéro dans une table.

_POIDS = N_FACES ** np.arange(N_FACES)
_LOOKUP = np.full(N_FACES ** N_FACES, -1, dtype=np.int64)
for _counts, _i in ROLL_INDEX.items():
    _LOOKUP[np.dot(_counts, _POIDS)] = _i


def indices_jets(counts):
    """(n, 6) compteurs -> (n,) numéros dans ROLLS."""
    return _LOOKUP[np.asarray(counts, dtype=np.int64) @ _POIDS]
