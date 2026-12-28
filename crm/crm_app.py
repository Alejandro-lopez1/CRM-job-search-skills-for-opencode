#!/usr/bin/env python3
"""CRM Laboral — App de escritorio para gestionar vacantes de empleo.

Interfaz gráfica con Tkinter que lee y escribe directamente en la misma
base de datos SQLite que usa el servidor MCP (`vacantes.db`), por lo que
los datos se comparten entre OpenCode y esta app.
"""
import os
import sys
import sqlite3
import json
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

DB_PATH = os.path.expanduser("~/.opencode/crm/vacantes.db")

ESTADOS = ["pendiente", "interesado", "aplicando", "aplicado", "rechazado", "ignorado"]

COLUMNAS = ("id", "titulo", "empresa", "portal", "ubicacion", "estado", "fecha_agregado")
ANCHOS = {"id": 40, "titulo": 220, "empresa": 150, "portal": 90, "ubicacion": 120, "estado": 100, "fecha_agregado": 150}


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
        return

    info = conn.execute("PRAGMA table_info(vacantes)").fetchall()
    url_info = [c for c in info if c[1] == "url"]
    if url_info and url_info[0][3] == 1:
        return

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


def fetch_vacantes(q=""):
    conn = get_conn()
    if q:
        like = f"%{q}%"
        rows = conn.execute(
            "SELECT * FROM vacantes WHERE titulo LIKE ? OR empresa LIKE ? ORDER BY fecha_agregado DESC",
            (like, like),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM vacantes ORDER BY fecha_agregado DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def _validar_vacante_app(data):
    errores = []
    titulo = (data.get("titulo") or "").strip()
    url = (data.get("url") or "").strip()
    if not titulo:
        errores.append("El título es obligatorio.")
    if not url:
        errores.append("El link (URL) es obligatorio: sin él no se puede aplicar a la vacante.")
    return errores


def add_vacante(data):
    errores = _validar_vacante_app(data)
    if errores:
        raise ValueError(" ".join(errores))

    conn = get_conn()
    cur = conn.execute(
        """INSERT INTO vacantes
           (titulo, empresa, url, portal, ubicacion, salario, fecha_publicacion,
            tecnologias, notas, estado)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            data.get("titulo"),
            data.get("empresa"),
            data.get("url"),
            data.get("portal"),
            data.get("ubicacion"),
            data.get("salario"),
            data.get("fecha_publicacion"),
            json.dumps(data.get("tecnologias", []), ensure_ascii=False),
            data.get("notas"),
            data.get("estado", "pendiente"),
        ),
    )
    conn.commit()
    vid = cur.lastrowid
    conn.close()
    return vid


def update_estado(vid, estado):
    conn = get_conn()
    conn.execute("UPDATE vacantes SET estado=? WHERE id=?", (estado, vid))
    conn.commit()
    conn.close()


def delete_vacante(vid):
    conn = get_conn()
    conn.execute("DELETE FROM vacantes WHERE id=?", (vid,))
    conn.commit()
    conn.close()


def get_vacante(vid):
    conn = get_conn()
    row = conn.execute("SELECT * FROM vacantes WHERE id=?", (vid,)).fetchone()
    conn.close()
    return dict(row) if row else None


class CRMLaboralApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CRM Laboral — Gestión de Vacantes")
        self.root.geometry("1100x600")
        self.root.minsize(800, 400)

        self._construir_ui()
        self._cargar_vacantes()

    # ------------------------------------------------------------------ UI
    def _construir_ui(self):
        # Barra superior: búsqueda y acciones
        top = ttk.Frame(self.root, padding=8)
        top.pack(fill=tk.X)

        ttk.Label(top, text="Buscar:").pack(side=tk.LEFT)
        self.entry_buscar = ttk.Entry(top, width=40)
        self.entry_buscar.pack(side=tk.LEFT, padx=6)
        self.entry_buscar.bind("<Return>", lambda e: self._cargar_vacantes())

        ttk.Button(top, text="Buscar", command=self._cargar_vacantes).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Limpiar", command=self._limpiar_busqueda).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Refrescar", command=self._cargar_vacantes).pack(side=tk.LEFT, padx=4)

        # Tabla
        frame_tabla = ttk.Frame(self.root, padding=(8, 0, 8, 8))
        frame_tabla.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(frame_tabla, columns=COLUMNAS, show="headings", selectmode="browse")
        for col in COLUMNAS:
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=ANCHOS[col], anchor=tk.W)

        scroll = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scroll.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<Double-1>", lambda e: self._ver_detalle())

        # Barra inferior: botones de acción
        bottom = ttk.Frame(self.root, padding=8)
        bottom.pack(fill=tk.X)

        ttk.Button(bottom, text="Agregar vacante", command=self._agregar).pack(side=tk.LEFT, padx=4)
        ttk.Button(bottom, text="Editar estado", command=self._editar_estado).pack(side=tk.LEFT, padx=4)
        ttk.Button(bottom, text="Ver detalle", command=self._ver_detalle).pack(side=tk.LEFT, padx=4)
        ttk.Button(bottom, text="Abrir URL", command=self._abrir_url).pack(side=tk.LEFT, padx=4)
        ttk.Button(bottom, text="Eliminar", command=self._eliminar).pack(side=tk.LEFT, padx=4)
        ttk.Button(bottom, text="Salir", command=self.root.quit).pack(side=tk.RIGHT, padx=4)

        # Etiqueta de estado
        self.lbl_status = ttk.Label(self.root, text="", padding=(8, 2), anchor=tk.W)
        self.lbl_status.pack(fill=tk.X, side=tk.BOTTOM)

    # ---------------------------------------------------------------- Acciones
    def _limpiar_busqueda(self):
        self.entry_buscar.delete(0, tk.END)
        self._cargar_vacantes()

    def _cargar_vacantes(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        q = self.entry_buscar.get().strip()
        vacantes = fetch_vacantes(q)

        for v in vacantes:
            valores = (
                v["id"],
                v["titulo"] or "",
                v["empresa"] or "",
                v["portal"] or "",
                v["ubicacion"] or "",
                v["estado"] or "pendiente",
                v["fecha_agregado"] or "",
            )
            self.tree.insert("", tk.END, iid=str(v["id"]), values=valores)

        self.lbl_status.config(text=f"{len(vacantes)} vacante(s) encontrada(s)")

    def _seleccion_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Atención", "Seleccioná una vacante de la lista.")
            return None
        return int(sel[0])

    def _agregar(self):
        datos = self._formulario_vacante()
        if datos is None:
            return
        try:
            vid = add_vacante(datos)
            self._cargar_vacantes()
            messagebox.showinfo("Éxito", f"Vacante guardada (ID {vid}).")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Error", f"No se pudo guardar: {exc}")

    def _formulario_vacante(self, vacante=None):
        """Ventana modal para agregar o editar una vacante."""
        win = tk.Toplevel(self.root)
        win.title("Nueva vacante" if vacante is None else "Editar vacante")
        win.transient(self.root)
        win.grab_set()
        win.geometry("520x560")

        campos = [
            ("titulo", "Título *", True),
            ("empresa", "Empresa", False),
            ("portal", "Portal (LinkedIn, Indeed...)", False),
            ("ubicacion", "Ubicación / Remoto", False),
            ("salario", "Salario", False),
            ("fecha_publicacion", "Fecha publicación (YYYY-MM-DD)", False),
            ("tecnologias", "Tecnologías (separadas por coma)", False),
            ("notas", "Notas", False),
            ("url", "Link para aplicar *", True),
        ]

        entries = {}
        fila = 0
        for clave, etiqueta, requerido in campos:
            ttk.Label(win, text=etiqueta).grid(row=fila, column=0, sticky=tk.W, padx=8, pady=4)
            if clave == "notas":
                ent = tk.Text(win, width=45, height=4)
                if vacante and vacante.get(clave):
                    ent.insert("1.0", vacante[clave])
            elif clave == "tecnologias":
                ent = ttk.Entry(win, width=47)
                if vacante and vacante.get(clave):
                    try:
                        tec = json.loads(vacante[clave]) if isinstance(vacante[clave], str) else vacante[clave]
                        ent.insert(0, ", ".join(tec) if isinstance(tec, list) else str(tec))
                    except Exception:
                        ent.insert(0, str(vacante[clave]))
            else:
                ent = ttk.Entry(win, width=47)
                if vacante and vacante.get(clave):
                    ent.insert(0, str(vacante[clave]))
            ent.grid(row=fila, column=1, sticky=tk.W, padx=8, pady=4)
            entries[clave] = ent
            fila += 1

        # Estado
        ttk.Label(win, text="Estado").grid(row=fila, column=0, sticky=tk.W, padx=8, pady=4)
        cb_estado = ttk.Combobox(win, values=ESTADOS, state="readonly", width=44)
        cb_estado.set(vacante["estado"] if vacante and vacante.get("estado") else "pendiente")
        cb_estado.grid(row=fila, column=1, sticky=tk.W, padx=8, pady=4)
        fila += 1

        resultado = {}

        def guardar():
            titulo = entries["titulo"].get().strip()
            url = entries["url"].get().strip()
            if not titulo:
                messagebox.showwarning("Atención", "El título es obligatorio.", parent=win)
                return
            if not url:
                messagebox.showwarning(
                    "Atención",
                    "El link para aplicar es obligatorio. Sin él no podrás acceder a la vacante.",
                    parent=win,
                )
                return
            notas = entries["notas"].get("1.0", tk.END).strip() if isinstance(entries["notas"], tk.Text) else entries["notas"].get().strip()
            tec_raw = entries["tecnologias"].get().strip()
            tecnologias = [t.strip() for t in tec_raw.split(",") if t.strip()] if tec_raw else []
            resultado.update({
                "titulo": titulo,
                "empresa": entries["empresa"].get().strip(),
                "url": entries["url"].get().strip(),
                "portal": entries["portal"].get().strip(),
                "ubicacion": entries["ubicacion"].get().strip(),
                "salario": entries["salario"].get().strip(),
                "fecha_publicacion": entries["fecha_publicacion"].get().strip(),
                "tecnologias": tecnologias,
                "notas": notas,
                "estado": cb_estado.get(),
            })
            win.destroy()

        btns = ttk.Frame(win, padding=10)
        btns.grid(row=fila, column=0, columnspan=2, pady=12)
        ttk.Button(btns, text="Guardar", command=guardar).pack(side=tk.LEFT, padx=6)
        ttk.Button(btns, text="Cancelar", command=win.destroy).pack(side=tk.LEFT, padx=6)

        win.wait_window()
        return resultado or None

    def _editar_estado(self):
        vid = self._seleccion_id()
        if vid is None:
            return
        vacante = get_vacante(vid)
        if not vacante:
            return
        nuevo = simpledialog.askstring(
            "Cambiar estado",
            f"Estado actual: {vacante['estado']}\nNuevo estado ({', '.join(ESTADOS)}):",
            parent=self.root,
        )
        if nuevo is None:
            return
        nuevo = nuevo.strip().lower()
        if nuevo not in ESTADOS:
            messagebox.showerror("Error", f"Estado inválido. Usá uno de: {', '.join(ESTADOS)}")
            return
        try:
            update_estado(vid, nuevo)
            self._cargar_vacantes()
            messagebox.showinfo("Éxito", f"Estado actualizado a '{nuevo}'.")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Error", f"No se pudo actualizar: {exc}")

    def _ver_detalle(self):
        vid = self._seleccion_id()
        if vid is None:
            return
        vacante = get_vacante(vid)
        if not vacante:
            return

        win = tk.Toplevel(self.root)
        win.title(f"Detalle vacante #{vid}")
        win.transient(self.root)
        win.grab_set()
        win.geometry("600x520")

        txt = tk.Text(win, width=70, height=22, wrap=tk.WORD)
        txt.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        lineas = [
            f"ID: {vacante['id']}",
            f"Título: {vacante['titulo']}",
            f"Empresa: {vacante['empresa'] or '—'}",
            f"Portal: {vacante['portal'] or '—'}",
            f"Ubicación: {vacante['ubicacion'] or '—'}",
            f"Salario: {vacante['salario'] or '—'}",
            f"Fecha publicación: {vacante['fecha_publicacion'] or '—'}",
            f"Fecha agregado: {vacante['fecha_agregado'] or '—'}",
            f"Estado: {vacante['estado']}",
            f"Tecnologías: {vacante['tecnologias'] or '—'}",
            f"URL: {vacante['url'] or '—'}",
            "",
            "Notas:",
            vacante["notas"] or "—",
        ]
        txt.insert("1.0", "\n".join(lineas))
        txt.configure(state=tk.DISABLED)

        btns = ttk.Frame(win, padding=8)
        btns.pack(fill=tk.X)
        ttk.Button(btns, text="Cerrar", command=win.destroy).pack(side=tk.RIGHT, padx=6)

    def _abrir_url(self):
        vid = self._seleccion_id()
        if vid is None:
            return
        vacante = get_vacante(vid)
        if not vacante or not vacante.get("url"):
            messagebox.showwarning("Atención", "Esta vacante no tiene URL.")
            return
        import webbrowser
        webbrowser.open(vacante["url"])

    def _eliminar(self):
        vid = self._seleccion_id()
        if vid is None:
            return
        vacante = get_vacante(vid)
        if not vacante:
            return
        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Eliminar la vacante '{vacante['titulo']}' (ID {vid})?",
            parent=self.root,
        )
        if not confirmar:
            return
        try:
            delete_vacante(vid)
            self._cargar_vacantes()
            messagebox.showinfo("Éxito", "Vacante eliminada.")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Error", f"No se pudo eliminar: {exc}")


def main():
    init_db()
    root = tk.Tk()
    app = CRMLaboralApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
