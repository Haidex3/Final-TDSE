"""Entradas inválidas y acceso no autorizado."""
URL = "/v1/consistencia/evaluar"
BASE = {"tienda_id": "T-01", "canal": "APP", "promocion_mostrada": "POL-02"}


def test_falta_promocion_mostrada(cliente_valido):
    r = cliente_valido.post(URL, json={"tienda_id": "T-01", "canal": "APP"})
    assert r.status_code == 400
    d = r.json()
    assert d["error"]["codigo"] == "ENTRADA_INVALIDA"
    assert d["request_id"]


def test_promocion_inexistente(cliente_valido):
    r = cliente_valido.post(URL, json={**BASE, "promocion_mostrada": "POL-99"})
    assert r.status_code == 422
    d = r.json()
    assert d["error"]["codigo"] == "PROMOCION_INEXISTENTE"
    assert d["request_id"]


def test_campo_extra_rechazado(cliente_valido):
    r = cliente_valido.post(URL, json={**BASE, "nombre": "Ana Pérez"})
    assert r.status_code == 400
    assert r.json()["error"]["codigo"] == "ENTRADA_INVALIDA"


def test_sin_api_key(cliente_valido):
    r = cliente_valido.post(URL, json=BASE, headers={"X-API-Key": ""})
    assert r.status_code == 401
    assert r.json()["error"]["codigo"] == "NO_AUTORIZADO"


def test_health(cliente_valido):
    assert cliente_valido.get("/health").json() == {"estado": "ok"}
