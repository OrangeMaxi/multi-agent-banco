import os
import sys
import re
import pytest

# T1.01
def test_agent_analista_initialization(run_main):
    exit_code, stdout, stderr = run_main()
    combined = stdout + stderr
    assert "Analista Funcional" in combined
    assert "Functional Analyst" in combined

# T1.02
def test_agent_explorador_initialization(run_main):
    exit_code, stdout, stderr = run_main()
    combined = stdout + stderr
    assert "Explorador de Datos" in combined
    assert "Data Explorer" in combined

# T1.03
def test_agent_ingeniero_initialization(run_main):
    exit_code, stdout, stderr = run_main()
    combined = stdout + stderr
    assert "Ingeniero ETL" in combined
    assert "ETL Engineer" in combined

# T1.04
def test_agent_auditor_initialization(run_main):
    exit_code, stdout, stderr = run_main()
    combined = stdout + stderr
    assert "Auditor QA" in combined
    assert "QA Auditor" in combined

# T1.05
def test_agent_especialista_initialization(run_main):
    exit_code, stdout, stderr = run_main()
    combined = stdout + stderr
    assert "Especialista BI" in combined
    assert "BI Specialist" in combined

# T1.06
def test_sequential_task_execution(run_main):
    exit_code, stdout, stderr = run_main()
    combined = stdout + stderr
    
    idx1 = combined.find("Definir las especificaciones y reglas")
    idx2 = combined.find("Realizar un perfilamiento inicial de los datos")
    idx3 = combined.find("Desarrollar el script de carga ETL")
    idx4 = combined.find("Validar que no existan registros duplicados")
    idx5 = combined.find("Construir la maqueta visual del dashboard")
    
    assert idx1 != -1
    assert idx2 != -1
    assert idx3 != -1
    assert idx4 != -1
    assert idx5 != -1
    
    assert idx1 < idx2 < idx3 < idx4 < idx5

# T1.07
def test_exit_code_on_success(run_main):
    exit_code, stdout, stderr = run_main()
    assert exit_code == 0

# T1.08
def test_logging_configuration(run_main):
    exit_code, stdout, stderr = run_main()
    combined = stdout + stderr
    assert "MultiAgentFramework" in combined
    pattern = r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3} - MultiAgentFramework - INFO - "
    assert re.search(pattern, combined) is not None

# T1.09
def test_db_check_execution_event(run_main):
    exit_code, stdout, stderr = run_main()
    combined = stdout + stderr
    assert "Realizar un perfilamiento inicial de los datos" in combined

# T1.10
def test_db_connection_success_logging(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "localhost",
        "DB_PORT": "5433",
        "DB_NAME": "banco_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "postgres",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main()
        combined = stdout + stderr
        assert "successful PostgreSQL connection" in combined or "PostgreSQL connection success" in combined

# T1.11
def test_simulation_fallback_mode_logging(run_main):
    exit_code, stdout, stderr = run_main({"GEMINI_API_KEY": ""})
    combined = stdout + stderr
    assert "running in simulation mode" in combined.lower() or "simulation mode" in combined.lower()

# T1.12
def test_summary_report_header_presence(run_main):
    exit_code, stdout, stderr = run_main()
    combined = stdout + stderr
    assert "Execution Summary of Multi-Agent Process:" in combined

# T1.13
def test_summary_report_components(run_main):
    exit_code, stdout, stderr = run_main()
    combined = stdout + stderr
    agents = [
        ("Analista Funcional", "Functional Analyst"),
        ("Explorador de Datos", "Data Explorer"),
        ("Ingeniero ETL", "ETL Engineer"),
        ("Auditor QA", "QA Auditor"),
        ("Especialista BI", "BI Specialist")
    ]
    summary_start = combined.find("Execution Summary of Multi-Agent Process:")
    assert summary_start != -1
    summary_part = combined[summary_start:]
    for name, role in agents:
        assert name in summary_part
        assert role in summary_part
        assert "Output Preview:" in summary_part

# T1.14
def test_python_version():
    assert sys.version_info.major == 3
    assert sys.version_info.minor == 14

# T1.15
def test_requirements_validity():
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    req_path = os.path.join(project_root, "requirements.txt")
    assert os.path.exists(req_path)
    with open(req_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    lines = [line.strip() for line in content.splitlines() if line.strip() and not line.strip().startswith("#")]
    assert len(lines) > 0
    for line in lines:
        assert ">=" in line or "==" in line or line.isalnum()
