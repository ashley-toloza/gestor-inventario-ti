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

```text
gestor-inventario-ti/
├── app/
│   ├── __init__.py
│   ├── config.py          # Configuración mediante variables de entorno y rutas base
│   ├── database.py        # Engine, SessionLocal, Base y dependencia get_db
│   ├── models.py          # Modelos ORM: Equipo y Ticket (relación 1:N)
│   ├── schemas.py         # Esquemas Pydantic para validación y respuestas
│   ├── main.py            # Aplicación FastAPI, CORS, logging rotativo, / y /health
│   └── routers/
│       ├── __init__.py
│       ├── equipos.py     # Endpoints de equipos y /equipos/resumen
│       └── tickets.py     # Endpoints de tickets
├── static/
│   └── index.html         # Interfaz web SPA con Tailwind CSS y fetch
├── tests/
│   ├── conftest.py        # Fixtures de prueba con SQLite en memoria
│   └── test_inventario.py # Suite de pruebas de integración de la API
├── .gitignore
└── README.md
