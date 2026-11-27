"""Escenario conflicto: POL-01 y POL-02 vigentes sin precedencia."""
URL = "/v1/consistencia/evaluar"
SOLICITUD = {"tienda_id": "T-01", "canal": "APP", "promocion_mostrada": "POL-02",
             "cliente_activo": True}


def test_conflicto_exige_decision_humana(cliente_conflicto):
    r = cliente_conflicto.post(URL, json=SOLICITUD)
    assert r.status_code == 200
    d = r.json()
    assert d["resultado"] == "CONFLICTO"
    assert d["requiere_decision_humana"] is True
    assert d["reglas_en_conflicto"] == ["POL-01", "POL-02"]
    assert "decisión humana" in d["explicacion"]


def test_bitacora_no_guarda_cliente_activo(cliente_conflicto):
    cliente_conflicto.post(URL, json=SOLICITUD)
    contenido = cliente_conflicto.auditoria_path.read_text(encoding="utf-8")
    assert contenido.strip()
    assert "cliente_activo" not in contenido
