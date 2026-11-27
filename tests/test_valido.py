"""Escenario válido: la precedencia ya fue decidida (POL-02 vigente)."""
URL = "/v1/consistencia/evaluar"


def test_pol02_es_consistente(cliente_valido):
    r = cliente_valido.post(URL, json={"tienda_id": "T-01", "canal": "APP",
                                       "promocion_mostrada": "POL-02", "cliente_activo": True})
    assert r.status_code == 200
    d = r.json()
    assert d["resultado"] == "CONSISTENTE"
    assert d["regla_vigente"] == "POL-02"
    assert d["version"] == 2
    assert d["request_id"]
    assert d["requiere_decision_humana"] is False
    assert d["aplica_al_cliente"] is True


def test_pol01_es_discrepancia(cliente_valido):
    r = cliente_valido.post(URL, json={"tienda_id": "T-01", "canal": "POS",
                                       "promocion_mostrada": "POL-01"})
    assert r.status_code == 200
    d = r.json()
    assert d["resultado"] == "DISCREPANCIA"
    assert d["regla_vigente"] == "POL-02"


def test_sin_cliente_activo_no_falla(cliente_valido):
    r = cliente_valido.post(URL, json={"tienda_id": "T-01", "canal": "APP",
                                       "promocion_mostrada": "POL-02"})
    assert r.status_code == 200
    assert r.json()["aplica_al_cliente"] is None
