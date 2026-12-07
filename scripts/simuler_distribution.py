"""
Distribution du score final sous la stratégie optimale.

Simule 100 000 parties complètes (voir yams/simulation.py), puis :
  - affiche la moyenne (comparée à V[grille vide] = 310,4754), l'écart-type,
    les quantiles et la fréquence des bonus ;
  - trace la fonction de répartition  -> resultats/yams_repartition.png
  - trace la densité (histogramme)     -> resultats/yams_densite.png

Les scores simulés sont enregistrés dans resultats/yams_scores_simules.npy.
Si ce fichier existe déjà, le script le recharge au lieu de resimuler.

Lancer depuis la racine du projet :
    python scripts/simuler_distribution.py               (recharge si possible)
    python scripts/simuler_distribution.py --resimuler   (force une nouvelle simulation)
"""

import sys

import numpy as np

from yams.etats import GRILLE_VIDE
from yams.simulation import simuler_parties
from yams.stockage import FICHIER_SCORES, charger_V, dossier_resultats

N_PARTIES = 100_000

BLEU = "#257de0"          # couleur de la série
TEXTE = "#191919"
TEXTE_2 = "#666666"
GRILLE = "#e5e5e5"


def resume(scores, V):
    n = len(scores)
    moy, et = scores.mean(), scores.std(ddof=1)
    attendu = V[GRILLE_VIDE, 0, 0]
    se = et / np.sqrt(n)
    print(f"\n{n:,} parties".replace(",", " "))
    print(f"   Moyenne simulée : {moy:8.3f} ± {se:.3f}   (V calculé : {attendu:.4f}, "
          f"écart = {(moy - attendu) / se:+.2f} écarts-types)")
    print(f"   Écart-type      : {et:8.3f}")
    print(f"   Minimum / maximum : {scores.min()} / {scores.max()}")
    for q in (1, 5, 10, 25, 50, 75, 90, 95, 99):
        print(f"   Quantile {q:2d} %   : {np.percentile(scores, q):6.1f}")
    if abs(moy - attendu) > 4 * se:
        print("   ATTENTION : la moyenne simulée s'écarte de V de plus de 4 écarts-types.")


def _style(ax):
    for cote in ("top", "right"):
        ax.spines[cote].set_visible(False)
    for cote in ("left", "bottom"):
        ax.spines[cote].set_color(GRILLE)
    ax.tick_params(colors=TEXTE_2, labelsize=9)
    ax.grid(axis="y", color=GRILLE, linewidth=0.8)
    ax.set_axisbelow(True)


def _repere(ax, x, texte, y_texte):
    ax.axvline(x, color=TEXTE_2, linewidth=1, linestyle="--")
    ax.text(x + 3, y_texte, texte, color=TEXTE_2, fontsize=9, va="top")


def tracer(scores):
    import matplotlib.pyplot as plt

    dossier = dossier_resultats()
    n = len(scores)
    moy, med = scores.mean(), np.median(scores)
    titre_n = f"{n:,} parties simulées, stratégie optimale".replace(",", " ")

    # Figure 1 : fonction de répartition empirique
    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.sort(scores)
    F = np.arange(1, n + 1) / n
    ax.step(x, F, where="post", color=BLEU, linewidth=2)
    _style(ax)
    ax.set_ylim(0, 1.02)
    _repere(ax, med, f"médiane {med:.0f}", 0.98)
    ax.set_xlabel("Score final", color=TEXTE)
    ax.set_ylabel("P(score ≤ x)", color=TEXTE)
    ax.set_title(f"Fonction de répartition du score final\n{titre_n}",
                 color=TEXTE, fontsize=12, loc="left")
    fig.tight_layout()
    fig.savefig(dossier / "yams_repartition.png", dpi=150)

    # Figure 2 : densité (histogramme normalisé, classes de 5 points)
    fig, ax = plt.subplots(figsize=(8, 5))
    largeur = 5
    bornes = np.arange(np.floor(scores.min() / largeur) * largeur,
                       scores.max() + largeur + 1, largeur)
    ax.hist(scores, bins=bornes, density=True, color=BLEU,
            edgecolor="white", linewidth=0.6)
    _style(ax)
    haut = ax.get_ylim()[1]
    _repere(ax, moy, f"moyenne {moy:.1f}", haut * 0.98)
    ax.set_xlabel("Score final", color=TEXTE)
    ax.set_ylabel(f"Densité (classes de {largeur} points)", color=TEXTE)
    ax.set_title(f"Densité du score final\n{titre_n}",
                 color=TEXTE, fontsize=12, loc="left")
    fig.tight_layout()
    fig.savefig(dossier / "yams_densite.png", dpi=150)

    print(f"\nFigures enregistrées dans {dossier} : yams_repartition.png, yams_densite.png")
    plt.show()


def main():
    V = charger_V()
    if FICHIER_SCORES.exists() and "--resimuler" not in sys.argv:
        scores = np.load(FICHIER_SCORES)
        print(f"Scores rechargés depuis {FICHIER_SCORES} (--resimuler pour recommencer).")
    else:
        print(f"Simulation de {N_PARTIES:,} parties :".replace(",", " "))
        scores, bonus_haut, nb_bonus_yatzy = simuler_parties(V, n=N_PARTIES)
        dossier_resultats()
        np.save(FICHIER_SCORES, scores)
        print(f"\n   Bonus partie haute obtenu : {bonus_haut.mean():6.2%} des parties")
        print(f"   Au moins un bonus Yatzy   : {(nb_bonus_yatzy > 0).mean():6.2%} des parties")
    resume(scores, V)
    tracer(scores)


if __name__ == "__main__":
    main()
