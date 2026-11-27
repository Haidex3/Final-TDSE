"""Lógica pura de consistencia (sin FastAPI en la lógica). Devuelve una Evaluacion."""
from dataclasses import dataclass, field

from app.errores import PromocionInexistente

FUENTE = "registro_reglas"


@dataclass
class Evaluacion:
    resultado: str
    regla_vigente: str | None
    version: int | None
    fuente: str
    explicacion: str
    requiere_decision_humana: bool
    aplica_al_cliente: bool | None = None
    reglas_en_conflicto: list[str] = field(default_factory=list)


def _aplica_al_cliente(regla: dict, cliente_activo: bool | None) -> tuple[bool | None, str]:
    """Devuelve (valor, frase para la explicación). Nunca lanza error."""
    if not regla.get("requiere_cliente_activo"):
        return None, "La regla no exige cliente activo, por lo que no se evalúa si aplica al cliente."
    if cliente_activo is None:
        return None, ("La regla exige cliente activo pero no se recibió ese dato; "
                      "no se puede indicar si aplica al cliente.")
    if cliente_activo:
        return True, "El cliente está activo y cumple la condición de la regla."
    return False, "El cliente no está activo, por lo que la regla no le aplica."


def evaluar(registro, solicitud) -> Evaluacion:
    # 1. La promoción mostrada debe existir.
    mostrada = registro.obtener(solicitud.promocion_mostrada)
    if mostrada is None:
        raise PromocionInexistente(solicitud.promocion_mostrada)

    # 2. Vigentes de su familia (ya con doble aprobación); las que tienen
    #    "reemplazada_por" no compiten.
    familia = mostrada["familia"]
    candidatas = [r for r in registro.vigentes_de(familia) if not r.get("reemplazada_por")]

    # 3. Ninguna vigente.
    if len(candidatas) == 0:
        return Evaluacion(
            resultado="SIN_REGLA_VIGENTE", regla_vigente=None, version=None, fuente=FUENTE,
            explicacion=(f"No hay ninguna regla vigente y con doble aprobación para la familia "
                         f"{familia} en {FUENTE}. Se requiere decisión humana."),
            requiere_decision_humana=True,
        )

    # 4. Dos o más vigentes sin precedencia: no se decide cuál manda.
    if len(candidatas) >= 2:
        ids = sorted(r["id"] for r in candidatas)
        return Evaluacion(
            resultado="CONFLICTO", regla_vigente=None, version=None, fuente=FUENTE,
            explicacion=(f"Las reglas {', '.join(ids)} de la familia {familia} están vigentes a la "
                         f"vez y ninguna reemplaza a la otra en {FUENTE}. Se requiere decisión "
                         f"humana para definir cuál prevalece; el sistema no lo decide."),
            requiere_decision_humana=True, reglas_en_conflicto=ids,
        )

    # 5. Una vigente: comparar con la mostrada.
    vigente = candidatas[0]
    aplica, frase = _aplica_al_cliente(vigente, solicitud.cliente_activo)
    if vigente["id"] == solicitud.promocion_mostrada:
        resultado = "CONSISTENTE"
        base = (f"La promoción mostrada ({vigente['id']}) coincide con la regla vigente "
                f"{vigente['id']} versión {vigente['version']} (fuente: {FUENTE}).")
    else:
        resultado = "DISCREPANCIA"
        base = (f"Se mostró {solicitud.promocion_mostrada}, pero la regla vigente es "
                f"{vigente['id']} versión {vigente['version']} (fuente: {FUENTE}).")
    return Evaluacion(
        resultado=resultado, regla_vigente=vigente["id"], version=vigente["version"],
        fuente=FUENTE, explicacion=f"{base} {frase}",
        requiere_decision_humana=False, aplica_al_cliente=aplica,
    )
