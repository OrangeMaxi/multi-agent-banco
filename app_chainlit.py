import chainlit as cl
from src.core import Task
from src.agents import (
    analista_funcional,
    explorador_datos,
    ingeniero_etl,
    auditor_qa,
    especialista_bi
)

@cl.on_chat_start
async def on_chat_start():
    await cl.Message(
        content="👋 ¡Hola! Soy el Gestor del Framework Multi-Agente.\n\n"
                "Podés pedirme tareas y yo decidiré qué agentes necesito despertar para resolverlas.\n"
                "📎 Usa el clip a la izquierda de la caja de texto si querés adjuntar archivos (CSV, TXT, JSON)."
    ).send()

def enrutador_dinamico(prompt: str):
    """
    Decide qué agentes deben trabajar basándose en el prompt.
    (Actualmente usa heurística de palabras clave para evitar los errores 429 de la API).
    """
    texto = prompt.lower()
    agentes_seleccionados = []
    
    # 1. Analista Funcional (Casi siempre necesario para entender el problema inicial)
    if any(w in texto for w in ["requerimiento", "reglas", "contrato", "analizar", "etl"]):
        agentes_seleccionados.append({
            "agent": analista_funcional,
            "desc": f"Analiza el requerimiento: '{prompt}' y define especificaciones."
        })
        
    # 2. Explorador de Datos
    if any(w in texto for w in ["tabla", "base de datos", "postgres", "conexion", "columnas", "explorar", "cuantas"]):
        agentes_seleccionados.append({
            "agent": explorador_datos,
            "desc": f"Conectate a PostgreSQL y extrae la información requerida sobre tablas/datos solicitada en: '{prompt}'."
        })
        
    # 3. Ingeniero ETL
    if any(w in texto for w in ["etl", "pipeline", "pandas", "script", "limpiar", "extraer", "transformar"]):
        agentes_seleccionados.append({
            "agent": ingeniero_etl,
            "desc": f"Crea el código de pipeline ETL para cumplir con el requerimiento: '{prompt}'."
        })
        
    # 4. Auditor QA
    if any(w in texto for w in ["qa", "calidad", "test", "prueba", "nulos", "duplicados", "integridad"]):
        agentes_seleccionados.append({
            "agent": auditor_qa,
            "desc": f"Define pruebas de calidad para los datos mencionados en: '{prompt}'."
        })
        
    # 5. Especialista BI
    if any(w in texto for w in ["bi", "dashboard", "metricas", "kpi", "reporte", "resumen", "visualizar"]):
        agentes_seleccionados.append({
            "agent": especialista_bi,
            "desc": f"Genera un resumen analítico o esquema de dashboard para: '{prompt}'."
        })
        
    # Fallback: Si no macheó ninguna palabra clave, asigna al Analista por defecto.
    if not agentes_seleccionados:
        agentes_seleccionados.append({
            "agent": analista_funcional,
            "desc": f"Responde a esta solicitud genérica desde tu rol funcional: '{prompt}'."
        })
        
    return agentes_seleccionados


@cl.on_message
async def main(message: cl.Message):
    # 1. Leer archivos adjuntos nativamente
    archivos_contexto = ""
    if message.elements:
        for elemento in message.elements:
            try:
                # Si es un archivo de texto, CSV, etc.
                with open(elemento.path, "r", encoding="utf-8") as f:
                    contenido = f.read()
                archivos_contexto += f"\n\n---\n**[Archivo Adjunto: {elemento.name}]**\n{contenido[:2000]}...\n---"
            except Exception:
                archivos_contexto += f"\n\n---\n**[Archivo Adjunto: {elemento.name}]** (Binario/Ilegible)\n---"
                
    prompt_completo = message.content + archivos_contexto
    
    # 2. Enrutar dinámicamente: ¿Quiénes deben trabajar?
    plan_de_agentes = enrutador_dinamico(prompt_completo)
    
    nombres_involucrados = [item["agent"].name for item in plan_de_agentes]
    await cl.Message(
        content=f"⚙️ Analicé tu solicitud. Para resolver esto, pondré a trabajar a: **{', '.join(nombres_involucrados)}**."
    ).send()
    
    # 3. Ejecutar los agentes visualmente usando cl.Step
    resultados_finales = []
    
    for tarea_config in plan_de_agentes:
        agente = tarea_config["agent"]
        descripcion = tarea_config["desc"]
        
        # Creamos el paso en la UI (Esto arma la cajita desplegable de "Pensando...")
        async with cl.Step(name=agente.name, type="tool") as step:
            step.input = descripcion
            
            # Instanciamos la Tarea síncrona
            tarea = Task(
                description=descripcion,
                expected_output="Respuesta final del agente",
                agent=agente
            )
            
            # Ejecutamos usando el wrapper nativo de Chainlit para no romper el loop
            resultado = await cl.make_async(tarea.run)()
            
            # Volcamos el resultado en la UI del paso
            step.output = resultado
            resultados_finales.append(f"**{agente.name}**: \n{resultado}")

    # 4. Respuesta consolidada
    mensaje_final = "✅ Todos los agentes asignados finalizaron sus tareas.\n\n"
    mensaje_final += "\n\n---\n\n".join(resultados_finales)
    
    await cl.Message(content=mensaje_final).send()
