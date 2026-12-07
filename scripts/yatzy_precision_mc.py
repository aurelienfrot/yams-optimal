"""
Précision du Monte Carlo pour la probabilité de Yatzy (stratégie « majorité »).

Pour chaque taille d'échantillon n (10 000, 50 000, 100 000, 200 000),
on répète 500 fois l'estimation Monte Carlo, puis on trace :
  - la moyenne des 500 estimations,
  - l'intervalle [quantile 2,5 % ; quantile 97,5 %] des 500 estimations,
  - la valeur exacte et l'IC théorique ±1,96·sqrt(p(1-p)/n) pour comparaison.

Les parties sont simulées avec numpy, en vectorisé : toutes les parties d'un
même Monte Carlo sont jouées en même temps. C'est la même stratégie que dans
yatzy_simulation.py, mais environ 100 fois plus rapide.

Figure enregistrée dans resultats/precision_monte_carlo.png.
Nécessite matplotlib et tqdm.
Lancer : python scripts/yatzy_precision_mc.py
"""

import matplotlib.pyplot as plt
import numpy as np
from tqdm import tqdm

from yams.stockage import dossier_resultats

P_EXACTE = 347897 / 7558272
TAILLES = [10_000, 50_000, 100_000, 200_000]
N_REPET = 500
POSITIONS = np.arange(5)


def relancer(rng, des):
    """Garde le plus grand groupe de dés identiques et relance les autres.

    des : tableau (n_parties, 5) de valeurs 1..6.
    """
    # comptes[i, v-1] = nombre de dés valant v dans la partie i
    comptes = np.stack([(des == v).sum(axis=1) for v in range(1, 7)], axis=1)
    valeur = comptes.argmax(axis=1) + 1    # en cas d'égalité : la plus petite valeur
    nb = comptes.max(axis=1)               # taille du groupe gardé
    nouveaux = rng.integers(1, 7, size=des.shape)
    # les nb premières positions reçoivent la valeur gardée, les autres sont relancées
    return np.where(POSITIONS < nb[:, None], valeur[:, None], nouveaux)


def estimer_proba(rng, n):
    """Un Monte Carlo : joue n parties, renvoie la proportion de Yatzy."""
    des = rng.integers(1, 7, size=(n, 5))
    for _ in range(2):  # 2 relances (relancer un Yatzy ne change rien : on garde les 5 dés)
        des = relancer(rng, des)
    yatzy = (des == des[:, :1]).all(axis=1)
    return yatzy.mean()


def tracer(resultats):
    BLEU, GRIS, TEXTE = "#2a78d6", "#52514e", "#0b0b0b"

    x = np.array(TAILLES)
    moyennes = np.array([resultats[n].mean() for n in TAILLES])
    q = np.array([np.quantile(resultats[n], [0.025, 0.975]) for n in TAILLES])

    fig, ax = plt.subplots(figsize=(8, 5))
    # IC théorique (bande grise) et valeur exacte
    x_fin = np.linspace(x.min() * 0.8, x.max() * 1.1, 200)
    demi = 1.96 * np.sqrt(P_EXACTE * (1 - P_EXACTE) / x_fin)
    ax.fill_between(x_fin, P_EXACTE - demi, P_EXACTE + demi, color=GRIS, alpha=0.12, lw=0,
                    label="IC 95 % théorique ±1,96·√(p(1−p)/n)")
    ax.axhline(P_EXACTE, color=GRIS, lw=1.5, ls="--", label=f"Valeur exacte ({P_EXACTE:.5f})")
    # Monte Carlo : moyenne + quantiles 2,5 / 97,5 %
    ax.errorbar(x, moyennes, yerr=[moyennes - q[:, 0], q[:, 1] - moyennes],
                fmt="o", color=BLEU, ms=8, lw=2, capsize=6, capthick=2,
                label=f"Moyenne et quantiles 2,5–97,5 % de {N_REPET} estimations")

    ax.set_xscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{n:,}".replace(",", " ") for n in x])
    ax.minorticks_off()
    ax.set_xlabel("Nombre de parties par Monte Carlo (échelle log)", color=TEXTE)
    ax.set_ylabel("Probabilité estimée de Yatzy", color=TEXTE)
    ax.set_title("Précision du Monte Carlo selon le nombre de tirages", color=TEXTE, loc="left")
    ax.grid(axis="y", color="#e5e4e0", lw=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    fig.tight_layout()
    fig.savefig(dossier_resultats() / "precision_monte_carlo.png", dpi=150)
    plt.show()


def main(graine=937):
    rng = np.random.default_rng(graine)
    resultats = {}
    for n in TAILLES:
        resultats[n] = np.array(
            [estimer_proba(rng, n)
             for _ in tqdm(range(N_REPET), desc=f"n = {n:>7,}".replace(",", " "))]
        )

    print(f"\nValeur exacte : {P_EXACTE:.5f}\n")
    print(f"{'n':>8} | {'moyenne':>8} | {'q2.5%':>8} | {'q97.5%':>8} | {'IC théo ±':>9}")
    print("-" * 54)
    for n, est in resultats.items():
        q_bas, q_haut = np.quantile(est, [0.025, 0.975])
        demi_theo = 1.96 * np.sqrt(P_EXACTE * (1 - P_EXACTE) / n)
        print(f"{n:>8} | {est.mean():.5f} | {q_bas:.5f} | {q_haut:.5f} | {demi_theo:.5f}")

    tracer(resultats)


if __name__ == "__main__":
    main()
