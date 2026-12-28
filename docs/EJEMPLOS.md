# 💡 Ejemplos de uso

Ejemplos prácticos de cómo usar el sistema de búsqueda laboral y el CRM con OpenCode.

---

## Ejemplo 1: Búsqueda completa y guardado

**Objetivo**: Encontrar ofertas de backend Python en Madrid y guardar las interesantes.

```
Usuario: "Usa la skill busqueda-laboral para buscar ofertas de 'backend Python' en Madrid, remoto o híbrido, publicadas en los últimos 2 días."

Agente: → invoca search_jobs del MCP jobspy
        → filtra por tecnologías (Python, Django, FastAPI, PostgreSQL)
        → presenta tabla:

        | # | Título | Empresa | Ubicación | Modalidad | URL |
        | 1 | Backend Python | TechCorp | Madrid | Remoto | https://... |
        | 2 | Ingeniero Backend | StartupX | Híbrido | https://... |

Agente: "¿Quieres guardar alguna de estas en el CRM?"

Usuario: "Guarda la primera, me interesa mucho."

Agente: → invoca crm_add_vacante({
            "titulo": "Backend Python",
            "empresa": "TechCorp",
            "url": "https://...",
            "portal": "Indeed",
            "ubicacion": "Madrid",
            "estado": "pendiente"
          })
        → "Vacante guardada con ID 1 en el CRM."
```

---

## Ejemplo 2: Seguimiento de estado

**Objetivo**: Ver en qué estado están mis candidaturas y avanzarlas.

```
Usuario: "Usa la skill crm-laboral para listar todas mis vacantes pendientes."

Agente: → invoca crm_list_vacantes({"estado": "pendiente"})
        → muestra tabla con id, título, empresa, estado, fecha.

Usuario: "He aplicado a la vacante 2. Marcarla como aplicado."

Agente: → invoca crm_update_estado({"id": 2, "estado": "aplicado"})
        → "Estado actualizado a 'aplicado'."

Usuario: "La vacante 5 me rechazó."

Agente: → invoca crm_update_estado({"id": 5, "estado": "rechazado"})
        → "Estado actualizado a 'rechazado'."
```

---

## Ejemplo 3: Buscar en mi CRM

**Objetivo**: Encontrar una vacante que guardé hace tiempo.

```
Usuario: "Busca en mi CRM vacantes que tengan 'React' en el título o empresa."

Agente: → invoca crm_buscar_vacantes({"q": "React"})
        → muestra las coincidencias.

Usuario: "Dame el detalle completo de la vacante 3."

Agente: → invoca crm_get_vacante({"id": 3})
        → muestra todo: título, empresa, URL, tecnologías, notas, fecha.
```

---

## Ejemplo 4: Uso de la app de escritorio

**Objetivo**: Gestionar vacantes sin abrir OpenCode.

1. Ejecutar: `/home/alejandro/.opencode/crm/launch_crm.sh`
2. Se abre la ventana "CRM Laboral — Gestión de Vacantes".
3. Ver la tabla con todas las vacantes guardadas (vienen de OpenCode y de la app).
4. Hacer clic en "Agregar vacante" → rellenar formulario → el **Link para aplicar es obligatorio**.
5. Doble clic en una fila → ver detalle completo con notas y tecnologías.
6. Seleccionar una fila → "Editar estado" → cambiar a `aplicado`, `rechazado`, etc.
7. Seleccionar una fila → "Abrir URL" → se abre el navegador con la oferta original.

---

## Ejemplo 5: Flujo completo de un día de búsqueda

```
09:00 — Usuario: "Busca ofertas de DevOps en remoto, últimas 24 horas"
       → Agente busca con JobSpy → muestra 15 resultados
       → Usuario guarda 3 que le interesan (IDs 10, 11, 12)

10:30 — Usuario abre la app de escritorio "CRM Laboral"
       → Ve las 3 vacantes nuevas + las que ya tenía guardadas
       → Cambia la ID 10 a "aplicando" (ya envió el CV)
       → Cambia la ID 11 a "interesado" (revisando descripción)

14:00 — Usuario: "¿Qué vacantes tengo en estado 'aplicando'?"
       → Agente usa crm-laboral → muestra la ID 10

16:00 — Usuario recibe rechazo de la ID 10
       → Usuario: "La vacante 10 me rechazó"
       → Agente: crm_update_estado({"id": 10, "estado": "rechazado"})

18:00 — Usuario cierra el día con el CRM actualizado
```

---

## Ejemplo 6: Script de prueba rápido del MCP

Para probar el servidor MCP `crm` directamente desde la terminal:

```bash
cd /home/alejandro/.opencode/crm

# Probar initialize y tools/list
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n' | python3 crm_mcp_server.py

# Probar agregar vacante
printf '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"crm_add_vacante","arguments":{"titulo":"Test","url":"https://ejemplo.com","estado":"pendiente"}}}\n' | python3 crm_mcp_server.py

# Probar listar
printf '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"crm_list_vacantes","arguments":{}}}\n' | python3 crm_mcp_server.py
```

---

## Ejemplo 7: Copia de seguridad de la base de datos

```bash
# Copia de seguridad
cp ~/.opencode/crm/vacantes.db ~/vacantes_backup_$(date +%Y%m%d).db

# Restaurar
cp ~/vacantes_backup_20261228.db ~/.opencode/crm/vacantes.db
```
