# Yams : stratégie optimale

Calcul exact de la stratégie qui maximise l'espérance du score final au Yams joué
en solitaire, puis étude de la distribution du score final sous cette stratégie.

**Résultat principal : une partie jouée parfaitement rapporte en moyenne 310,4754 points.**

## Règles utilisées

15 cases : 1 à 6, Paire, Double paire, Brelan, Carré, Petite suite, Grande suite,
Full, Chance, Yatzy.

- Paire, Double paire, Brelan, Carré : somme des 5 dés.
- Petite suite (1-2-3-4, 2-3-4-5 ou 3-4-5-6) : 30. Grande suite : 40. Full : 25. Yatzy : 50.
- Les combinaisons s'emboîtent : un carré compte aussi comme paire, double paire et
  brelan ; un Yatzy compte aussi comme carré et full ; une grande suite est aussi une petite suite.
- Bonus de 35 points quand la partie haute atteint 63.
- Bonus de 50 points pour chaque Yatzy supplémentaire, seulement si la case Yatzy
  a été remplie avec 50.

## Méthode

Programmation dynamique à rebours. Au début d'un tour, l'état du jeu est :

- les cases encore libres (masque de 15 bits) ;
- le total de la partie haute, plafonné à 63 ;
- si la case Yatzy vaut 50 (pour le bonus Yatzy).

`V[masque, haut, y]` est l'espérance des points restant à marquer en jouant
parfaitement. On la calcule en partant des grilles presque pleines. Pour chaque
état, un tour se résout lui aussi à rebours : choix de la case après le 3e lancer,
puis choix des dés à garder après le 2e, puis après le 1er.

Les 252 jets et les 462 ensembles de dés gardés possibles sont représentés par des
tuples de 6 compteurs (nombre de 1, de 2, …, de 6).

## Organisation

```
yams/           le paquet : des fonctions seulement
  des.py          jets, gardes, probabilités de transition
  relance.py      valeur avant une relance et meilleure garde
  score.py        points de chaque jet dans chaque case, bonus
  etats.py        représentation des états et de la table V
  tour.py         résolution d'un tour, conseil pour un jet donné
  calcul.py       remplissage de V
  stockage.py     emplacement des résultats, chargement de V
  simulation.py   simulation de parties complètes
scripts/        ce qu'on lance pour produire des résultats
tests/          tests automatiques (pytest)
resultats/      fichiers produits par les scripts (non suivis par git)
```

## Installation

Depuis le dossier du projet :

```
pip install -r requirements.txt
```

## Utilisation

| Commande | Ce qu'elle fait | Durée |
|---|---|---|
| `pytest` | lance tous les tests | ~30 s |
| `pytest -m "not lent"` | saute les tests de simulation | quelques s |
| `python scripts/exemples.py` | premiers pas : valeurs et conseils | quelques s |
| `python scripts/calculer_V.py` | calcule la table V (`resultats/yams_V.npy`) | ~33 min |
| `python scripts/simuler_distribution.py` | distribution du score final et figures | quelques min |
| `python scripts/yatzy_simulation.py` | probabilité de Yatzy, Monte Carlo simple | ~1 min |
| `python scripts/yatzy_precision_mc.py` | précision du Monte Carlo selon n | quelques min |

Les tests de `tests/test_table_V.py` ne tournent qu'une fois la table V calculée.

Pour demander un conseil en cours de partie :

```python
from yams.stockage import charger_V
from yams.etats import GRILLE_VIDE, masque
from yams.tour import conseil

V = charger_V()
conseil(GRILLE_VIDE, 0, 0, V, (1, 1, 3, 6, 6), lancer=1)        # dés à garder
conseil(masque(["Full", "Chance"]), 50, 0, V, (2, 2, 5, 5, 5), lancer=3)   # case à remplir
```
