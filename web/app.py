"""Serveur Flask de l'appli Oyap.

Adresses :
  GET    /                    la page de l'appli (static/index.html)
  POST   /api/conseil         meilleur coup pour une situation
  POST   /api/parties         enregistre une partie terminée
  DELETE /api/parties/<id>    retire une partie (bouton « Annuler la case » après la fin)
  GET    /api/parties.csv     toutes les parties ; ?cle=... si OYAP_CLE est défini
  GET    /api/sante           vérifie que le serveur et la table V sont prêts

Réglages par variables d'environnement :
  OYAP_V    chemin de yams_V.npy   (défaut : resultats/yams_V.npy à la racine du dépôt)
  OYAP_DB   chemin de la base SQLite (défaut : oyap.db dans le dossier personnel, hors du dépôt)
  OYAP_CLE  mot de passe pour télécharger le CSV (facultatif)
"""
import os
from pathlib import Path

import numpy as np
from flask import Flask, Response, abort, jsonify, request, send_from_directory

from . import base
from .conseil import Conseiller

RACINE = Path(__file__).resolve().parent.parent
STATIC = Path(__file__).resolve().parent / "static"


def create_app(V=None, chemin_db=None, cle=None):
    app = Flask(__name__, static_folder=None)
    # Par défaut hors du dépôt, pour qu'il ne contienne jamais de données
    chemin_db = chemin_db or os.environ.get("OYAP_DB", str(Path.home() / "oyap.db"))
    cle = cle if cle is not None else os.environ.get("OYAP_CLE", "")
    etat = {"conseiller": Conseiller(V) if V is not None else None}

    def conseiller():
        # Chargement paresseux : mmap, donc rapide et peu gourmand en mémoire
        if etat["conseiller"] is None:
            chemin_v = os.environ.get("OYAP_V", str(RACINE / "resultats" / "yams_V.npy"))
            etat["conseiller"] = Conseiller(np.load(chemin_v, mmap_mode="r"))
        return etat["conseiller"]

    @app.get("/")
    def page():
        return send_from_directory(STATIC, "index.html")

    @app.get("/api/sante")
    def sante():
        try:
            c = conseiller()
            return jsonify(ok=True, esperance_partie=round(c.valeur_debut_tour(2 ** 15 - 1, 0, 0), 4))
        except Exception as e:   # noqa: BLE001 - on veut voir l'erreur dans le navigateur
            return jsonify(ok=False, erreur=str(e)), 500

    @app.post("/api/conseil")
    def api_conseil():
        d = request.get_json(silent=True) or {}
        try:
            scores = [None if s is None else int(s) for s in d["scores"]]
            reponse = conseiller().conseil(scores, int(d.get("bonus_yatzy", 0)),
                                           [int(x) for x in d.get("des", [])],
                                           int(d["lancers_restants"]))
        except (KeyError, TypeError, ValueError) as e:
            return jsonify(erreur=str(e)), 400
        return jsonify(reponse)

    @app.post("/api/parties")
    def api_ajouter():
        try:
            p = base.valider(request.get_json(silent=True))
        except ValueError as e:
            return jsonify(erreur=str(e)), 400
        base.ajouter(chemin_db, p)
        return jsonify(ok=True)

    @app.delete("/api/parties/<pid>")
    def api_supprimer(pid):
        base.supprimer(chemin_db, pid)
        return jsonify(ok=True)

    @app.get("/api/parties.csv")
    def api_csv():
        if cle and request.args.get("cle") != cle:
            abort(403)
        return Response(base.en_csv(base.toutes(chemin_db)), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=oyap-parties.csv"})

    return app


if __name__ == "__main__":
    # Essai en local : python -m web.app, puis ouvrir http://127.0.0.1:5000
    create_app().run(debug=True)
