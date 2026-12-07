"""Conseils de jeu pour l'appli Oyap, calculés à partir de la table V.

Ce module ne dépend que des tables du paquet `yams` (ROLLS, KEEPS, T, SUBSET,
P_ROLL, SCORES) et de la table V. Il refait la résolution d'un tour décrite
dans le plan (W3, W2, W1) pour pouvoir renvoyer la valeur de *toutes* les
options, pas seulement la meilleure.

Contrôle de cohérence : pour tout état, `valeur_debut_tour(état)` doit redonner
V[état] (voir tests/test_web_conseil.py). Si ce test passe, l'ordre des bits du
masque, les bonus et l'indexation de V sont les mêmes que dans `yams.tour`.
"""
from functools import lru_cache

import numpy as np

from yams.des import KEEPS, P_ROLL, ROLLS, SUBSET, T
from yams.score import SCORES

N_CASES = 15
CASE_YATZY = 14
HAUT_MAX = 63
BONUS_HAUT = 35
BONUS_YATZY = 50

# Même ordre et mêmes noms que dans l'appli et le CSV
NOMS_CASES = ["1", "2", "3", "4", "5", "6", "paire", "double_paire", "brelan",
              "carre", "petite_suite", "grande_suite", "full", "chance", "yatzy"]

_T = np.asarray(T, dtype=float)            # (462, 252) garde -> jet
_SUB = np.asarray(SUBSET, dtype=bool)      # (252, 462) garde contenue dans le jet
_P = np.asarray(P_ROLL, dtype=float)       # (252,)
_SC = np.asarray(SCORES, dtype=float)      # (252, 15) points bruts
_EST_YATZY = _SC[:, CASE_YATZY] == 50      # (252,)

_INDEX_JET = {tuple(int(n) for n in r): i for i, r in enumerate(ROLLS)}


def _valeurs_des(compteurs):
    """(n1, ..., n6) -> liste triée des valeurs, ex. (0,0,0,0,2,1) -> [5, 5, 6]."""
    return [f + 1 for f in range(6) for _ in range(int(compteurs[f]))]


_GARDES_VALEURS = [_valeurs_des(k) for k in KEEPS]
_GARDE_COMPLETE = np.array([len(v) == 5 for v in _GARDES_VALEURS])


def _max_sur_gardes(E):
    """Pour chaque jet, max de E sur les gardes contenues dans ce jet."""
    return np.where(_SUB, E[None, :], -np.inf).max(axis=1)


class Conseiller:
    """Résout les tours à la demande, avec un cache par état."""

    def __init__(self, V):
        if V.shape != (2 ** N_CASES, HAUT_MAX + 1, 2):
            raise ValueError(f"table V de forme inattendue : {V.shape}")
        self.V = V
        self._tour = lru_cache(maxsize=1024)(self._resoudre)

    # ---- résolution d'un tour ----------------------------------------------
    def _resoudre(self, masque, haut, y):
        """Toutes les valeurs du tour pour l'état (masque, haut, y)."""
        Q = np.full((len(_P), N_CASES), -np.inf)
        bonus_yatzy = BONUS_YATZY * _EST_YATZY if y == 1 else 0.0
        for c in range(N_CASES):
            if not (masque >> c) & 1:
                continue
            pts = _SC[:, c]
            m2 = masque & ~(1 << c)
            if c < 6:
                h2 = np.minimum(HAUT_MAX, haut + pts).astype(int)
                bonus = np.where((haut < HAUT_MAX) & (haut + pts >= HAUT_MAX), BONUS_HAUT, 0.0)
                y2 = np.full(len(_P), y)
            else:
                h2 = np.full(len(_P), haut)
                bonus = 0.0
                y2 = np.where(pts == 50, 1, y) if c == CASE_YATZY else np.full(len(_P), y)
            Q[:, c] = pts + bonus + bonus_yatzy + np.asarray(self.V[m2, h2, y2], dtype=float)
        W3 = Q.max(axis=1)
        E2 = _T @ W3          # valeur de chaque garde avant le 3e lancer
        W2 = _max_sur_gardes(E2)
        E1 = _T @ W2          # valeur de chaque garde avant le 2e lancer
        W1 = _max_sur_gardes(E1)
        return Q, E2, E1, float(_P @ W1)

    def valeur_debut_tour(self, masque, haut, y):
        if masque == 0:
            return 0.0
        return self._tour(masque, haut, y)[3]

    # ---- conseil pour une situation de jeu ----------------------------------
    def conseil(self, scores, bonus_yatzy, des, lancers_restants, n_options=5):
        """Meilleur coup pour une situation de l'appli.

        scores : 15 valeurs, None pour une case libre (ordre de SCORES)
        bonus_yatzy : total des bonus Yatzy déjà marqués
        des : 5 valeurs de 1 à 6 (ignorées si lancers_restants == 3)
        lancers_restants : 3 (tour pas commencé), 2, 1 ou 0

        Les espérances renvoyées sont des espérances du score FINAL de la
        partie (points déjà marqués + espérance des points restants).
        """
        if len(scores) != N_CASES:
            raise ValueError("il faut 15 cases")
        masque = sum(1 << c for c, s in enumerate(scores) if s is None)
        if masque == 0:
            raise ValueError("la partie est terminée")
        haut_brut = sum(s for s in scores[:6] if s is not None)
        haut = min(HAUT_MAX, haut_brut)
        y = 1 if scores[CASE_YATZY] == 50 else 0
        deja = sum(s for s in scores if s is not None) + bonus_yatzy + (BONUS_HAUT if haut_brut >= HAUT_MAX else 0)
        etat = {"masque": masque, "haut": haut, "y": y, "points_marques": deja}

        if lancers_restants == 3:
            return {"action": "lancer", "esperance": round(deja + self.valeur_debut_tour(masque, haut, y), 2), "etat": etat}

        if lancers_restants not in (0, 1, 2) or len(des) != 5 or any(d not in range(1, 7) for d in des):
            raise ValueError("dés ou lancers restants invalides")
        compteurs = tuple(sum(1 for d in des if d == f) for f in range(1, 7))
        r = _INDEX_JET[compteurs]
        Q, E2, E1, _ = self._tour(masque, haut, y)

        cases = sorted((c for c in range(N_CASES) if (masque >> c) & 1), key=lambda c: -Q[r, c])
        options_cases = [{"case": c, "nom": NOMS_CASES[c], "points": int(_SC[r, c]),
                          "esperance": round(deja + Q[r, c], 2)} for c in cases]

        if lancers_restants == 0:
            return {"action": "case", "case": cases[0], "nom": NOMS_CASES[cases[0]],
                    "esperance": options_cases[0]["esperance"],
                    "options": options_cases[:n_options], "etat": etat}

        E = E1 if lancers_restants == 2 else E2
        gardes = sorted(np.nonzero(_SUB[r])[0], key=lambda k: -E[k])
        options_gardes = [{"garder": _GARDES_VALEURS[k], "esperance": round(deja + E[k], 2)} for k in gardes]
        meilleure = gardes[0]
        if _GARDE_COMPLETE[meilleure]:
            # Garder les 5 dés = s'arrêter et inscrire tout de suite
            return {"action": "case", "case": cases[0], "nom": NOMS_CASES[cases[0]],
                    "esperance": options_cases[0]["esperance"], "arret": True,
                    "options": options_gardes[:n_options], "etat": etat}
        return {"action": "garder", "garder": _GARDES_VALEURS[meilleure],
                "esperance": options_gardes[0]["esperance"],
                "options": options_gardes[:n_options],
                "meilleure_case_maintenant": options_cases[0], "etat": etat}
