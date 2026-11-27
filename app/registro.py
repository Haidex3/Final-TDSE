"""Registro de reglas: carga un JSON y responde consultas simples."""
import json


class Registro:
    def __init__(self, ruta: str):
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)
        self._reglas = {r["id"]: r for r in datos["reglas"]}

    def existe(self, promo_id: str) -> bool:
        return promo_id in self._reglas

    def obtener(self, promo_id: str) -> dict | None:
        return self._reglas.get(promo_id)

    def vigentes_de(self, familia: str) -> list[dict]:
        """Reglas vigentes de la familia con doble aprobación (comercial y operaciones)."""
        return [
            r for r in self._reglas.values()
            if r["familia"] == familia
            and r["estado"] == "vigente"
            and {"comercial", "operaciones"}.issubset(set(r.get("aprobada_por", [])))
        ]
