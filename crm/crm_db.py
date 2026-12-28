"""Capa de acceso a datos para el mini CRM de búsqueda laboral."""
import sqlite3
import os
import json
from datetime import datetime

DB_PATH = os.path.expanduser("~/.opencode/crm/vacantes.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def _migrar_tabla_si_es_necesario(conn):
    """Asegura que la columna url sea NOT NULL. Si la tabla ya existe con url
    nullable, la recrea preservando los datos existentes."""
    cursor = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='vacantes'"
    )
    if not cursor.fetchone():
        return  # La tabla se creará abajo con el esquema correcto

    # Verificar si url permite NULL en la tabla existente
    info = conn.execute("PRAGMA table_info(vacantes)").fetchall()
    url_info = [c for c in info if c[1] == "url"]
    if url_info and url_info[0][3] == 1:  # notnull == 1 => ya es NOT NULL, no hace falta migrar
        return

    # Recrear la tabla con url NOT NULL
    conn.execute("ALTER TABLE vacantes RENAME TO vacantes_old")
    conn.execute("""
    CREATE TABLE vacantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        empresa TEXT,
        url TEXT NOT NULL,
        portal TEXT,
        ubicacion TEXT,
        salario TEXT,
        fecha_publicacion TEXT,
        fecha_agregado TEXT DEFAULT CURRENT_TIMESTAMP,
        tecnologias TEXT,
        notas TEXT,
        estado TEXT DEFAULT 'pendiente'
    )
    """)
    conn.execute("""
    INSERT INTO vacantes (id, titulo, empresa, url, portal, ubicacion, salario,
                          fecha_publicacion, fecha_agregado, tecnologias, notas, estado)
    SELECT id, titulo, empresa, COALESCE(url, ''), portal, ubicacion, salario,
           fecha_publicacion, fecha_agregado, tecnologias, notas, estado
    FROM vacantes_old
    """)
    conn.execute("DROP TABLE vacantes_old")
    conn.commit()


def init_db():
    conn = get_conn()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS vacantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        empresa TEXT,
        url TEXT NOT NULL,
        portal TEXT,
        ubicacion TEXT,
        salario TEXT,
        fecha_publicacion TEXT,
        fecha_agregado TEXT DEFAULT CURRENT_TIMESTAMP,
        tecnologias TEXT,
        notas TEXT,
        estado TEXT DEFAULT 'pendiente'
    )
    """)
    _migrar_tabla_si_es_necesario(conn)
    conn.commit()
    conn.close()

def _validar_vacante(params):
    errores = []
    titulo = (params.get("titulo") or "").strip()
    url = (params.get("url") or "").strip()
    if not titulo:
        errores.append("El título es obligatorio.")
    if not url:
        errores.append("El link (URL) es obligatorio: sin él no se puede aplicar a la vacante.")
    return errores


def db_add_vacante(params):
    errores = _validar_vacante(params)
    if errores:
        raise ValueError(" ".join(errores))

    conn = get_conn()
    cur = conn.execute(
        """INSERT INTO vacantes
           (titulo, empresa, url, portal, ubicacion, salario, fecha_publicacion,
            tecnologias, notas, estado)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            params.get("titulo"),
            params.get("empresa"),
            params.get("url"),
            params.get("portal"),
            params.get("ubicacion"),
            params.get("salario"),
            params.get("fecha_publicacion"),
            json.dumps(params.get("tecnologias", []), ensure_ascii=False),
            params.get("notas"),
            params.get("estado", "pendiente"),
        ),
    )
    conn.commit()
    vid = cur.lastrowid
    conn.close()
    return {"id": vid, "estado": "guardado", "estado_vacante": params.get("estado", "pendiente")}

def db_list_vacantes(params):
    estado = params.get("estado")
    conn = get_conn()
    if estado:
        rows = conn.execute(
            "SELECT * FROM vacantes WHERE estado=? ORDER BY fecha_agregado DESC",
            (estado,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM vacantes ORDER BY fecha_agregado DESC"
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def db_get_vacante(params):
    vid = params.get("id")
    conn = get_conn()
    row = conn.execute("SELECT * FROM vacantes WHERE id=?", (vid,)).fetchone()
    conn.close()
    return dict(row) if row else None

def db_update_estado(params):
    vid = params.get("id")
    estado = params.get("estado")
    conn = get_conn()
    cur = conn.execute(
        "UPDATE vacantes SET estado=? WHERE id=?", (estado, vid)
    )
    conn.commit()
    cambios = cur.rowcount
    conn.close()
    return {"id": vid, "estado": estado, "actualizado": cambios > 0}

def db_buscar_vacantes(params):
    q = params.get("q", "")
    like = f"%{q}%"
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM vacantes WHERE titulo LIKE ? OR empresa LIKE ? ORDER BY fecha_agregado DESC",
        (like, like),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
