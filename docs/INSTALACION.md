# 📦 Guía de Instalación

Esta guía te lleva paso a paso para tener funcionando el sistema de búsqueda laboral + CRM en tu máquina.

---

## Requisitos previos

| Requisito | Versión | Notas |
|-----------|---------|-------|
| Python | 3.10+ | Para el servidor MCP y la app de escritorio |
| `uv` | cualquier | Gestor de paquetes Python (se usa para instalar `mcp-jobspy`) |
| OpenCode | cualquier | Agente de programación con soporte MCP |
| Tkinter | incluido | Viene con Python en la mayoría de distribuciones |

---

## Paso 1: Instalar `uv`

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
```

Verifica la instalación:
```bash
uv --version
```

---

## Paso 2: Instalar el servidor MCP JobSpy

JobSpy es el servidor MCP que busca ofertas en LinkedIn, Indeed, Glassdoor, ZipRecruiter y más.

```bash
uv tool install mcp-jobspy@latest
```

Verifica que se instaló:
```bash
uv tool list | grep mcp-jobspy
```

El ejecutable quedará en `~/.local/bin/mcp-jobspy`.

---

## Paso 3: Configurar los servidores MCP en OpenCode

Crea o edita el archivo `~/.opencode/mcp.json` con el siguiente contenido:

```json
{
  "mcpServers": {
    "jobspy": {
      "command": "/home/alejandro/.local/bin/mcp-jobspy",
      "args": [],
      "env": {},
      "description": "JobSpy MCP server: busca ofertas en LinkedIn, Indeed, Glassdoor, ZipRecruiter y más"
    },
    "crm": {
      "command": "python3",
      "args": ["/home/alejandro/.opencode/crm/crm_mcp_server.py"],
      "env": {},
      "description": "Mini CRM local para gestionar vacantes de empleo (SQLite)"
    }
  }
}
```

> **Nota**: Ajusta las rutas si tu usuario o directorio de instalación difieren.

Reinicia OpenCode para que cargue los nuevos servidores MCP.

---

## Paso 4: Instalar las skills de OpenCode

Copia las carpetas de skills en `~/.opencode/skills/`:

```
~/.opencode/skills/
├── busqueda-laboral/
│   └── SKILL.md
└── crm-laboral/
    └── SKILL.md
```

OpenCode las detectará automáticamente. No es necesario reiniciar (a veces ayuda reiniciar el chat).

---

## Paso 5: Lanzar la app de escritorio

La app de escritorio está en `~/.opencode/crm/crm_app.py`. Puedes lanzarla de tres formas:

### Opción A: Script de lanzamiento
```bash
/home/alejandro/.opencode/crm/launch_crm.sh
```

### Opción B: Directo con Python
```bash
python3 /home/alejandro/.opencode/crm/crm_app.py
```

### Opción C: Desde el menú de aplicaciones

Se instala automáticamente un archivo `.desktop` en `~/.local/share/applications/crm-laboral.desktop`. Busca **"CRM Laboral"** en el menú de aplicaciones de tu entorno de escritorio.

---

## Paso 6: Verificar que todo funciona

1. Abre OpenCode.
2. Escribe: *"Usa la skill busqueda-laboral para buscar ofertas de Python en remoto"*.
3. Deberías ver que OpenCode invoca el servidor MCP `jobspy`.
4. Guarda una vacante en el CRM cuando te lo pida.
5. Abre la app de escritorio "CRM Laboral" y verifica que la vacante aparezca allí.

---

## Desinstalación

Para eliminar completamente el sistema:

```bash
# Remover skill
rm -rf ~/.opencode/skills/busqueda-laboral ~/.opencode/skills/crm-laboral

# Remover MCP
rm ~/.opencode/mcp.json

# Remover CRM
rm -rf ~/.opencode/crm/

# Remover mcp-jobspy
uv tool uninstall mcp-jobspy

# Remover desktop entry
rm ~/.local/share/applications/crm-laboral.desktop
```

---

## Solución de problemas

| Problema | Solución |
|----------|----------|
| `mcp-jobspy` no encontrado | Ejecuta `uv tool install mcp-jobspy@latest` y verifica `~/.local/bin` en tu PATH |
| OpenCode no ve el servidor MCP | Reinicia OpenCode y revisa `~/.opencode/mcp.json` |
| La app de escritorio no abre | Verifica que Tkinter esté instalado: `python3 -c "import tkinter"` |
| Error de base de datos bloqueada | Cierra la app de escritorio antes de usar el MCP, o viceversa (SQLite permite un escritor a la vez) |
| Las búsquedas fallan | Algunos portales bloquean scraping repetido. Espera unos minutos o usa un proxy |
