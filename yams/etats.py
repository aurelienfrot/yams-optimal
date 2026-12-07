"""
États du jeu et table V.

Un état (au début d'un tour) est un triplet (masque, haut, y) :
  masque : entier sur 15 bits, le bit c vaut 1 si la case c est libre
           (ordre des cases : celui de CASES dans score.py)
  haut   : total de la partie haute déjà marqué, plafonné à 63 (0 à 63)
  y      : 1 si la case Yatzy a été remplie avec 50, 0 sinon

La table V a la forme (2^15, 64, 2) : V[masque, haut, y] = espérance des points
restant à marquer depuis cet état en jouant parfaitement. V[0, :, :] = 0
(grille pleine : plus rien à marquer).
"""

import numpy as np

from yams.score import CASES, HAUT_MAX, N_CASES, YATZY

N_MASQUES = 1 << N_CASES             # 32 768
GRILLE_VIDE = N_MASQUES - 1          # 32 767 : les 15 cases libres


def nouvelle_table_V():
    """Table V remplie de zéros, forme (32768, 64, 2), environ 34 Mo."""
    return np.zeros((N_MASQUES, HAUT_MAX + 1, 2))


def masque(cases):
    """Liste de cases libres (noms ou numéros) -> masque. Ex. masque(["Chance", "Yatzy"])."""
    m = 0
    for c in cases:
        m |= 1 << (CASES.index(c) if isinstance(c, str) else c)
    return m


def cases_libres(m):
    """Masque -> liste des numéros des cases libres."""
    return [c for c in range(N_CASES) if (m >> c) & 1]


def nb_cases(m):
    """Nombre de cases libres d'un masque."""
    return bin(m).count("1")


def yatzy_libre(m):
    """True si la case Yatzy est libre (dans ce cas, y = 1 est impossible)."""
    return bool((m >> YATZY) & 1)


def masques_par_nb_cases():
    """groupes[k] = liste des masques ayant exactement k cases libres."""
    groupes = [[] for _ in range(N_CASES + 1)]
    for m in range(N_MASQUES):
        groupes[nb_cases(m)].append(m)
    return groupes


def sous_masques(U):
    """Tous les masques non vides inclus dans U.

    Astuce classique : (s - 1) & U donne le sous-masque de U qui précède s.
    """
    s = U
    while s:
        yield s
        s = (s - 1) & U
