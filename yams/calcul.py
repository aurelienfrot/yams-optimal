"""
Remplissage de la table V.

calculer_V : tous les états de la partie complète (environ 33 minutes).
  pour k = 1, 2, ..., 15 cases libres :
      pour chaque grille m ayant k cases libres :
          pour chaque total haut (0 à 63) et y (0 ou 1, si l'état est possible) :
              V[m, haut, y] = resoudre_tour(m, haut, y, V)
  Quand on traite les grilles à k cases libres, celles à k - 1 sont déjà remplies.
  Certains états ne peuvent jamais se produire en partie (par exemple haut = 40
  alors qu'aucune case de 1 à 6 n'est remplie) : on les calcule quand même,
  c'est sans conséquence sur le résultat.

remplir_sous_jeu : même chose, limitée aux sous-ensembles d'un petit groupe
  de cases (quelques secondes). Sert aux tests.
"""

import os
import time

import numpy as np

from yams.etats import (masque, masques_par_nb_cases, nb_cases, nouvelle_table_V,
                        sous_masques, yatzy_libre)
from yams.score import HAUT_MAX, N_CASES
from yams.tour import resoudre_tour


def _resoudre_masque(m, V):
    """Remplit V[m, haut, y] pour tous les haut et les y possibles."""
    for haut in range(HAUT_MAX + 1):
        V[m, haut, 0] = resoudre_tour(m, haut, 0, V)
        if not yatzy_libre(m):
            V[m, haut, 1] = resoudre_tour(m, haut, 1, V)


def nb_etats(groupe):
    """Nombre d'états à calculer pour une liste de masques (y = 1 exclu si Yatzy libre)."""
    return sum((HAUT_MAX + 1) * (1 if yatzy_libre(m) else 2) for m in groupe)


def calculer_V(fichier_partiel=None):
    """Calcule V pour tous les états et la renvoie.

    Si fichier_partiel est donné (chemin d'un fichier .npz), V y est sauvegardée
    après chaque valeur de k, et le calcul reprend à partir de ce fichier s'il existe.
    """
    groupes = masques_par_nb_cases()

    V, k_debut = nouvelle_table_V(), 1
    if fichier_partiel is not None and os.path.exists(fichier_partiel):
        d = np.load(fichier_partiel)
        V, k_debut = d["V"].copy(), int(d["k"]) + 1
        print(f"Reprise du calcul à k = {k_debut} cases libres.")

    total = sum(nb_etats(groupes[k]) for k in range(k_debut, N_CASES + 1))
    print(f"{total:,} états à calculer.".replace(",", " "))

    t0 = time.perf_counter()
    faits = 0
    for k in range(k_debut, N_CASES + 1):
        tk = time.perf_counter()
        for i, m in enumerate(groupes[k]):
            _resoudre_masque(m, V)
            faits += (HAUT_MAX + 1) * (1 if yatzy_libre(m) else 2)

            if (i + 1) % 1000 == 0:
                ecoule = time.perf_counter() - t0
                reste = ecoule / faits * (total - faits)
                print(f"   k = {k:2d} : {i + 1:5d} / {len(groupes[k])} grilles"
                      f"   (écoulé {ecoule / 60:5.1f} min, reste ≈ {reste / 60:5.1f} min)")

        if fichier_partiel is not None:
            np.savez(fichier_partiel, V=V, k=k)
        print(f"k = {k:2d} terminé : {len(groupes[k]):5d} grilles en "
              f"{time.perf_counter() - tk:6.1f} s")

    print(f"\nCalcul terminé en {(time.perf_counter() - t0) / 60:.1f} min.")
    return V


def remplir_sous_jeu(cases, V):
    """Remplit V[s, haut, y] pour tous les masques s inclus dans `cases`,
    tous les totaux haut (0 à 63) et y (0 ou 1), par nombre de cases libres croissant.
    Renvoie la liste des masques remplis."""
    masques = sorted(sous_masques(masque(cases)), key=nb_cases)
    for s in masques:
        _resoudre_masque(s, V)
    return masques
