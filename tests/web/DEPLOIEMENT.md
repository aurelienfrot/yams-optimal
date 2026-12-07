# Mettre Oyap en ligne sur PythonAnywhere

## 0. Où va chaque fichier

Le dossier `web/` et les deux tests s'ajoutent au dépôt `yams-optimal`, sans toucher au paquet `yams` :

```
yams-optimal/
├── yams/                     (inchangé)
├── web/
│   ├── __init__.py
│   ├── app.py                serveur Flask : page + adresses /api/...
│   ├── conseil.py            calcul des conseils à partir de la table V
│   ├── base.py               base SQLite des parties + export CSV
│   ├── wsgi_pythonanywhere.py  modèle du fichier WSGI
│   └── static/index.html     l'appli Oyap (HTML, CSS, JavaScript)
├── tests/
│   ├── test_web_conseil.py
│   └── test_web_app.py
└── resultats/yams_V.npy      (pas dans git : à envoyer à la main, étape 3)
```

Ce sont uniquement des fichiers nouveaux : aucun fichier déjà poussé n'est modifié.
Flask s'installe à part (`pip install flask` en local, déjà présent sur PythonAnywhere), et la base
`oyap.db` est créée dans ton dossier personnel, hors du dépôt.

## 1. Essayer sur ton ordinateur

```bash
pip install flask
pytest tests/test_web_conseil.py tests/test_web_app.py
python -m web.app
```

Puis ouvrir http://127.0.0.1:5000. Le test `test_retrouve_V_sur_des_etats_au_hasard` est le plus important :
il vérifie que les conseils recalculés retombent exactement sur ta table V (310,4754 pour la grille vide).
S'il échoue, c'est que l'ordre des bits du masque ou l'indexation de V diffère : envoie-moi `yams/etats.py`.

Sans clé définie en local, le CSV est à http://127.0.0.1:5000/api/parties.csv

## 2. Compte et code

1. Créer un compte « Beginner » sur https://eu.pythonanywhere.com (serveurs en Europe).
2. Mettre le dépôt sur GitHub (public, ou privé avec un jeton d'accès).
3. Sur PythonAnywhere, onglet « Consoles » → « Bash » :
   ```bash
   git clone https://github.com/TON_COMPTE/yams-optimal.git
   cd yams-optimal
   python3 -c "import flask, numpy; print(flask.__version__, numpy.__version__)"
   ```
   Flask et numpy sont normalement déjà installés. Sinon : `pip3 install --user flask numpy`.

## 3. Envoyer la table V

Onglet « Files » → dossier `yams-optimal` → créer le dossier `resultats` → bouton « Upload a file » → `yams_V.npy` (34 Mo).

## 4. Créer l'application web

1. Onglet « Web » → « Add a new web app » → « Manual configuration » → la version de Python la plus récente proposée.
2. Cliquer sur le lien « WSGI configuration file », tout effacer, coller le contenu de `web/wsgi_pythonanywhere.py`,
   remplacer `TON_PSEUDO` et la clé, enregistrer.
3. Bouton vert « Reload ».
4. Ouvrir https://TON_PSEUDO.eu.pythonanywhere.com/api/sante : doit afficher `"ok": true` et `310.4754`.
5. Ouvrir https://TON_PSEUDO.eu.pythonanywhere.com : c'est Oyap.

En cas d'erreur, l'onglet « Web » donne le lien vers le « error log ».

## 5. Mettre à jour plus tard

```bash
cd ~/yams-optimal && git pull
```
puis « Reload » dans l'onglet « Web ». La base `~/oyap.db` n'est pas touchée.

## 6. Entretien

- Compte gratuit : l'application expire au bout d'un mois. Se connecter et cliquer « Run until 1 month from today » dans l'onglet « Web ».
- Récupérer les parties : https://TON_PSEUDO.eu.pythonanywhere.com/api/parties.csv?cle=TA_CLE
- Sauvegarde : télécharger `oyap.db` depuis l'onglet « Files » de temps en temps.
