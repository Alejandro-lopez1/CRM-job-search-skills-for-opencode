# 🎯 Automatización de Búsqueda Laboral + Mini CRM

Sistema de automatización para búsqueda de empleo que integra **JobSpy MCP** (búsqueda de ofertas en múltiples portales) con un **Mini CRM local** (gestión y seguimiento de vacantes), todo conectado a **OpenCode** mediante servidores MCP y skills personalizadas.

Incluye una **app de escritorio** independiente para gestionar las vacantes guardadas sin depender de OpenCode.

---

## 📋 Características

| Característica | Descripción |
|----------------|-------------|
| 🔍 **Búsqueda multi-portal** | LinkedIn, Indeed, Glassdoor, ZipRecruiter, Bayt, Naukri, BDJobs, HelloWork, SEEK |
| 💾 **Mini CRM local** | SQLite, guarda vacantes con estado de seguimiento |
| 🖥️ **App de escritorio** | Tkinter, gestiona vacantes sin OpenCode |
| 🔗 **Link obligatorio** | Cada vacante debe tener URL para aplicar |
| 🤖 **Skills OpenCode** | `busqueda-laboral` y `crm-laboral` |
| ⚙️ **Servidores MCP** | `jobspy` y `crm` (stdio, compatibles con OpenCode) |
| 🔄 **Datos compartidos** | App y MCP usan la misma base de datos SQLite |

---

## 🗂️ Estructura del proyecto

```
.opencode/
├── README.md
├── mcp.json                      # Configuración de servidores MCP de OpenCode
├── crm/
│   ├── crm_db.py                 # Capa de acceso a datos SQLite
│   ├── crm_mcp_server.py         # Servidor MCP stdio para el CRM
│   ├── crm_app.py                # App de escritorio (Tkinter)
│   ├── launch_crm.sh             # Lanzador de la app de escritorio
│   └── vacantes.db               # Base de datos SQLite (se crea automáticamente)
├── skills/
│   ├── busqueda-laboral/
│   │   └── SKILL.md              # Skill: búsqueda y guardado de vacantes
│   └── crm-laboral/
│       └── SKILL.md              # Skill: gestión del CRM
└── docs/
    ├── INSTALACION.md            # Guía de instalación
    ├── USO.md                    # Guía de uso
    ├── ARQUITECTURA.md           # Arquitectura del sistema
    └── EJEMPLOS.md               # Ejemplos de uso
```

---

## 🚀 Instalación rápida

### Requisitos
- Python 3.10+
- `uv` (gestor de paquetes Python)
- OpenCode instalado

### 1. Instalar `uv`
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
```

### 2. Instalar el servidor MCP JobSpy
```bash
uv tool install mcp-jobspy@latest
```

### 3. Configurar OpenCode
Copiar el contenido de `mcp.json` en la configuración de MCP de OpenCode (`~/.opencode/mcp.json`):

```json
{
  "mcpServers": {
    "jobspy": {
      "command": "/home/alejandro/.local/bin/mcp-jobspy",
      "args": [],
      "env": {}
    },
    "crm": {
      "command": "python3",
      "args": ["/home/alejandro/.opencode/crm/crm_mcp_server.py"],
      "env": {}
    }
  }
}
```

### 4. Instalar las skills
Copiar las carpetas `skills/busqueda-laboral/` y `skills/crm-laboral/` en `~/.opencode/skills/`.

### 5. Lanzar la app de escritorio
```bash
/home/alejandro/.opencode/crm/launch_crm.sh
```

O desde el menú de aplicaciones (se instala automáticamente con el archivo `.desktop`).

---

## 📖 Documentación

- [Guía de instalación](docs/INSTALACION.md)
- [Guía de uso](docs/USO.md)
- [Arquitectura del sistema](docs/ARQUITECTURA.md)
- [Ejemplos de uso](docs/EJEMPLOS.md)

---

## 🔒 Seguridad

- ⚠️ **No se aplica automáticamente**: el sistema solo busca y guarda. Aplicar requiere confirmación manual.
- ⚠️ **No compartir credenciales**: no introduzcas contraseñas ni CVs sensibles en los campos del CRM.
- ⚠️ **Datos scrapeados**: JobSpy extrae datos públicos de portales de empleo. Verifica siempre en el portal original antes de aplicar.
- ⚠️ **Rate limiting**: algunas bolsas bloquean búsquedas repetidas. Usa con moderación.

---

## 📄 Licencia

MIT

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Abre un issue o pull request con mejoras, correcciones o nuevas características.

---

## 🆘 Soporte

Si encuentras problemas:
1. Verifica que `mcp-jobspy` esté instalado: `uv tool list | grep mcp-jobspy`
2. Verifica que el servidor MCP responda: ejecuta `crm_mcp_server.py` y envía un mensaje `initialize`
3. Revisa los logs de OpenCode para ver las llamadas MCP
