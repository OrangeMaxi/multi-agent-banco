import streamlit as st
import time
from src.core import Orchestrator, Task
from src.agents import (
    analista_funcional,
    explorador_datos,
    ingeniero_etl,
    auditor_qa,
    especialista_bi
)

st.set_page_config(page_title="ETL Banco - Multi-Agente", page_icon="🤖", layout="wide")

st.title("🤖 Multi-Agent Framework UI")
st.markdown("Escribe un requerimiento (Ej: *'Haceme un ETL para la tabla de transacciones de Mastercard'*). Esto disparará el framework completo y verás trabajar a cada agente en tiempo real.")

# Inicializar historial del chat
if "messages" not in st.session_state:
    st.session_state.messages = []

# Mostrar historial
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar=msg.get("avatar")):
        st.markdown(msg["content"])

# Boton para adjuntar archivos
uploaded_file = st.file_uploader("📎 Adjuntar archivo (opcional - CSV, TXT, JSON)", type=["csv", "txt", "json"])

# Input del usuario
user_prompt = st.chat_input("¿Qué necesitas que construyamos hoy?")

if user_prompt:
    # 1. Leer el archivo si existe y agregarlo al contexto
    file_context = ""
    if uploaded_file is not None:
        try:
            file_content = uploaded_file.getvalue().decode("utf-8")
            # Limitamos el texto a los primeros 2000 caracteres para no saturar al LLM
            file_context = f"\n\n---\n**[Contenido del archivo adjunto: {uploaded_file.name}]**\n{file_content[:2000]}...\n---"
        except Exception:
            file_context = f"\n\n---\n**[Archivo adjunto: {uploaded_file.name}]** (No se pudo leer el contenido como texto)\n---"
    
    full_prompt = user_prompt + file_context

    # 2. Mostrar mensaje del usuario en el chat
    st.session_state.messages.append({"role": "user", "content": full_prompt, "avatar": "👤"})
    with st.chat_message("user", avatar="👤"):
        st.markdown(full_prompt)

    # 3. Configurar la orquestacion dinamica
    st.markdown("### ⚙️ Ejecución del Framework")
    
    def enrutador_dinamico(prompt: str):
        texto = prompt.lower()
        tareas = []
        
        if any(w in texto for w in ["requerimiento", "reglas", "contrato", "analizar", "etl"]):
            tareas.append(Task(description=f"Analiza el requerimiento: '{prompt}'.", expected_output="Especificaciones", agent=analista_funcional))
            
        if any(w in texto for w in ["tabla", "base de datos", "postgres", "conexion", "columnas", "explorar", "cuantas"]):
            tareas.append(Task(description=f"Extrae la información sobre tablas/datos solicitada en: '{prompt}'.", expected_output="Log y listado", agent=explorador_datos))
            
        if any(w in texto for w in ["etl", "pipeline", "pandas", "script", "limpiar", "extraer", "transformar"]):
            tareas.append(Task(description=f"Crea pipeline ETL para: '{prompt}'.", expected_output="Script Python", agent=ingeniero_etl))
            
        if any(w in texto for w in ["qa", "calidad", "test", "prueba", "nulos", "duplicados", "integridad"]):
            tareas.append(Task(description=f"Define pruebas de calidad para: '{prompt}'.", expected_output="Listado QA", agent=auditor_qa))
            
        if any(w in texto for w in ["bi", "dashboard", "metricas", "kpi", "reporte", "resumen", "visualizar"]):
            tareas.append(Task(description=f"Genera dashboard o resumen para: '{prompt}'.", expected_output="Esquema BI", agent=especialista_bi))
            
        if not tareas:
            tareas.append(Task(description=f"Responde a esta solicitud genérica: '{prompt}'.", expected_output="Respuesta final", agent=analista_funcional))
            
        return tareas

    tareas_dinamicas = enrutador_dinamico(full_prompt)
    nombres = ", ".join([t.agent.name for t in tareas_dinamicas])
    st.info(f"**Enrutador:** Asignando la tarea a: {nombres}")
    
    orchestrator = Orchestrator(name="Ejecucion UI")
    orchestrator.tasks.extend(tareas_dinamicas)

    # 3. Ejecutar y mostrar el progreso visualmente
    resultados_finales = []
    
    for i, task in enumerate(orchestrator.tasks):
        with st.status(f"**{task.agent.name}** ({task.agent.role}) trabajando...", expanded=True) as status:
            st.write(f"📝 *Tarea:* {task.description}")
            
            # Simulamos un pequeno retraso visual para mejor experiencia
            time.sleep(1) 
            
            # Ejecutar la tarea real (va a Gemini o modo simulado)
            output = task.run()
            st.markdown(f"**Resultado:**\n\n{output}")
            
            status.update(label=f"✅ **{task.agent.name}** terminó su tarea.", state="complete", expanded=False)
            
            # Guardar para el historial global
            resultados_finales.append({
                "role": "assistant", 
                "content": f"**{task.agent.name}** completó su parte:\n\n{output}",
                "avatar": "🤖"
            })

    # Guardar en el session state
    for res in resultados_finales:
        st.session_state.messages.append(res)
    
    st.success("🎉 ¡Pipeline multi-agente finalizado!")
