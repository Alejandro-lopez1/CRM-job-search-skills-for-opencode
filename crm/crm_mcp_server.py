#!/usr/bin/env python3
"""Servidor MCP stdio para el mini CRM de búsqueda laboral.

Expone herramientas para guardar, listar, obtener, actualizar y buscar
vacantes de empleo en una base de datos SQLite local.
"""
import sys
import json
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crm_db import (
    init_db,
    db_add_vacante,
    db_list_vacantes,
    db_get_vacante,
    db_update_estado,
    db_buscar_vacantes,
)

DB_PATH_NONE = None  # placeholder

TOOLS = [
    {
        "name": "crm_add_vacante",
        "description": "Guarda una vacante de empleo en el CRM local.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "titulo": {"type": "string", "description": "Título de la vacante"},
                "empresa": {"type": "string", "description": "Nombre de la empresa"},
                "url": {"type": "string", "description": "Enlace a la oferta original (obligatorio para poder aplicar)"},
                "portal": {"type": "string", "description": "Portal donde se encontró (LinkedIn, Indeed, etc.)"},
                "ubicacion": {"type": "string", "description": "Ubicación o remoto"},
                "salario": {"type": "string", "description": "Rango salarial si se conoce"},
                "fecha_publicacion": {"type": "string", "description": "Fecha de publicación de la oferta"},
                "tecnologias": {"type": "array", "items": {"type": "string"}, "description": "Tecnologías clave detectadas"},
                "notas": {"type": "string", "description": "Notas libres del usuario"},
                "estado": {"type": "string", "description": "pendiente, interesado, aplicando, aplicado, rechazado, ignorado", "default": "pendiente"},
            },
            "required": ["titulo", "url"],
        },
    },
    {
        "name": "crm_list_vacantes",
        "description": "Lista vacantes guardadas en el CRM, opcionalmente filtradas por estado.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "estado": {"type": "string", "description": "Filtrar por estado: pendiente, interesado, aplicando, aplicado, rechazado, ignorado"},
            },
        },
    },
    {
        "name": "crm_get_vacante",
        "description": "Obtiene el detalle completo de una vacante por su ID.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "description": "ID de la vacante"},
            },
            "required": ["id"],
        },
    },
    {
        "name": "crm_update_estado",
        "description": "Actualiza el estado de una vacante existente.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "description": "ID de la vacante"},
                "estado": {"type": "string", "description": "Nuevo estado: pendiente, interesado, aplicando, aplicado, rechazado, ignorado"},
            },
            "required": ["id", "estado"],
        },
    },
    {
        "name": "crm_buscar_vacantes",
        "description": "Busca vacantes guardadas por texto en título o empresa.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "q": {"type": "string", "description": "Texto a buscar"},
            },
        },
    },
]


def _respuesta_ok(rid, resultado):
    return {
        "jsonrpc": "2.0",
        "id": rid,
        "result": {"content": [{"type": "text", "text": json.dumps(resultado, ensure_ascii=False)}]},
    }


def _respuesta_error(rid, codigo, mensaje):
    return {
        "jsonrpc": "2.0",
        "id": rid,
        "error": {"code": codigo, "message": mensaje},
    }


def handle_request(req):
    method = req.get("method")
    rid = req.get("id")
    params = req.get("params", {})

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": rid,
            "result": {
                "protocolVersion": "2025-12-11",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "crm-laboral", "version": "1.0.0"},
            },
        }

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}

    if method == "tools/call":
        nombre = params.get("name")
        argumentos = params.get("arguments", {})
        try:
            if nombre == "crm_add_vacante":
                resultado = db_add_vacante(argumentos)
            elif nombre == "crm_list_vacantes":
                resultado = db_list_vacantes(argumentos)
            elif nombre == "crm_get_vacante":
                resultado = db_get_vacante(argumentos)
            elif nombre == "crm_update_estado":
                resultado = db_update_estado(argumentos)
            elif nombre == "crm_buscar_vacantes":
                resultado = db_buscar_vacantes(argumentos)
            else:
                raise ValueError(f"Herramienta desconocida: {nombre}")
            return _respuesta_ok(rid, resultado)
        except Exception as exc:  # noqa: BLE001
            return _respuesta_error(rid, -32603, str(exc))

    # Notificaciones u otros métodos sin respuesta requerida
    return None


def main():
    init_db()
    while True:
        linea = sys.stdin.readline()
        if not linea:
            break
        linea = linea.strip()
        if not linea:
            continue
        try:
            req = json.loads(linea)
        except json.JSONDecodeError:
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
