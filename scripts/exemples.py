"""
Premiers pas : quelques valeurs et conseils, pour voir le paquet fonctionner.

  1. Points d'un jet, espérance de points de chaque case sur un seul lancer.
  2. Valeur de chaque case jouée seule (un tour, 3 lancers).
  3. Conseils en début de partie, si resultats/yams_V.npy existe.
  4. Temps d'un appel à resoudre_tour.

Lancer depuis la racine du projet :
    python scripts/exemples.py
"""

import time

from yams.des import P_ROLL
from yams.etats import GRILLE_VIDE, masque, nouvelle_table_V
from yams.score import CASES, SCORES, points
from yams.stockage import FICHIER_V, charger_V
from yams.tour import conseil, resoudre_tour


def main():
    print("1. Points du jet (3, 3, 3, 5, 5) :")
    print("  ", points((3, 3, 3, 5, 5)))

    esp = P_ROLL @ SCORES
    V0 = nouvelle_table_V()
    print("\n2. Chaque case jouée seule (haut = 0, y = 0) :")
    print(f"   {'case':<13} {'1 lancer':>9} {'3 lancers':>10}")
    for c, nom in enumerate(CASES):
        print(f"   {nom:<13} {esp[c]:9.3f} {resoudre_tour(masque([nom]), 0, 0, V0):10.3f}")

    if FICHIER_V.exists():
        V = charger_V()
        print(f"\n3. Partie complète : espérance {V[GRILLE_VIDE, 0, 0]:.4f}")
        for des in [(1, 1, 3, 6, 6), (2, 3, 4, 5, 5), (6, 6, 6, 1, 2)]:
            garde = conseil(GRILLE_VIDE, 0, 0, V, des, lancer=1)
            print(f"   1er lancer {des} -> garder {garde}")
    else:
        print("\n3. resultats/yams_V.npy absent : pas de conseil sur la partie complète.")

    n = 300
    m = masque(["5", "6", "Chance"])
    t0 = time.perf_counter()
    for i in range(n):
        resoudre_tour(m, i % 64, 0, V0)
    print(f"\n4. Temps moyen d'un appel à resoudre_tour : "
          f"{(time.perf_counter() - t0) / n * 1000:.2f} ms")


if __name__ == "__main__":
    main()
