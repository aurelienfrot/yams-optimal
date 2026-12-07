"""
Opérateur de relance : le cœur de la résolution d'un tour.

relance(W) transporte des valeurs, elle n'en crée pas : à partir de la valeur de
chaque jet *après* une relance, elle donne la valeur de chaque jet *avant* cette
relance, en choisissant au mieux les dés à garder.

Deux opérations distinctes :
  1. La moyenne sur le hasard, avec T : E = T @ W donne, pour chacune des 462 gardes,
     l'espérance de W après la relance.
  2. La décision du joueur, avec SUBSET : pour chaque jet, on prend le max de E
     parmi les gardes contenues dans ce jet. Les autres reçoivent -inf pour que
     le max ne les choisisse jamais.
"""

import numpy as np

from yams.des import N_ROLLS, SUBSET, T


def relance(W):
    """W : (252,) valeur de chaque jet après la relance.

    Renvoie (W_avant, meilleure_garde), deux tableaux (252,) :
      E[k]               = sum_r T[k, r] * W[r]   (valeur moyenne de la garde k)
      W_avant[r]         = max_{k ⊆ r} E[k]
      meilleure_garde[r] = numéro (dans KEEPS) de la garde qui réalise ce max
    Garder les 5 dés fait partie des choix, donc W_avant >= W.
    En cas d'égalité, argmax choisit la première garde dans l'ordre de KEEPS.
    """
    E = T @ W                                        # (462,)
    masked = np.where(SUBSET, E[None, :], -np.inf)   # (252, 462)
    best = masked.argmax(axis=1)
    return masked[np.arange(N_ROLLS), best], best
