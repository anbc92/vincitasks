"""Tests IAST – VinciTasks TP4 étape 3.

Ces tests vérifient les en-têtes de sécurité HTTP renvoyés par l'application.
Marqués xfail jusqu'à ce que les en-têtes soient ajoutés à l'étape 2.
"""

import pytest


@pytest.mark.xfail(reason="X-Content-Type-Options absent avant l'étape 2")
def test_x_content_type_options(client):
    resp = client.get("/tasks")
    assert "X-Content-Type-Options" in resp.headers
    assert resp.headers["X-Content-Type-Options"] == "nosniff"


@pytest.mark.xfail(reason="X-Frame-Options absent avant l'étape 2")
def test_x_frame_options(client):
    resp = client.get("/tasks")
    assert "X-Frame-Options" in resp.headers


@pytest.mark.xfail(reason="Content-Security-Policy absent avant l'étape 2")
def test_content_security_policy(client):
    resp = client.get("/tasks")
    assert "Content-Security-Policy" in resp.headers
