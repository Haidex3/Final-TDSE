"""Modelos de entrada y salida (Pydantic v2)."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SolicitudEvaluacion(BaseModel):
    # extra="forbid": cualquier campo no previsto (nombre, documento...) se rechaza.
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {"tienda_id": "T-01", "canal": "APP",
                 "promocion_mostrada": "POL-02", "cliente_activo": True}
            ]
        },
    )

    tienda_id: str = Field(min_length=1)
    canal: Literal["APP", "POS"]
    promocion_mostrada: str = Field(min_length=1)
    cliente_activo: bool | None = None


class RespuestaEvaluacion(BaseModel):
    request_id: str
    resultado: Literal["CONSISTENTE", "DISCREPANCIA", "CONFLICTO", "SIN_REGLA_VIGENTE"]
    regla_vigente: str | None = None
    version: int | None = None
    fuente: str
    explicacion: str
    requiere_decision_humana: bool
    aplica_al_cliente: bool | None = None
    reglas_en_conflicto: list[str] = Field(default_factory=list)


class DetalleError(BaseModel):
    codigo: str
    mensaje: str


class ErrorRespuesta(BaseModel):
    request_id: str
    error: DetalleError
