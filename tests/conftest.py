"""Fixture: un TestClient por escenario, con reglas y bitácora aisladas."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

RAIZ = Path(__file__).resolve().parent.parent
HEADERS = {"X-API-Key": "demo-key"}


@pytest.fixture
def crear_cliente(monkeypatch, tmp_path):
    def _crear(escenario: str) -> TestClient:
        auditoria = tmp_path / "auditoria.jsonl"
        monkeypatch.setenv("REGLAS_PATH", str(RAIZ / "data" / f"reglas_escenario_{escenario}.json"))
        monkeypatch.setenv("AUDITORIA_PATH", str(auditoria))
        from app.main import crear_app  # se importa aquí para leer las variables ya fijadas
        cliente = TestClient(crear_app(), headers=HEADERS)
        cliente.auditoria_path = auditoria
        return cliente
    return _crear


@pytest.fixture
def cliente_valido(crear_cliente):
    return crear_cliente("valido")


@pytest.fixture
def cliente_conflicto(crear_cliente):
    return crear_cliente("conflicto")
