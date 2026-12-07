"""
Probabilité de Yatzy en 3 lancers, stratégie « majorité » : Monte Carlo en Python pur.

À chaque relance, on garde le plus grand groupe de dés identiques et on relance
les autres. Cette stratégie est optimale pour viser le Yatzy ; la valeur exacte
est 347 897 / 7 558 272 ≈ 4,603 %.

Indépendant du paquet yams. Nécessite tqdm.
Lancer : python scripts/yatzy_simulation.py   (environ 1 million de parties)
"""

import math
import random
from collections import Counter

from tqdm import tqdm

P_EXACTE = 347897 / 7558272


def garder_majorite(des):
    """Renvoie les dés du plus grand groupe de valeurs identiques."""
    valeur, nb = Counter(des).most_common(1)[0]
    return [valeur] * nb


def relancer(des):
    gardes = garder_majorite(des)
    return gardes + [random.randint(1, 6) for _ in range(5 - len(gardes))]


def yatzy():
    des = [random.randint(1, 6) for _ in range(5)]
    for _ in range(2):  # 2 relances
        if len(set(des)) > 1:
            des = relancer(des)
    return len(set(des)) == 1


def main(n=1_000_000):
    # random.seed(42)  # décommenter pour des résultats reproductibles
    succes = sum(yatzy() for _ in tqdm(range(n), desc="Simulations", unit="partie"))
    p = succes / n
    demi_ic = 1.96 * math.sqrt(p * (1 - p) / n)
    print(f"p estimée : {p:.5f}")
    print(f"IC 95 %   : [{p - demi_ic:.5f} ; {p + demi_ic:.5f}]")
    print(f"exacte    : {P_EXACTE:.5f}")


if __name__ == "__main__":
    main()
