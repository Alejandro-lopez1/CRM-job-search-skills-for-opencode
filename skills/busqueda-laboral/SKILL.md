---
name: busqueda-laboral
description: >
  Busca y filtra ofertas de empleo mediante el servidor MCP JobSpy y las
  guarda en el mini CRM local (servidor MCP crm). Úsala cuando el usuario
  quiera encontrar trabajos que se ajusten a su perfil, aplicar filtros
  (tecnología, ubicación, remoto, contrato) y organizar los resultados para
  decidir a cuáles aplicar.
license: MIT
---

# Skill: Búsqueda Laboral (JobSpy MCP + CRM)

## Propósito
Actuar como asistente de búsqueda de empleo: consultar ofertas en múltiples
portales (LinkedIn, Indeed, Glassdoor, ZipRecruiter, Bayt, Naukri, BDJobs,
HelloWork, SEEK) a través del servidor MCP `jobspy`, aplicar filtros
relevantes, presentar resultados estructurados y **guardar las vacantes
interesantes en el CRM local** (`crm`) para hacer seguimiento.

## Cuando usar esta skill
- El usuario pide buscar ofertas de trabajo.
- Quiere filtrar por tecnología, ubicación, modalidad (remoto/híbrido/presencial) o tipo de contrato.
- Necesita comparar varias ofertas, organizarlas y guardarlas para aplicar después.

## Flujo de trabajo

1. **Entender el perfil del usuario**
   - Título/rol buscado (ej. "Ingeniero de Software", "Data Analyst").
   - Tecnologías clave (ej. Python, React, AWS, Go).
   - Ubicación deseada o "remoto".
   - Tipo de contrato (indefinido, autónomo, prácticas, etc.).
   - Salario mínimo (opcional).

2. **Ejecutar la búsqueda con el MCP JobSpy**
   - Usar la herramienta `search_jobs` del servidor `jobspy` con parámetros como `search_term`, `location`, `results_wanted`, `hours_old`, `is_remote`, `job_type`, etc.
   - Ejemplo conceptual:
     ```
     search_term: "python developer"
     location: "Madrid, España" o "remote"
     results_wanted: 20
     hours_old: 72
     ```

3. **Filtrar y presentar resultados**
   - Mantener ofertas publicadas en las últimas 24-72 h.
   - Priorizar las que mencionen las tecnologías del perfil.
   - Presentar tabla con: título, empresa, ubicación, modalidad, fecha, enlace y tecnologías detectadas.

4. **Guardar vacantes en el CRM (si el usuario lo confirma)**
   - Para cada vacante que el usuario quiera guardar, usar la herramienta `crm_add_vacante` del servidor `crm` con los campos: `titulo`, `empresa`, `url`, `portal`, `ubicacion`, `salario`, `fecha_publicacion`, `tecnologias` (array), `notas`, `estado` (default `pendiente`).
   - **Importante:** el campo `url` es **obligatorio**. Sin el enlace a la oferta original no se puede guardar la vacante (no sirve de nada tener la vacante si no puedes acceder a ella para aplicar).
   - Ejemplo:
     ```
     crm_add_vacante({
       "titulo": "Ingeniero Backend Python",
       "empresa": "TechCorp",
       "url": "https://ejemplo.com/oferta/123",
       "portal": "Indeed",
       "ubicacion": "Remoto",
       "salario": "45000-55000 EUR",
       "tecnologias": ["Python", "Django", "PostgreSQL"],
       "estado": "pendiente"
     })
     ```

5. **Detalle de una oferta (opcional)**
   - Usar `get_job_details` de JobSpy para obtener la descripción completa.

## Herramientas MCP disponibles
- `jobspy`: `search_jobs`, `get_job_details`.
- `crm`: `crm_add_vacante`, `crm_list_vacantes`, `crm_get_vacante`, `crm_update_estado`, `crm_buscar_vacantes`.

## Reglas de seguridad
- No aplicar automáticamente a ofertas sin confirmación explícita del usuario.
- No compartir credenciales ni CVs sensibles con servidores remotos de terceros.
- Los resultados de JobSpy son datos públicos scrapeados; verificar siempre en el portal original antes de aplicar.
- Algunas bolsas bloquean búsquedas repetidas; si falla, considerar usar un proxy o reducir la frecuencia.

## Ejemplo de interacción
Usuario: "Busca trabajos de backend Python en Madrid, remoto, últimos 3 días"
Agente: → invoca `search_jobs` del MCP `jobspy` → filtra → presenta tabla → pregunta si quiere guardar alguna en el CRM → si sí, invoca `crm_add_vacante` del MCP `crm`.
