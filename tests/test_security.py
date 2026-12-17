"""Tests de non-régression : chaque faille corrigée a son test."""

import importlib
import runpy

from flask import Flask

from app import config


def test_recherche_injection_sql(client):
    client.post("/tasks", json={"title": "Tâche privée"})
    resp = client.get("/tasks/search", query_string={"q": "' OR '1'='1"})
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_recherche_normale(client):
    client.post("/tasks", json={"title": "Réviser le CI/CD"})
    client.post("/tasks", json={"title": "Faire les courses"})
    resp = client.get("/tasks/search", query_string={"q": "CI/CD"})
    assert [t["title"] for t in resp.get_json()] == ["Réviser le CI/CD"]


def test_import_yaml_dangereux_refuse(client, tmp_path):
    temoin = tmp_path / "pirate"
    charge = f'!!python/object/apply:os.system ["echo pirate > {temoin}"]'
    resp = client.post("/tasks/import", data=charge)
    assert resp.status_code == 400
    assert not temoin.exists()


def test_import_yaml_format_invalide(client):
    resp = client.post("/tasks/import", data="titre: pas une liste")
    assert resp.status_code == 400


def test_import_yaml_valide(client):
    resp = client.post("/tasks/import", data="- Tâche A\n- Tâche B\n")
    assert resp.status_code == 201
    assert resp.get_json()["imported"] == 2


def test_serveur_de_developpement_securise(monkeypatch):
    options = {}
    monkeypatch.setattr(Flask, "run", lambda self, **kwargs: options.update(kwargs))
    runpy.run_path("wsgi.py", run_name="__main__")
    assert not options.get("debug")
    assert options.get("host", "127.0.0.1") == "127.0.0.1"


def test_secrets_lus_depuis_l_environnement(monkeypatch):
    noms = ["SECRET_KEY", "STORAGE_ACCESS_KEY_ID", "STORAGE_SECRET_ACCESS_KEY"]
    for nom in noms:
        monkeypatch.delenv(nom, raising=False)
    importlib.reload(config)
    assert all(getattr(config.Config, nom) == "" for nom in noms)
