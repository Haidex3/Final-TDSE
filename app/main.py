"""API del prototipo: POST /v1/consistencia/evaluar y GET /health."""
import uuid
from dataclasses import asdict

from fastapi import Depends, FastAPI, Header, Request

from app import auditoria, medidor
from app.config import obtener_config
from app.errores import NoAutorizado, registrar_manejadores
from app.registro import Registro
from app.schemas import RespuestaEvaluacion, SolicitudEvaluacion


def crear_app() -> FastAPI:
    config = obtener_config()
    registro = Registro(config.reglas_path)  # se carga una vez al arrancar

    app = FastAPI(
        title="Café Origen - Medidor de consistencia de promociones",
        description="Prototipo local. Compara la promoción mostrada con la regla vigente del registro.",
        version="1.0.0",
    )

    @app.middleware("http")
    async def poner_request_id(request: Request, call_next):
        request.state.request_id = str(uuid.uuid4())
        respuesta = await call_next(request)
        respuesta.headers["X-Request-ID"] = request.state.request_id
        return respuesta

    def exigir_api_key(x_api_key: str | None = Header(default=None)):
        if x_api_key != config.api_key:
            raise NoAutorizado()

    registrar_manejadores(app)

    @app.post(
        "/v1/consistencia/evaluar",
        response_model=RespuestaEvaluacion,
        summary="Evaluar la consistencia de una promoción mostrada",
        description=("Compara la promoción mostrada con la regla vigente del registro. "
                     "Devuelve CONSISTENTE, DISCREPANCIA, CONFLICTO o SIN_REGLA_VIGENTE. "
                     "Si hay conflicto o no hay regla vigente, no decide: pide decisión humana."),
        dependencies=[Depends(exigir_api_key)],
    )
    def evaluar(solicitud: SolicitudEvaluacion, request: Request):
        evaluacion = medidor.evaluar(registro, solicitud)
        request_id = request.state.request_id
        auditoria.registrar(config.auditoria_path, request_id, solicitud, evaluacion)
        return RespuestaEvaluacion(request_id=request_id, **asdict(evaluacion))

    @app.get("/health", summary="Estado del servicio")
    def health():
        return {"estado": "ok"}

    return app


app = crear_app()
