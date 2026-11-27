# Contrato de la API — Medidor de consistencia de promociones

**Endpoint:** `POST /v1/consistencia/evaluar`
**Cabecera obligatoria:** `X-API-Key: demo-key` (valor configurable con `API_KEY`)
**Cabecera de respuesta:** `X-Request-ID` (UUID4, también va en el cuerpo como `request_id`)

## Solicitud

| Campo | Tipo | Obligatorio | Notas |
|---|---|---|---|
| `tienda_id` | string | Sí | Identificador de la tienda |
| `canal` | `"APP"` \| `"POS"` | Sí | |
| `promocion_mostrada` | string | Sí | ID de la promoción (ej. `POL-02`) |
| `cliente_activo` | boolean | No | Si no llega, `aplica_al_cliente` será `null` |

Cualquier otro campo (nombre, documento, etc.) se rechaza con 400.

## Respuesta 200

| Campo | Descripción |
|---|---|
| `request_id` | Identificador de la solicitud |
| `resultado` | `CONSISTENTE`, `DISCREPANCIA`, `CONFLICTO` o `SIN_REGLA_VIGENTE` |
| `regla_vigente` | ID de la regla vigente (o `null`) |
| `version` | Versión de la regla vigente (o `null`) |
| `fuente` | Siempre `registro_reglas` |
| `explicacion` | Texto en español con ID, versión y fuente |
| `requiere_decision_humana` | `true` en CONFLICTO y SIN_REGLA_VIGENTE |
| `aplica_al_cliente` | `true`/`false`/`null` |
| `reglas_en_conflicto` | IDs en conflicto (vacío si no hay) |

## Ejemplos

### Caso válido (escenario válido)
Solicitud:
```json
{"tienda_id": "T-01", "canal": "APP", "promocion_mostrada": "POL-02", "cliente_activo": true}
```
Respuesta 200:
```json
{
  "request_id": "7d0c6b0e-0000-4000-8000-000000000001",
  "resultado": "CONSISTENTE",
  "regla_vigente": "POL-02",
  "version": 2,
  "fuente": "registro_reglas",
  "explicacion": "La promoción mostrada (POL-02) coincide con la regla vigente POL-02 versión 2 (fuente: registro_reglas). El cliente está activo y cumple la condición de la regla.",
  "requiere_decision_humana": false,
  "aplica_al_cliente": true,
  "reglas_en_conflicto": []
}
```

### Caso inválido
Solicitud (falta `promocion_mostrada`):
```json
{"tienda_id": "T-01", "canal": "APP"}
```
Respuesta 400:
```json
{"request_id": "7d0c6b0e-0000-4000-8000-000000000002",
 "error": {"codigo": "ENTRADA_INVALIDA",
           "mensaje": "La solicitud no cumple el formato esperado (campos faltantes, inválidos o no permitidos)."}}
```

### Caso conflicto (escenario conflicto)
Solicitud:
```json
{"tienda_id": "T-01", "canal": "APP", "promocion_mostrada": "POL-02", "cliente_activo": true}
```
Respuesta 200:
```json
{
  "request_id": "7d0c6b0e-0000-4000-8000-000000000003",
  "resultado": "CONFLICTO",
  "regla_vigente": null,
  "version": null,
  "fuente": "registro_reglas",
  "explicacion": "Las reglas POL-01, POL-02 de la familia CAFE2 están vigentes a la vez y ninguna reemplaza a la otra en registro_reglas. Se requiere decisión humana para definir cuál prevalece; el sistema no lo decide.",
  "requiere_decision_humana": true,
  "aplica_al_cliente": null,
  "reglas_en_conflicto": ["POL-01", "POL-02"]
}
```

## Códigos de error

| HTTP | `codigo` | Cuándo |
|---|---|---|
| 400 | `ENTRADA_INVALIDA` | Campos faltantes, inválidos o no permitidos |
| 401 | `NO_AUTORIZADO` | `X-API-Key` ausente o incorrecta |
| 422 | `PROMOCION_INEXISTENTE` | La promoción no está en el registro |
| 500 | `ERROR_INTERNO` | Error inesperado (sin detalles técnicos) |

Todos los errores usan el formato `{"request_id": "...", "error": {"codigo": "...", "mensaje": "..."}}`.

> Los `request_id` de los ejemplos son ilustrativos.
