# 📖 Guía de Uso

Esta guía explica cómo usar el sistema de búsqueda laboral y el CRM en tu día a día.

---

## 1. Flujo de trabajo típico

```
Buscar ofertas → Revisar resultados → Guardar interesantes → Hacer seguimiento
     ↓              ↓                   ↓                    ↓
  Skill          Skill             MCP crm             App escritorio
búsqueda         búsqueda         (o app)             (estado, notas)
```

---

## 2. Buscar ofertas (skill `busqueda-laboral`)

En un chat de OpenCode, invoca la skill y describe lo que buscas:

> "Usa la skill busqueda-laboral para buscar ofertas de 'Data Engineer' en remoto, publicadas en los últimos 3 días."

La skill:
1. Pregunta tu perfil si no lo conoce (rol, tecnologías, ubicación, contrato).
2. Llama al servidor MCP `jobspy` para buscar en LinkedIn, Indeed, Glassdoor, etc.
3. Filtra y presenta una tabla con: título, empresa, ubicación, modalidad, fecha, enlace y tecnologías.
4. Te pregunta si quieres guardar alguna vacante en el CRM.

### Parámetros que puedes especificar
- `search_term`: título o palabra clave (ej. "python developer")
- `location`: ubicación o "remote"
- `results_wanted`: cantidad de resultados (default 20)
- `hours_old`: antigüedad en horas (ej. 72 para últimos 3 días)
- `is_remote`: solo remotos (true/false)
- `job_type`: tipo de contrato (indefinido, autónomo, prácticas, etc.)

---

## 3. Guardar una vacante en el CRM

Cuando la skill te pregunte si quieres guardar una vacante, confirma. La skill usará `crm_add_vacante` con los siguientes campos obligatorios:

| Campo | Obligatorio | Descripción |
|-------|-------------|-------------|
| `titulo` | ✅ Sí | Título de la vacante |
| `url` | ✅ Sí | **Enlace a la oferta original (necesario para aplicar)** |
| `empresa` | No | Nombre de la empresa |
| `portal` | No | LinkedIn, Indeed, Glassdoor, etc. |
| `ubicacion` | No | Ciudad o "Remoto" |
| `salario` | No | Rango salarial |
| `fecha_publicacion` | No | Fecha de publicación |
| `tecnologias` | No | Lista de tecnologías (array) |
| `notas` | No | Notas libres |
| `estado` | No | `pendiente` (default), `interesado`, `aplicando`, `aplicado`, `rechazado`, `ignorado` |

> **Importante**: sin el campo `url`, la vacante no se guarda. El sistema está diseñado así para que nunca te quedes sin el enlace para aplicar.

---

## 4. Gestionar el CRM (skill `crm-laboral`)

Desde OpenCode, puedes hacer consultas al CRM:

> "Muestra mis vacantes pendientes"
> "Cambia la vacante 5 a estado 'aplicado'"
> "Busca vacantes de Python en mi CRM"

La skill `crm-laboral` expone estas herramientas:

| Herramienta | Parámetros | Descripción |
|-------------|------------|-------------|
| `crm_add_vacante` | `titulo`, `url`, ... | Guarda una nueva vacante |
| `crm_list_vacantes` | `estado` (opcional) | Lista vacantes, filtra por estado |
| `crm_get_vacante` | `id` | Obtiene el detalle completo de una vacante |
| `crm_update_estado` | `id`, `estado` | Cambia el estado de una vacante |
| `crm_buscar_vacantes` | `q` | Busca por texto en título o empresa |

### Estados válidos
- `pendiente` — recién guardada, sin acción
- `interesado` — quieres aplicar, aún no lo has hecho
- `aplicando` — en proceso de aplicación
- `aplicado` — ya enviaste la candidatura
- `rechazado` — la empresa rechazó la candidatura
- `ignorado` — descartaste la oferta

---

## 5. App de escritorio "CRM Laboral"

La app te permite gestionar tus vacantes sin abrir OpenCode.

### Funcionalidades

| Acción | Cómo hacerlo |
|--------|--------------|
| Ver todas las vacantes | Se muestran al abrir la app |
| Buscar vacantes | Escribe en el campo "Buscar" y presiona Enter |
| Agregar vacante | Botón "Agregar vacante" → rellena el formulario |
| Ver detalle | Doble clic en una fila de la tabla |
| Cambiar estado | Selecciona una fila → botón "Editar estado" |
| Abrir URL de la oferta | Selecciona una fila → botón "Abrir URL" |
| Eliminar vacante | Selecciona una fila → botón "Eliminar" |
| Refrescar lista | Botón "Refrescar" |

### Formulario de agregar/editar

El campo **"Link para aplicar \*"** es obligatorio. Si dejas el enlace vacío, la app no te dejará guardar la vacante.

---

## 6. Ejemplos de interacción con OpenCode

### Buscar y guardar
```
Usuario: "Busca trabajos de backend Python en Madrid, remoto, últimos 2 días"
Agente: → busca con JobSpy → muestra tabla → pregunta si guardar alguna
Usuario: "Guarda la segunda oferta, me interesa"
Agente: → invoca crm_add_vacante con url → confirma guardado
```

### Seguimiento
```
Usuario: "¿Cuántas vacantes tengo pendientes?"
Agente: → crm_list_vacantes({"estado": "pendiente"}) → muestra lista

Usuario: "Marca la vacante 3 como aplicado"
Agente: → crm_update_estado({"id": 3, "estado": "aplicado"}) → confirma

Usuario: "Busca vacantes de React en mi CRM"
Agente: → crm_buscar_vacantes({"q": "React"}) → muestra coincidencias
```

---

## 7. Dónde están los datos

Toda la información se guarda en una base de datos SQLite local:

```
~/.opencode/crm/vacantes.db
```

Es un archivo estándar de SQLite. Puedes hacer copias de seguridad, abrirlo con herramientas como DB Browser for SQLite, o consultarlo directamente con Python.

> ⚠️ **Respaldos**: es tu responsabilidad hacer copias de seguridad de este archivo si quieres conservar el historial de vacantes.

---

## 8. Limitaciones

- No hay auto-aplicación. El sistema busca y guarda; aplicar es tu decisión manual.
- Los resultados de JobSpy son datos públicos scrapeados; verifica siempre en el portal original.
- Algunas bolsas de empleo bloquean búsquedas repetidas. Si falla, espera o reduce la frecuencia.
- SQLite permite un escritor a la vez: no uses la app de escritorio y el MCP simultáneamente para escribir.
