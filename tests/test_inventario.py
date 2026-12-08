def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_crear_listar_buscar_y_paginar_equipos(client):
    payload_1 = {
        "codigo_inventario": "NB-001",
        "tipo": "Notebook",
        "marca": "Lenovo",
        "modelo": "ThinkPad T14",
        "usuario_asignado": "Ana Pérez",
        "estado": "operativo",
    }
    payload_2 = {
        "codigo_inventario": "PC-002",
        "tipo": "Desktop",
        "marca": "Dell",
        "modelo": "OptiPlex 7010",
        "usuario_asignado": None,
        "estado": "en_reparacion",
    }
    payload_3 = {
        "codigo_inventario": "NB-003",
        "tipo": "Notebook",
        "marca": "Lenovo",
        "modelo": "ThinkPad X1",
        "usuario_asignado": "Carlos Soto",
        "estado": "operativo",
    }

    r1 = client.post("/equipos/", json=payload_1)
    r2 = client.post("/equipos/", json=payload_2)
    r3 = client.post("/equipos/", json=payload_3)
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r3.status_code == 201

    # Duplicado debe devolver 409
    r_dup = client.post("/equipos/", json=payload_1)
    assert r_dup.status_code == 409

    # Filtro por estado
    r_filtrados = client.get("/equipos/", params={"estado": "en_reparacion"})
    assert r_filtrados.status_code == 200
    assert len(r_filtrados.json()) == 1
    assert r_filtrados.json()[0]["codigo_inventario"] == "PC-002"

    # Búsqueda por texto (q)
    r_busqueda = client.get("/equipos/", params={"q": "lenovo"})
    assert r_busqueda.status_code == 200
    assert len(r_busqueda.json()) == 2

    # Paginación (limit / offset)
    r_pagina = client.get("/equipos/", params={"limit": 2, "offset": 1})
    assert r_pagina.status_code == 200
    pagina = r_pagina.json()
    assert len(pagina) == 2
    assert pagina[0]["codigo_inventario"] == "PC-002"
    assert pagina[1]["codigo_inventario"] == "NB-003"


def test_resumen_equipos_y_tickets_abiertos(client):
    r_eq = client.post(
        "/equipos/",
        json={
            "codigo_inventario": "SRV-001",
            "tipo": "Servidor",
            "marca": "HP",
            "modelo": "ProLiant",
            "estado": "operativo",
        },
    )
    equipo_id = r_eq.json()["id"]

    client.post(
        "/tickets/",
        json={
            "equipo_id": equipo_id,
            "tipo_registro": "fallo",
            "descripcion": "Fallo en fuente redundante",
            "estado": "abierto",
        },
    )
    client.post(
        "/tickets/",
        json={
            "equipo_id": equipo_id,
            "tipo_registro": "respaldo",
            "descripcion": "Respaldo nocturno completado",
            "estado": "cerrado",
        },
    )

    resumen = client.get("/equipos/resumen")
    assert resumen.status_code == 200
    data = resumen.json()
    assert data["total_equipos"] == 1
    assert data["por_estado"]["operativo"] == 1
    assert data["tickets_abiertos"] == 1


def test_equipo_no_encontrado_devuelve_404(client):
    response = client.get("/equipos/9999")
    assert response.status_code == 404


def test_crear_buscar_y_filtrar_tickets_por_equipo(client):
    equipo_resp = client.post(
        "/equipos/",
        json={
            "codigo_inventario": "SRV-010",
            "tipo": "Servidor",
            "marca": "HP",
            "modelo": "ProLiant DL380",
            "estado": "operativo",
        },
    )
    assert equipo_resp.status_code == 201
    equipo_id = equipo_resp.json()["id"]

    # Ticket para equipo inexistente debe dar 404
    ticket_invalido = client.post(
        "/tickets/",
        json={
            "equipo_id": 9999,
            "tipo_registro": "fallo",
            "descripcion": "Disco no responde en arreglo RAID",
            "estado": "abierto",
        },
    )
    assert ticket_invalido.status_code == 404

    t1 = client.post(
        "/tickets/",
        json={
            "equipo_id": equipo_id,
            "tipo_registro": "respaldo",
            "descripcion": "Respaldo completo de volúmenes críticos",
            "estado": "cerrado",
        },
    )
    t2 = client.post(
        "/tickets/",
        json={
            "equipo_id": equipo_id,
            "tipo_registro": "mantenimiento",
            "descripcion": "Limpieza interna y revisión de ventiladores",
            "estado": "abierto",
        },
    )
    assert t1.status_code == 201
    assert t2.status_code == 201

    filtrados = client.get(
        "/tickets/",
        params={"equipo_id": equipo_id, "estado": "abierto", "q": "ventiladores"},
    )
    assert filtrados.status_code == 200
    items = filtrados.json()
    assert len(items) == 1
    assert items[0]["tipo_registro"] == "mantenimiento"


def test_actualizar_y_eliminar_equipo_con_regla_de_tickets_activos(client):
    creado = client.post(
        "/equipos/",
        json={
            "codigo_inventario": "MON-005",
            "tipo": "Monitor",
            "marca": "LG",
            "modelo": "27UL500",
            "estado": "operativo",
        },
    )
    equipo_id = creado.json()["id"]

    actualizado = client.patch(
        f"/equipos/{equipo_id}",
        json={"estado": "dado_de_baja", "usuario_asignado": "Bodega TI"},
    )
    assert actualizado.status_code == 200
    assert actualizado.json()["estado"] == "dado_de_baja"
    assert actualizado.json()["usuario_asignado"] == "Bodega TI"

    # Crear ticket abierto bloquea eliminación sin forzar=true
    client.post(
        "/tickets/",
        json={
            "equipo_id": equipo_id,
            "tipo_registro": "fallo",
            "descripcion": "Pixel muerto en esquina superior",
            "estado": "abierto",
        },
    )
    bloqueado = client.delete(f"/equipos/{equipo_id}")
    assert bloqueado.status_code == 409

    # Eliminación forzada sí permite borrar en cascada
    eliminado = client.delete(f"/equipos/{equipo_id}", params={"forzar": True})
    assert eliminado.status_code == 204

    tras_borrar = client.get(f"/equipos/{equipo_id}")
    assert tras_borrar.status_code == 404