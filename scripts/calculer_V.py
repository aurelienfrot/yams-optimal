"""
Calcule la table V pour tous les états et l'enregistre dans resultats/yams_V.npy.

Environ 3,1 millions d'états, à peu près 33 minutes.
Une sauvegarde partielle (resultats/yams_V_partiel.npz) est faite après chaque
nombre de cases libres : si le calcul est interrompu, relancer le script
reprend là où il s'était arrêté.

Lancer depuis la racine du projet :
    python scripts/calculer_V.py
Puis vérifier la table avec :
    pytest tests/test_table_V.py
"""

from yams.calcul import calculer_V
from yams.etats import GRILLE_VIDE
from yams.stockage import FICHIER_V, FICHIER_V_PARTIEL, dossier_resultats, sauvegarder_V


def main():
    dossier_resultats()
    V = calculer_V(fichier_partiel=FICHIER_V_PARTIEL)
    sauvegarder_V(V)
    FICHIER_V_PARTIEL.unlink(missing_ok=True)
    print(f"Table enregistrée dans {FICHIER_V}.")
    print(f"\nEspérance du score d'une partie complète jouée parfaitement : "
          f"{V[GRILLE_VIDE, 0, 0]:.4f}")


if __name__ == "__main__":
    main()
