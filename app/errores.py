"""Excepciones propias y manejadores que devuelven siempre el formato ErrorRespuesta."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class PromocionInexistente(Exception):
    pass


class NoAutorizado(Exception):
    pass


def _respuesta(request: Request, status: int, codigo: str, mensaje: str) -> JSONResponse:
    request_id = getattr(request.state, "request_id", "desconocido")
    return JSONResponse(
        status_code=status,
        content={"request_id": request_id, "error": {"codigo": codigo, "mensaje": mensaje}},
        headers={"X-Request-ID": request_id},
    )


def registrar_manejadores(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def entrada_invalida(request: Request, exc: RequestValidationError):
        # Sobrescribe el 422 por defecto de FastAPI: aquí la entrada inválida es 400.
        return _respuesta(request, 400, "ENTRADA_INVALIDA",
                          "La solicitud no cumple el formato esperado "
                          "(campos faltantes, inválidos o no permitidos).")

    @app.exception_handler(PromocionInexistente)
    async def promocion_inexistente(request: Request, exc: PromocionInexistente):
        return _respuesta(request, 422, "PROMOCION_INEXISTENTE",
                          "La promoción indicada no existe en el registro de reglas.")

    @app.exception_handler(NoAutorizado)
    async def no_autorizado(request: Request, exc: NoAutorizado):
        return _respuesta(request, 401, "NO_AUTORIZADO", "API key ausente o inválida.")

    @app.exception_handler(Exception)
    async def error_interno(request: Request, exc: Exception):
        # No se filtran detalles técnicos al cliente.
        return _respuesta(request, 500, "ERROR_INTERNO", "Error interno del servicio.")
