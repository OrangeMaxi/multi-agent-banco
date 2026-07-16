"""
Clases base del framework multi-agente.
Contiene: Tool, Agent, Task, Orchestrator.
"""

import os
import sys
import logging
from datetime import datetime
from typing import List, Any, Optional
from pydantic import BaseModel, Field
from google import genai

logger = logging.getLogger("MultiAgentFramework")


class Tool(BaseModel):
    """Clase base para todas las herramientas de los agentes."""
    name: str = Field(..., description="Nombre de la herramienta")
    description: str = Field(..., description="Descripcion de la herramienta")

    def run(self, *args, **kwargs) -> Any:
        raise NotImplementedError("Cada herramienta debe implementar el metodo run()")


class Agent(BaseModel):
    """
    Representa un agente con rol, objetivo y contexto (backstory).
    El backstory funciona como el 'system prompt' del agente.
    """
    name: str = Field(..., description="Nombre del agente")
    role: str = Field(..., description="Rol del agente")
    goal: str = Field(..., description="Objetivo principal del agente")
    backstory: str = Field(..., description="System prompt / personalidad / restricciones del agente")
    api_key_env_var: str = Field("GEMINI_API_KEY", description="Variable de entorno para la API Key de Gemini")
    tools: List[Any] = Field(default_factory=list, description="Herramientas disponibles para el agente")

    def execute_task(self, task_description: str, expected_output: str) -> str:
        logger.info(f"Agente '{self.name}' ({self.role}) ejecutando tarea: '{task_description}'")

        # Verificar si alguna herramienta aplica a esta tarea
        tool_output = None
        for tool in self.tools:
            if any(keyword in task_description.lower() for keyword in [
                "conexion", "base de datos", "postgresql", "connection", "database", "sql", "query"
            ]):
                logger.info(f"Agente '{self.name}' invocando herramienta '{tool.name}'...")
                try:
                    tool_output = tool.run()
                except Exception as e:
                    error_msg = f"Herramienta '{tool.name}' fallo: {e}"
                    logger.error(error_msg)
                    tool_output = error_msg

                if tool_output and any(word in str(tool_output).lower() for word in ["failed", "error", "failure"]):
                    logger.error(f"Herramienta '{tool.name}' reporto error: {tool_output}")
                    # No detenemos el servidor web, simplemente pasamos el error al agente
                break

        # Intentar usar el LLM (Gemini)
        final_output = None
        api_key = os.environ.get(self.api_key_env_var)
        if api_key:
            try:
                logger.info(f"Conectando Agente '{self.name}' con Google Gemini...")
                client = genai.Client(api_key=api_key)
                prompt = (
                    f"Sos {self.name}, actuando como {self.role}.\n"
                    f"Tu objetivo: {self.goal}\n"
                    f"Tu contexto: {self.backstory}\n"
                    f"Tarea a ejecutar: {task_description}\n"
                    f"Formato de salida esperado: {expected_output}\n\n"
                )
                if tool_output:
                    prompt += f"Resultado de la herramienta ejecutada:\n{tool_output}\n"
                    prompt += "Usa este resultado para formular tu respuesta final."
                else:
                    prompt += "Genera la salida de la tarea basandote en tu rol y objetivo."

                response = client.models.generate_content(
                    model='gemini-2.0-flash',
                    contents=prompt
                )
                final_output = response.text
                logger.info(f"Agente '{self.name}' completo la tarea via Gemini.")
            except Exception as e:
                logger.warning(f"Error con Gemini: {e}. Cayendo a modo simulado.")
        else:
            logger.info(f"No se encontro GEMINI_API_KEY. Agente '{self.name}' en modo simulado.")

        # Fallback: modo simulado
        if not final_output:
            if tool_output:
                final_output = (
                    f"[TOOL OUTPUT - {self.name.upper()}]\n"
                    f"Rol: {self.role}\n"
                    f"Tarea: {task_description}\n"
                    f"Resultado: {tool_output}"
                )
            else:
                final_output = (
                    f"[SIMULADO - {self.name.upper()}]\n"
                    f"Rol: {self.role}\n"
                    f"Tarea: {task_description}\n"
                    f"Resultado: MOCK - Tarea completada exitosamente."
                )

        # ====== GESTION DE CONTROL DE VERSIONES (AUDIT LOGS) ======
        try:
            now = datetime.now()
            date_str = now.strftime("%Y-%m-%d")
            time_str = now.strftime("%H%M%S")
            
            # Crear la carpeta del día si no existe
            log_dir = os.path.join("logs", date_str)
            os.makedirs(log_dir, exist_ok=True)
            
            # Nombre seguro para el archivo
            safe_name = self.name.replace(' ', '_').lower()
            filename = f"{time_str}_{safe_name}.md"
            filepath = os.path.join(log_dir, filename)
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"# Audit Log: {self.name}\n\n")
                f.write(f"**Fecha y Hora:** {now.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"**Rol:** {self.role}\n\n")
                f.write("## 1. Estado Anterior (Input)\n")
                f.write(f"**Tarea solicitada:** {task_description}\n\n")
                if tool_output:
                    f.write("## 2. Herramientas Utilizadas\n")
                    f.write("El agente invocó herramientas técnicas y obtuvo el siguiente estado previo:\n")
                    f.write(f"```\n{tool_output}\n```\n\n")
                f.write("## 3. Estado Nuevo (Output / Cambios)\n")
                f.write(f"{final_output}\n")
            logger.info(f"Audit Log guardado exitosamente en: {filepath}")
        except Exception as e:
            logger.error(f"Fallo al guardar el Audit Log: {e}")

        return final_output


class Task(BaseModel):
    """Representa una tarea asignada a un agente."""
    description: str = Field(..., description="Descripcion de la tarea")
    expected_output: str = Field(..., description="Formato/contenido esperado de la salida")
    agent: Agent = Field(..., description="Agente responsable de ejecutar esta tarea")
    output: Optional[str] = Field(None, description="Resultado de la ejecucion")

    def run(self) -> str:
        logger.info(f"Iniciando tarea: '{self.description}'")
        self.output = self.agent.execute_task(self.description, self.expected_output)
        logger.info(f"Tarea finalizada: '{self.description}'")
        return self.output


class Orchestrator(BaseModel):
    """Orquestador que ejecuta tareas en secuencia."""
    name: str = Field("Orquestador ETL", description="Nombre del orquestador")
    tasks: List[Task] = Field(default_factory=list, description="Lista de tareas a ejecutar")

    def kickoff(self) -> List[Task]:
        logger.info(f"Iniciando pipeline de orquestacion: {self.name}")
        for i, task in enumerate(self.tasks, 1):
            logger.info(f"--- Tarea {i} de {len(self.tasks)} ---")
            task.run()
        logger.info("Todas las tareas completadas exitosamente.")
        return self.tasks
