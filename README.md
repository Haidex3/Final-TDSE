# Café Origen — Prototipo del medidor de consistencia de promociones

## Descripción

**Café Origen** es un prototipo de una API local para evaluar la consistencia de las promociones mostradas a los clientes frente a las reglas de promoción vigentes.

El sistema recibe una promoción mostrada, identifica la regla correspondiente para la tienda y el canal de la transacción y determina uno de los siguientes estados:

- `CONSISTENTE`: la promoción mostrada coincide con la regla vigente.
- `DISCREPANCIA`: existe una regla vigente, pero la promoción mostrada no coincide con ella.
- `CONFLICTO`: existen condiciones que impiden determinar de forma automática qué regla debe prevalecer.
- `SIN_REGLA_VIGENTE`: no existe una regla aplicable para la transacción.

En los casos de **conflicto** o **ausencia de una regla vigente**, el sistema no toma una decisión automática y deja el caso pendiente de decisión humana.

## Arquitectura del prototipo

El prototipo está implementado como una API REST desarrollada en Python utilizando FastAPI. Las reglas de negocio se cargan desde archivos JSON, lo que permite representar diferentes escenarios sin depender de una base de datos.

La API expone el endpoint:

```text
POST /v1/consistencia/evaluar
```

La solicitud contiene información como:

- Identificador de la tienda.
- Canal de origen.
- Promoción mostrada al cliente.
- Estado del cliente, cuando aplica.

La respuesta contiene el resultado de la evaluación y la información necesaria para interpretar la decisión.

La ejecución local utiliza `uvicorn` como servidor ASGI.

## Requisitos técnicos

- Python 3.10 o superior.
- Entorno virtual de Python.
- Dependencias especificadas en `requirements.txt`.

## Estructura general del proyecto

```text
.
├── app/
│   └── main.py
├── data/
│   ├── reglas_escenario_valido.json
│   ├── reglas_escenario_conflicto.json
│   └── auditoria.jsonl
├── scripts/
│   └── evaluar_muestra.py
├── tests/
├── docs/
├── requirements.txt
└── README.md
```

## Configuración

El comportamiento del prototipo puede configurarse mediante variables de entorno:

| Variable | Descripción | Valor por defecto |
|---|---|---|
| `REGLAS_PATH` | Archivo JSON que contiene las reglas utilizadas por la instancia | — |
| `AUDITORIA_PATH` | Archivo donde se registra la bitácora de evaluaciones | `data/auditoria.jsonl` |
| `API_KEY` | Clave utilizada para proteger el acceso a la API | `demo-key` |

Las reglas se mantienen en archivos independientes para facilitar la representación de escenarios diferentes durante las pruebas y la demostración.

## Ejecución

Desde la raíz del proyecto, el entorno puede ejecutarse con:

```bash
python -m venv .venv
```

En Windows:

```powershell
.venv\Scripts\Activate.ps1
```

En Linux/macOS:

```bash
source .venv/bin/activate
```

Las dependencias se instalan mediante:

```bash
pip install -r requirements.txt
```

Una vez instalado el entorno, la API se inicia con:

```bash
uvicorn app.main:app --port 8000
```

La documentación interactiva de FastAPI queda disponible en:

```text
http://localhost:8000/docs
```

## Escenarios de demostración

El prototipo permite ejecutar simultáneamente dos instancias utilizando conjuntos de reglas diferentes. Esto permite representar, por ejemplo, un escenario en el que existe una regla válida y otro en el que se presenta un conflicto.

### Linux / macOS

```bash
REGLAS_PATH=data/reglas_escenario_valido.json uvicorn app.main:app --port 8000
REGLAS_PATH=data/reglas_escenario_conflicto.json uvicorn app.main:app --port 8001
```

### Windows (PowerShell)

```powershell
$env:REGLAS_PATH="data/reglas_escenario_valido.json"; uvicorn app.main:app --port 8000
$env:REGLAS_PATH="data/reglas_escenario_conflicto.json"; uvicorn app.main:app --port 8001
```

De esta forma, cada puerto representa un escenario independiente de evaluación.

## Ejemplo de evaluación

Una evaluación sobre el escenario válido puede realizarse mediante:

```bash
curl -X POST http://localhost:8000/v1/consistencia/evaluar \
  -H "Content-Type: application/json" \
  -H "X-API-Key: demo-key" \
  -d '{"tienda_id":"T-01","canal":"APP","promocion_mostrada":"POL-02","cliente_activo":true}'
```

Para el escenario de conflicto:

```bash
curl -X POST http://localhost:8001/v1/consistencia/evaluar \
  -H "Content-Type: application/json" \
  -H "X-API-Key: demo-key" \
  -d '{"tienda_id":"T-01","canal":"APP","promocion_mostrada":"POL-02"}'
```

## Pruebas y validación

El proyecto cuenta con pruebas automatizadas mediante `pytest`.

La ejecución de la suite completa se realiza con:

```bash
pytest -v
```

Los resultados pueden conservarse como evidencia mediante:

```bash
pytest -v > docs/resultados_pruebas.txt
```

El archivo generado constituye la evidencia utilizada en el anexo B.

Adicionalmente, el proyecto incluye un análisis sobre una muestra de 12 transacciones:

```bash
python scripts/evaluar_muestra.py
```

Este análisis permite observar el comportamiento del medidor sobre los registros de muestra y contrastar los resultados obtenidos en los diferentes escenarios.

## Bitácora de auditoría

Las evaluaciones realizadas por la API pueden registrarse en formato JSON Lines (`.jsonl`). La ruta de esta bitácora se controla mediante `AUDITORIA_PATH`.

El registro permite conservar evidencia de las evaluaciones realizadas sin incorporar datos personales innecesarios.

El campo `cliente_activo` se utiliza únicamente durante la evaluación en memoria y no se almacena en la bitácora.

## Límites del prototipo

El sistema constituye un prototipo funcional y no pretende representar una implementación productiva completa.

Entre sus principales límites se encuentran:

- No utiliza una base de datos; las reglas se almacenan en archivos JSON.
- No almacena datos personales.
- `cliente_activo` se utiliza únicamente en memoria y no se registra en la bitácora.
- Ante un conflicto, el sistema no determina qué regla debe prevalecer.
- Cuando no existe una regla vigente, el sistema tampoco toma una decisión automática.
- No implementa mecanismos de idempotencia.
- No implementa contingencia sin conexión; estos aspectos forman parte del diseño planteado para una evolución posterior de la solución.
- La `API_KEY` utilizada corresponde a una protección básica para el entorno de demostración y no constituye un mecanismo de seguridad adecuado para producción.
- La muestra de 12 transacciones utilizada para el análisis es únicamente una muestra de validación del prototipo y no representa una tasa de comportamiento de toda la empresa.

## Uso de inteligencia artificial durante el desarrollo

Durante el desarrollo del prototipo se utilizó un agente de programación basado en **Claude** para generar parte del código a partir de una especificación escrita previamente.

El código generado fue posteriormente revisado dentro del proceso de desarrollo, verificando su comportamiento mediante las pruebas automatizadas y la ejecución de los escenarios definidos para el prototipo.

La utilización de IA se limitó al apoyo en la implementación y no sustituye la definición de los requisitos, las decisiones de diseño ni la validación final del funcionamiento del sistema.

## Estado del prototipo

El resultado corresponde a una implementación funcional orientada a demostrar el concepto del **medidor de consistencia de promociones** y su comportamiento frente a escenarios consistentes, discrepantes, conflictivos y sin regla vigente.

El prototipo sirve como base técnica para evaluar la propuesta antes de una eventual implementación productiva, en la cual sería necesario incorporar mecanismos adicionales de persistencia, seguridad, disponibilidad, idempotencia, gestión de reglas y operación en contingencia.