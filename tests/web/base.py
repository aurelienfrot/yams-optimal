"""Stockage des parties terminées dans une base SQLite, et export CSV."""
import csv
import io
import json
import re
import sqlite3
from datetime import datetime

from .conseil import NOMS_CASES

_SCHEMA = """
CREATE TABLE IF NOT EXISTS parties (
    id      TEXT PRIMARY KEY,
    pseudo  TEXT NOT NULL,
    debut   TEXT,
    fin     TEXT,
    total   INTEGER,
    tours   TEXT NOT NULL,   -- liste JSON des 15 tours
    recu_le TEXT NOT NULL
)
"""

_ID = re.compile(r"^[a-z0-9]{1,40}$")
_DES = re.compile(r"^[0-6]{1,5}$")


def connexion(chemin):
    con = sqlite3.connect(chemin)
    con.execute(_SCHEMA)
    return con


def valider(p):
    """Vérifie une partie envoyée par l'appli ; renvoie une version propre ou lève ValueError."""
    if not isinstance(p, dict):
        raise ValueError("partie illisible")
    pid, pseudo = p.get("id"), p.get("pseudo")
    if not isinstance(pid, str) or not _ID.match(pid):
        raise ValueError("identifiant invalide")
    if not isinstance(pseudo, str) or not 1 <= len(pseudo.strip()) <= 20:
        raise ValueError("pseudo invalide")
    tours = p.get("tours")
    if not isinstance(tours, list) or len(tours) != 15:
        raise ValueError("il faut 15 tours")
    propres = []
    for t in tours:
        jets, gardes = t.get("jets", []), t.get("gardes", [])
        if not (isinstance(jets, list) and 1 <= len(jets) <= 3 and all(isinstance(j, str) and _DES.match(j) for j in jets)):
            raise ValueError("jets invalides")
        if not (isinstance(gardes, list) and len(gardes) == len(jets) - 1 and all(isinstance(g, str) and _DES.match(g) for g in gardes)):
            raise ValueError("gardes invalides")
        if t.get("case") not in NOMS_CASES or not isinstance(t.get("points"), int):
            raise ValueError("case ou points invalides")
        propres.append({"jets": jets, "gardes": gardes, "case": t["case"], "points": t["points"],
                        "conseil": bool(t.get("conseil", False))})
    total = p.get("total")
    if not isinstance(total, int) or not 0 <= total <= 2000:
        raise ValueError("total invalide")
    texte = lambda v: str(v)[:20] if v is not None else None
    return {"id": pid, "pseudo": pseudo.strip(), "debut": texte(p.get("debut")),
            "fin": texte(p.get("fin")), "total": total, "tours": propres}


def ajouter(chemin, p):
    with connexion(chemin) as con:
        con.execute("INSERT OR REPLACE INTO parties VALUES (?,?,?,?,?,?,?)",
                    (p["id"], p["pseudo"], p["debut"], p["fin"], p["total"],
                     json.dumps(p["tours"]), datetime.now().isoformat(timespec="seconds")))


def supprimer(chemin, pid):
    with connexion(chemin) as con:
        con.execute("DELETE FROM parties WHERE id = ?", (pid,))


def toutes(chemin):
    with connexion(chemin) as con:
        lignes = con.execute("SELECT pseudo, debut, total, tours FROM parties ORDER BY debut").fetchall()
    return [{"pseudo": a, "debut": b, "total": c, "tours": json.loads(d)} for a, b, c, d in lignes]


def en_csv(parties):
    """Même format que l'export de l'appli, plus une colonne conseil_tourN (1 si le conseil était affiché)."""
    tete = ["pseudo", "debut"]
    for t in range(1, 16):
        tete += [f"jet1_tour{t}", f"garde1_tour{t}", f"jet2_tour{t}", f"garde2_tour{t}",
                 f"jet3_tour{t}", f"case_tour{t}", f"points_tour{t}", f"conseil_tour{t}"]
    tete.append("total")
    sortie = io.StringIO()
    w = csv.writer(sortie, delimiter=";", lineterminator="\n")
    w.writerow(tete)
    for p in parties:
        ligne = [p["pseudo"], p["debut"]]
        for t in p["tours"]:
            j, g = t["jets"] + [""] * 3, t["gardes"] + [""] * 2
            ligne += [j[0], g[0], j[1], g[1], j[2], t["case"], t["points"], int(t.get("conseil", False))]
        ligne.append(p["total"])
        w.writerow(ligne)
    return "﻿" + sortie.getvalue()   # BOM : Excel lit bien les accents
