"""
Stratégie optimale du Yams en solitaire, par programmation dynamique à rebours.

Organisation du paquet (chaque module n'importe que ceux qui le précèdent) :

  des.py         jets et ensembles de dés gardés, probabilités de transition
  relance.py     relance(W) : valeur avant une relance, meilleure garde
  score.py       règles : points bruts de chaque jet dans chaque case, bonus
  etats.py       représentation d'un état (masque, haut, y) et de la table V
  tour.py        résolution d'un tour : resoudre_tour, conseil
  calcul.py      remplissage de V (partie complète ou petit sous-jeu)
  stockage.py    emplacement des fichiers de résultats, chargement de V
  simulation.py  simulation de parties complètes en suivant la stratégie optimale

Exemple :
    from yams.stockage import charger_V
    from yams.etats import GRILLE_VIDE
    from yams.tour import conseil

    V = charger_V()
    conseil(GRILLE_VIDE, 0, 0, V, (1, 1, 3, 6, 6), lancer=1)   # dés à garder
"""
