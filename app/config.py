"""Configuración leída de variables de entorno (se lee en cada llamada para poder cambiarla en pruebas)."""
import os
from dataclasses import dataclass


@dataclass
class Config:
    reglas_path: str
    auditoria_path: str
    api_key: str


def obtener_config() -> Config:
    return Config(
        reglas_path=os.getenv("REGLAS_PATH", "data/reglas_escenario_valido.json"),
        auditoria_path=os.getenv("AUDITORIA_PATH", "data/auditoria.jsonl"),
        api_key=os.getenv("API_KEY", "demo-key"),
    )
