# Gestor de Inventario y Mantenimiento TI (ITSM Ligero)

Aplicación web y API REST construida con **FastAPI**, **SQLAlchemy**, **Pydantic** y una interfaz **HTML5 + Tailwind CSS + JavaScript** para administrar equipos TI, estados operativos e historial de fallos, mantenimientos y respaldos.

## Características principales

- **Gestión de equipos (`Equipos`):** Alta, consulta, actualización parcial (`PATCH`), eliminación segura con bloqueo si existen tickets activos (`409 Conflict`) o borrado forzado en cascada (`?forzar=true`), búsqueda por texto (`q`), filtro por estado y paginación (`limit`, `offset`).
- **Gestión de tickets (`Tickets`):** Relación `1:N` vinculada a cada equipo, con tipos (`fallo`, `mantenimiento`, `respaldo`) y estados (`abierto`, `en_progreso`, `cerrado`), además de búsqueda por descripción, filtros y paginación.
- **Resumen agregado (`GET /equipos/resumen`):** Métricas calculadas directamente en base de datos (total de equipos, conteo por estado y tickets abiertos).
- **Configuración por entorno y logging rotativo:** Variables configurables desde `app/config.py` y registro en consola más archivo rotativo (`logs/app.log`).
- **Interfaz operativa ligera (`static/index.html`):** Servida directamente desde la raíz (`/`), con ficha/historial por equipo, edición rápida, filtros, paginación y alertas de estado.
- **Pruebas automatizadas con `pytest`:** Aislamiento en base de datos SQLite en memoria mediante `tests/conftest.py`.

## Arquitectura del proyecto

- `app/config.py`: Configuración mediante variables de entorno y rutas base.
- `app/database.py`: Engine, SessionLocal, Base y dependencia `get_db`.
- `app/models.py`: Modelos ORM `Equipo` y `Ticket` (relación `1:N`).
- `app/schemas.py`: Esquemas Pydantic para validación y respuestas.
- `app/main.py`: Aplicación FastAPI, CORS, logging rotativo, `/` y `/health`.
- `app/routers/equipos.py` y `app/routers/tickets.py`: Endpoints REST del dominio.
- `static/index.html`: Interfaz web SPA con Tailwind CSS y `fetch`.
- `tests/conftest.py` y `tests/test_inventario.py`: Fixtures y pruebas de integración.

## Requisitos e instalación

1. Clona el repositorio y entra al directorio:
   `git clone https://github.com/ashley-toloza/gestor-inventario-ti.git && cd gestor-inventario-ti`
2. Crea y activa un entorno virtual:
   `python -m venv .venv` y `source .venv/Scripts/activate`
3. Instala las dependencias:
   `pip install fastapi uvicorn sqlalchemy pydantic pytest httpx`

## Ejecución

Inicia el servidor con `uvicorn app.main:app --reload`:
- Interfaz web: `http://127.0.0.1:8000/`
- Swagger UI: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

## Variables de entorno opcionales

- `DATABASE_URL` (por defecto `sqlite:///./inventario_ti.db`)
- `LOG_LEVEL` (por defecto `INFO`)
- `LOG_DIR` (por defecto `./logs`), `LOG_FILE` (por defecto `app.log`), `LOG_MAX_BYTES` (`1048576`), `LOG_BACKUP_COUNT` (`3`)
- `SQL_ECHO` (por defecto `false`)

## Endpoints principales

- `GET /equipos/resumen` — Totales, estados y tickets abiertos.
- `GET /equipos/`, `POST /equipos/`, `GET /equipos/{id}`, `PATCH /equipos/{id}`, `DELETE /equipos/{id}` (acepta `?forzar=true`).
- `GET /tickets/`, `POST /tickets/`, `GET /tickets/{id}`, `PATCH /tickets/{id}`, `DELETE /tickets/{id}`.

## Pruebas automatizadas

Ejecuta `python -m pytest -v`.
