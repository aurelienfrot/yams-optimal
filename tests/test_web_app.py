"""Tests du serveur Flask (web/app.py) avec une table V nulle et une base temporaire."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # rend le dossier web/ importable

import numpy as np
import pytest

from web.app import create_app
from web.conseil import NOMS_CASES


@pytest.fixture
def client(tmp_path):
    app = create_app(V=np.zeros((2 ** 15, 64, 2)), chemin_db=str(tmp_path / "test.db"), cle="secret")
    return app.test_client()


def partie(pid="pabc123", pseudo="Camille"):
    tours = [{"jets": ["11234", "11155"], "gardes": ["11"], "case": NOMS_CASES[i], "points": 2, "conseil": i == 0}
             for i in range(15)]
    return {"id": pid, "pseudo": pseudo, "debut": "2026-12-07 15:00", "fin": "2026-12-07 15:20",
            "total": 30, "tours": tours}


def test_page(client):
    assert b"Oyap" in client.get("/").data


def test_conseil(client):
    scores = [0] * 15
    scores[13] = None
    r = client.post("/api/conseil", json={"scores": scores, "des": [1, 2, 3, 5, 6], "lancers_restants": 2})
    assert r.status_code == 200 and r.get_json()["garder"] == [5, 6]


def test_conseil_invalide(client):
    assert client.post("/api/conseil", json={"scores": [None] * 3}).status_code == 400


def test_enregistrer_exporter_supprimer(client):
    assert client.post("/api/parties", json=partie()).status_code == 200
    assert client.get("/api/parties.csv").status_code == 403
    csv = client.get("/api/parties.csv?cle=secret").data.decode("utf-8-sig").splitlines()
    assert csv[0].startswith("pseudo;debut;jet1_tour1;garde1_tour1;jet2_tour1")
    assert csv[1].startswith("Camille;2026-12-07 15:00;11234;11;11155;;;1;2;1;")
    assert client.delete("/api/parties/pabc123").status_code == 200
    assert len(client.get("/api/parties.csv?cle=secret").data.decode("utf-8-sig").splitlines()) == 1


def test_partie_invalide_refusee(client):
    p = partie()
    p["tours"] = p["tours"][:3]
    assert client.post("/api/parties", json=p).status_code == 400
