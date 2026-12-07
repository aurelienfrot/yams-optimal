"""
Règles du jeu : points bruts de chaque jet dans chaque case, et valeurs des bonus.

Les points bruts dépendent uniquement des dés, pas de l'état de la grille.
Les bonus et le choix de la case sont traités dans tour.py.

Objets exportés :
  CASES        noms des 15 cases, dans l'ordre des colonnes
  SCORES       (252, 15) entiers : SCORES[r, c] = points du jet ROLLS[r] dans la case c
  UPPER        numéros des cases 1 à 6 (partie haute)
  PAIRE, ..., YATZY   numéros des cases de la partie basse
  HAUT_MAX     63 : seuil du bonus de la partie haute (et plafond du total haut)
  BONUS_HAUT   35
  BONUS_YATZY  50 : pour chaque Yatzy supplémentaire, si la case Yatzy vaut 50
  points(dés)  dictionnaire {case: points} pour un jet donné en faces

Règles appliquées :
  - 1 à 6           : somme des dés de la face
  - Paire           : somme des 5 dés si au moins 2 dés identiques
  - Double paire    : somme des 5 dés si deux paires de faces différentes,
                      ou un carré, ou un Yatzy (les combinaisons s'emboîtent)
  - Brelan          : somme des 5 dés si au moins 3 dés identiques
  - Carré           : somme des 5 dés si au moins 4 dés identiques
  - Petite suite    : 30 si 1-2-3-4, 2-3-4-5 ou 3-4-5-6 présent
  - Grande suite    : 40 si 1-2-3-4-5 ou 2-3-4-5-6
  - Full            : 25 si brelan + paire de faces différentes, ou Yatzy
  - Chance          : somme des 5 dés
  - Yatzy           : 50 si 5 dés identiques
  - Bonus haut      : +35 quand le total de la partie haute atteint 63
  - Bonus Yatzy     : +50 pour un Yatzy supplémentaire, seulement si la case
                      Yatzy a été remplie avec 50 (quelle que soit la case remplie)
"""

import numpy as np

from yams.des import N_ROLLS, ROLL_ARRAY, ROLL_INDEX, counts_from_dice

CASES = [
    "1", "2", "3", "4", "5", "6",
    "Paire", "Double paire", "Brelan", "Carré",
    "Petite suite", "Grande suite", "Full", "Chance", "Yatzy",
]
N_CASES = len(CASES)                 # 15
UPPER = list(range(6))               # cases 1 à 6
(PAIRE, DOUBLE_PAIRE, BRELAN, CARRE,
 PETITE_SUITE, GRANDE_SUITE, FULL, CHANCE, YATZY) = range(6, 15)

HAUT_MAX = 63
BONUS_HAUT = 35
BONUS_YATZY = 50


def _build_scores():
    C = ROLL_ARRAY.astype(np.int64)          # (252, 6) compteurs
    faces = np.arange(1, 7)
    total = C @ faces                        # somme des 5 dés
    max_c = C.max(axis=1)                    # taille du plus grand groupe
    n_groupes_2 = (C >= 2).sum(axis=1)       # nb de faces présentes au moins 2 fois
    present = C >= 1

    paire = max_c >= 2
    double_paire = (n_groupes_2 >= 2) | (max_c >= 4)
    brelan = max_c >= 3
    carre = max_c >= 4
    petite_suite = (present[:, 0:4].all(axis=1)
                    | present[:, 1:5].all(axis=1)
                    | present[:, 2:6].all(axis=1))
    grande_suite = present[:, 0:5].all(axis=1) | present[:, 1:6].all(axis=1)
    full = ((C == 3).any(axis=1) & (C == 2).any(axis=1)) | (max_c == 5)
    yatzy = max_c == 5

    S = np.zeros((N_ROLLS, N_CASES), dtype=np.int64)
    S[:, 0:6] = C * faces                    # partie haute
    S[:, PAIRE] = np.where(paire, total, 0)
    S[:, DOUBLE_PAIRE] = np.where(double_paire, total, 0)
    S[:, BRELAN] = np.where(brelan, total, 0)
    S[:, CARRE] = np.where(carre, total, 0)
    S[:, PETITE_SUITE] = np.where(petite_suite, 30, 0)
    S[:, GRANDE_SUITE] = np.where(grande_suite, 40, 0)
    S[:, FULL] = np.where(full, 25, 0)
    S[:, CHANCE] = total
    S[:, YATZY] = np.where(yatzy, 50, 0)
    return S


SCORES = _build_scores()


def points(des):
    """Points d'un jet donné en faces, ex. points((3,3,3,5,5)) -> {'1': 0, ..., 'Full': 25, ...}."""
    r = ROLL_INDEX[counts_from_dice(des)]
    return dict(zip(CASES, SCORES[r].tolist()))
