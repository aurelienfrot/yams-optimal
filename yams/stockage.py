"""
Emplacement des fichiers de résultats, sauvegarde et chargement de V.

Tous les résultats vont dans le dossier `resultats/` à la racine du projet.
Ce dossier est ignoré par git : son contenu se recalcule à partir du code.
"""

from pathlib import Path

import numpy as np

DOSSIER_RESULTATS = Path(__file__).resolve().parent.parent / "resultats"

FICHIER_V = DOSSIER_RESULTATS / "yams_V.npy"
FICHIER_V_PARTIEL = DOSSIER_RESULTATS / "yams_V_partiel.npz"
FICHIER_SCORES = DOSSIER_RESULTATS / "yams_scores_simules.npy"


def dossier_resultats():
    """Crée le dossier resultats/ s'il n'existe pas, et le renvoie."""
    DOSSIER_RESULTATS.mkdir(exist_ok=True)
    return DOSSIER_RESULTATS


def sauvegarder_V(V):
    dossier_resultats()
    np.save(FICHIER_V, V)


def charger_V():
    """Recharge la table V calculée par scripts/calculer_V.py."""
    if not FICHIER_V.exists():
        raise FileNotFoundError(
            f"{FICHIER_V} introuvable. Lance d'abord `python scripts/calculer_V.py` "
            "(environ 33 min), ou copie dans resultats/ un yams_V.npy déjà calculé.")
    return np.load(FICHIER_V)
