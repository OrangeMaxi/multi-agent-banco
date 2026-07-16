# Original User Request

## Initial Request — 2026-07-16T13:53:38Z

# Teamwork Project Prompt — Draft

> Status: Launched
> Goal: Craft prompt → get user approval → delegate to teamwork_preview

Construir la estructura base (boilerplate) de un framework multi-agente en Python. El equipo debe elegir la herramienta óptima (por ej. CrewAI o LangGraph) y diseñar la arquitectura para el proyecto "etl-agentes-banco".

Working directory: `C:/Users/Dicsys/.gemini/antigravity/scratch/etl-agentes-banco/multi-agent-framework`
Integrity mode: development

## Requirements

### R1. Scaffold del Framework Multi-Agente
El equipo debe evaluar y elegir un framework multi-agente en Python (CrewAI, LangGraph, etc.) e instalarlo. Deben crear un script `main.py` que sirva como punto de entrada de la orquestación.

### R2. Definición de Roles
El framework debe definir explícitamente a los siguientes agentes:
- Analista Funcional
- Explorador de Datos
- Ingeniero ETL
- Auditor QA
- Especialista BI

### R3. Alcance Limitado (Solo Boilerplate)
NO implementen la lógica real del ETL. La estructura debe quedar vacía/preparada para que el usuario agregue el código en el futuro. Las tareas asignadas a los agentes en este boilerplate deben ser simples pruebas de concepto (dummy tasks).

### R4. Prueba de Ejecución a Base de Datos
Para verificar que el framework funciona, uno de los agentes debe tener asignada una tarea de prueba ("dummy") que consista en conectarse a la base de datos PostgreSQL local y ejecutar un simple `SELECT 1` o una validación básica de conexión.

## Acceptance Criteria

### Verificación Programática
- [ ] El script `main.py` importa correctamente el framework elegido.
- [ ] El script instancia al menos a los 5 agentes requeridos.
- [ ] Ejecutar `python main.py` (o el equivalente) finaliza con código de salida `0` (sin errores).
- [ ] En los logs de ejecución del framework se demuestra que la tarea de prueba de conexión a PostgreSQL se ejecutó exitosamente.

---
*Next: when approved → delegate via invoke_subagent (see Delegation Protocol)*
