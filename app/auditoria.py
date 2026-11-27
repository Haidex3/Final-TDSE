"""Bitácora JSONL. No guarda cliente_activo ni ningún dato personal."""
import json
from datetime import datetime, timezone
from pathlib import Path


def registrar(ruta: str, request_id: str, solicitud, evaluacion) -> None:
    linea = {
        "request_id": request_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tienda_id": solicitud.tienda_id,
        "canal": solicitud.canal,
        "promocion_mostrada": solicitud.promocion_mostrada,
        "resultado": evaluacion.resultado,
        "regla_vigente": evaluacion.regla_vigente,
        "version": evaluacion.version,
    }
    destino = Path(ruta)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("a", encoding="utf-8") as f:
        f.write(json.dumps(linea, ensure_ascii=False) + "\n")
