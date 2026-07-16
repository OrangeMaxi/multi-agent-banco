"""
ETL Agentes Banco - Framework Multi-Agente
==========================================
Punto de entrada principal. Orquesta la ejecucion de tareas
delegadas a los agentes importados.
"""

import logging
from src.core import Orchestrator, Task
from src.agents import (
    analista_funcional,
    explorador_datos,
    ingeniero_etl,
    auditor_qa,
    especialista_bi
)

# Configurar logs
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("MultiAgentFramework")

def main():
    logger.info("========================================")
    logger.info("Iniciando ETL Agentes Banco - Framework")
    logger.info("========================================")

    # Definir las tareas
    task_funcional = Task(
        description="Analiza y define las especificaciones para validar la conexion a PostgreSQL del banco.",
        expected_output="Plan de accion detallado en bullet points.",
        agent=analista_funcional
    )

    task_explorador = Task(
        description="Verificar la conexion a la base de datos PostgreSQL usando psycopg2 ejecutando SELECT 1.",
        expected_output="Log que demuestre la conexion exitosa a PostgreSQL y el resultado de SELECT 1.",
        agent=explorador_datos
    )

    task_ingeniero = Task(
        description="Propone un pequeno script de Pandas que extraiga los datos de la base de datos.",
        expected_output="Script en Python de 5-10 lineas usando Pandas y SQLAlchemy.",
        agent=ingeniero_etl
    )

    task_qa = Task(
        description="Explica cuales serian las 3 pruebas de integridad principales para una tabla bancaria.",
        expected_output="Lista de 3 pruebas QA explicadas brevemente.",
        agent=auditor_qa
    )

    task_bi = Task(
        description="Resumir el trabajo de los agentes anteriores en un parrafo ejecutivo.",
        expected_output="Parrafo resumen para el gerente de datos.",
        agent=especialista_bi
    )

    # Configurar el orquestador
    orchestrator = Orchestrator(name="Prueba E2E del Framework")
    orchestrator.tasks.extend([
        task_funcional,
        task_explorador,
        task_ingeniero,
        task_qa,
        task_bi
    ])

    # Ejecutar
    completed_tasks = orchestrator.kickoff()

    # Mostrar reporte final
    print("\n" + "="*50)
    print("REPORTE FINAL DE LOS AGENTES (CON IA REAL)")
    print("="*50)
    for task in completed_tasks:
        print(f"\n[{task.agent.name} - {task.agent.role}]")
        print(task.output)
        print("-" * 50)


if __name__ == "__main__":
    main()
