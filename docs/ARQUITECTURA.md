# 🏗️ Arquitectura del Sistema

Este documento describe la arquitectura técnica del sistema de búsqueda laboral + CRM.

---

## Diagrama de arquitectura general

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USUARIO                                     │
└──────────────────┬──────────────────────────────────────────────────┘
                   │
        ┌────────▼────────┐                          ┌───────────────┐
        │   OpenCode Chat │                          │ App Escritorio│
        │   (Skills)      │                          │   (Tkinter)   │
        └────────┬────────┘                          └───────┬───────┘
                 │ invoca MCP                               │ SQL directo
        ┌────────▼────────┐                          ┌───────▼───────┐
        │ MCP: jobspy     │                          │ SQLite        │
        │ (mcp-jobspy)    │                          │ vacantes.db   │
        │ busca ofertas   │                          │               │
        └────────┬────────┘                          └───────────────┘
                 │
        ┌────────▼────────┐
        │ MCP: crm        │
        │ (crm_mcp_server │
        │  .py)           │
        │ gestiona vacan- │
        │ tes             │
        └─────────────────┘
```

---

## Componentes

### 1. Servidor MCP `jobspy`

- **Archivo**: ejecutable instalado por `uv tool install mcp-jobspy@latest`
- **Ubicación**: `~/.local/bin/mcp-jobspy`
- **Transporte**: stdio (JSON-RPC 2.0)
- **Herramientas expuestas**:
  - `search_jobs`: busca ofertas por término, ubicación, antigüedad, remoto, etc.
  - `get_job_details`: obtiene el detalle completo de una oferta por search id
- **Portales soportados**: LinkedIn, Indeed, Glassdoor, ZipRecruiter, Bayt, Naukri, BDJobs, HelloWork, SEEK
- **Licencia**: MIT

### 2. Servidor MCP `crm`

- **Archivo**: `~/.opencode/crm/crm_mcp_server.py`
- **Transporte**: stdio (JSON-RPC 2.0)
- **Herramientas expuestas**:
  - `crm_add_vacante`: inserta una vacante (requiere `titulo` y `url`)
  - `crm_list_vacantes`: lista vacantes, filtro opcional por `estado`
  - `crm_get_vacante`: obtiene detalle por `id`
  - `crm_update_estado`: cambia el `estado` de una vacante
  - `crm_buscar_vacantes`: busca por texto en título o empresa
- **Validación**: `url` es obligatorio. Si falta, devuelve error JSON-RPC.

### 3. Capa de datos (SQLite)

- **Archivo**: `~/.opencode/crm/crm_db.py`
- **Base de datos**: `~/.opencode/crm/vacantes.db`
- **Tabla**: `vacantes`
- **Columnas**:

| Columna | Tipo | Restricción | Descripción |
|---------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Identificador único |
| `titulo` | TEXT | NOT NULL | Título de la vacante |
| `empresa` | TEXT | — | Nombre de la empresa |
| `url` | TEXT | NOT NULL | **Enlace a la oferta original** |
| `portal` | TEXT | — | Portal de empleo |
| `ubicacion` | TEXT | — | Ubicación o remoto |
| `salario` | TEXT | — | Rango salarial |
| `fecha_publicacion` | TEXT | — | Fecha de publicación |
| `fecha_agregado` | TEXT | DEFAULT CURRENT_TIMESTAMP | Fecha de inserción |
| `tecnologias` | TEXT | — | JSON array de tecnologías |
| `notas` | TEXT | — | Notas libres |
| `estado` | TEXT | DEFAULT 'pendiente' | Estado de seguimiento |

### 4. App de escritorio

- **Archivo**: `~/.opencode/crm/crm_app.py`
- **Tecnología**: Python + Tkinter (interfaz nativa)
- **Acceso a datos**: SQL directo sobre la misma `vacantes.db` que el MCP
- **Funcionalidades**: listar, buscar, agregar, editar estado, ver detalle, abrir URL, eliminar
- **Validación**: `url` obligatorio en el formulario

### 5. Skills de OpenCode

| Skill | Archivo | Propósito |
|-------|---------|-----------|
| `busqueda-laboral` | `skills/busqueda-laboral/SKILL.md` | Busca ofertas con JobSpy y guarda en el CRM |
| `crm-laboral` | `skills/crm-laboral/SKILL.md` | Gestiona el CRM (listar, estado, buscar, detalle) |

### 6. Configuración MCP

- **Archivo**: `~/.opencode/mcp.json`
- Registra los servidores `jobspy` y `crm` para que OpenCode los cargue como herramientas.

---

## Flujo de datos

1. **Usuario pide búsqueda** → OpenCode invoca skill `busqueda-laboral`
2. **Skill busca** → llama a `search_jobs` del MCP `jobspy`
3. **JobSpy scraping** → consulta portales de empleo → devuelve resultados
4. **Skill presenta** → muestra tabla al usuario
5. **Usuario confirma guardar** → skill invoca `crm_add_vacante` del MCP `crm`
6. **MCP guarda** → escribe en `vacantes.db` (requiere `url`)
7. **Usuario hace seguimiento** → usa skill `crm-laboral` o app de escritorio
8. **App y MCP comparten DB** → ambos leen/escriben en `vacantes.db`

---

## Decisiones de diseño

| Decisión | Razón |
|----------|-------|
| SQLite local | Sin dependencias de servidor, fácil respaldo, cero configuración |
| `url` obligatorio | Sin enlace no se puede aplicar; evita vacantes inútiles |
| MCP stdio | Compatible nativo con OpenCode, sin necesidad de red |
| App de escritorio separada | Permite gestionar vacantes sin abrir OpenCode |
| Skills personalizadas | Encapsulan el flujo de trabajo para reutilizar en diferentes chats |

---

## Limitaciones conocidas

- SQLite permite un solo escritor a la vez. No uses la app y el MCP para escribir simultáneamente.
- No hay sincronización en la nube. Los datos están solo en tu máquina.
- JobSpy usa scraping; algunos portales pueden bloquear búsquedas frecuentes.
