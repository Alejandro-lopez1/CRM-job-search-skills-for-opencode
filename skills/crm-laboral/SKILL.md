---
name: crm-laboral
description: >
  Gestiona el mini CRM local de vacantes de empleo: guardar, listar, obtener,
  actualizar estado y buscar vacantes almacenadas en SQLite a través del
  servidor MCP crm.
license: MIT
---

# Skill: CRM Laboral

## Propósito
Gestionar el seguimiento de vacantes de empleo guardadas localmente. Permite
almacenar ofertas encontradas con la skill `busqueda-laboral`, consultarlas,
filtrarlas por estado y actualizar su progreso (pendiente → interesado →
aplicando → aplicado → rechazado → ignorado).

## Cuando usar esta skill
- El usuario quiere ver qué vacantes ha guardado.
- Quiere filtrar vacantes por estado (ej. "muéstrame las que estoy aplicando").
- Quiere actualizar el estado de una vacante tras aplicar o recibir respuesta.
- Quiere buscar una vacante guardada por título o empresa.

## Flujo de trabajo

1. **Listar vacantes**
   - Usar `crm_list_vacantes` del servidor `crm`.
   - Opcionalmente filtrar por `estado`: `pendiente`, `interesado`, `aplicando`, `aplicado`, `rechazado`, `ignorado`.

2. **Obtener detalle de una vacante**
   - Usar `crm_get_vacante` con el `id` de la vacante.

3. **Actualizar estado**
   - Usar `crm_update_estado` con `id` y el nuevo `estado`.

4. **Buscar vacantes guardadas**
   - Usar `crm_buscar_vacantes` con el texto `q` (busca en título y empresa).

5. **Guardar una nueva vacante manualmente**
   - Usar `crm_add_vacante` con los datos de la oferta.

## Estados válidos
- `pendiente`: recién guardada, sin acción.
- `interesado`: el usuario quiere aplicar pero aún no lo ha hecho.
- `aplicando`: en proceso de aplicación.
- `aplicado`: ya se envió la candidatura.
- `rechazado`: la empresa rechazó la candidatura.
- `ignorado`: el usuario descartó la oferta.

## Herramientas MCP disponibles
- `crm_add_vacante`
- `crm_list_vacantes`
- `crm_get_vacante`
- `crm_update_estado`
- `crm_buscar_vacantes`

## Ejemplo de interacción
Usuario: "¿Qué vacantes tengo guardadas?"
Agente: → invoca `crm_list_vacantes` → presenta tabla con id, título, empresa, estado y fecha.

Usuario: "Marcar la vacante 5 como aplicado"
Agente: → invoca `crm_update_estado({"id": 5, "estado": "aplicado"})`.
