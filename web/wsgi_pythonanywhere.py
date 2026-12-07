# Contenu à coller dans le fichier WSGI de PythonAnywhere (onglet « Web », lien « WSGI configuration file »).
# Remplacer TON_PSEUDO par ton nom d'utilisateur PythonAnywhere, et choisir une clé pour le CSV.
import os
import sys

DEPOT = "/home/TON_PSEUDO/yams-optimal"
if DEPOT not in sys.path:
    sys.path.insert(0, DEPOT)          # rend « import yams » et « import web » possibles

os.environ["OYAP_V"] = DEPOT + "/resultats/yams_V.npy"
os.environ["OYAP_DB"] = "/home/TON_PSEUDO/oyap.db"     # hors du dépôt : un git pull n'y touche pas
os.environ["OYAP_CLE"] = "choisis-un-mot-de-passe"     # le CSV sera à /api/parties.csv?cle=...

from web.app import create_app  # noqa: E402

application = create_app()
