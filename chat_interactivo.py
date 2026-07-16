"""
Chat interactivo con los Agentes
================================
Este script te permite "hablar" directamente con cualquiera de los agentes.
"""

import sys
from src.core import Task
from src.agents import (
    analista_funcional,
    explorador_datos,
    ingeniero_etl,
    auditor_qa,
    especialista_bi
)

# Diccionario para seleccionar rapidamente al agente
directorio_agentes = {
    "1": analista_funcional,
    "2": explorador_datos,
    "3": ingeniero_etl,
    "4": auditor_qa,
    "5": especialista_bi
}

def main():
    print("=" * 50)
    print("🤖 CHAT INTERACTIVO MULTI-AGENTE")
    print("=" * 50)
    
    while True:
        print("\n¿Con quién te gustaría hablar?")
        print("1. Analista Funcional (Define reglas y contratos)")
        print("2. Explorador de Datos (Se conecta a PostgreSQL y perfila datos)")
        print("3. Ingeniero ETL (Escribe código de limpieza y carga)")
        print("4. Auditor QA (Crea validaciones de calidad de datos)")
        print("5. Especialista BI (Diseña métricas y dashboards)")
        print("0. Salir")
        
        opcion = input("\nElige una opción (0-5): ")
        
        if opcion == "0":
            print("Saliendo del chat...")
            break
            
        agente_seleccionado = directorio_agentes.get(opcion)
        
        if not agente_seleccionado:
            print("❌ Opción inválida. Intenta de nuevo.")
            continue
            
        print(f"\n--- Conectado con: {agente_seleccionado.name} ({agente_seleccionado.role}) ---")
        mensaje = input("Vos: ")
        
        # Envolvemos tu mensaje en una tarea para el agente
        tarea_chat = Task(
            description=mensaje,
            expected_output="Respuesta directa al usuario basándote en tu rol.",
            agent=agente_seleccionado
        )
        
        print(f"\n[{agente_seleccionado.name} pensando...]")
        # Ejecutamos la tarea individualmente
        respuesta = tarea_chat.run()
        
        print("\n" + "=" * 50)
        print(f"{agente_seleccionado.name}:")
        print(respuesta)
        print("=" * 50)

if __name__ == "__main__":
    main()
