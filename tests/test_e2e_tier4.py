import os
import sys
import pytest

# T4.01
def test_database_service_down(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "localhost",
        "DB_PORT": "5439",  # Unassigned port to simulate service down
        "DB_NAME": "banco_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "postgres",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main()
        combined = stdout + stderr
        assert exit_code != 0 or "connection exception" in combined.lower() or "could not connect" in combined.lower() or "connection to server at" in combined.lower()

# T4.02
def test_standard_operational_success(run_main, temp_env_file):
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
        assert exit_code == 0
        assert "successful PostgreSQL connection" in combined or "PostgreSQL connection success" in combined
        assert "Execution Summary of Multi-Agent Process:" in combined

# T4.03
def test_api_client_transient_failure(run_main):
    exit_code, stdout, stderr = run_main({"GEMINI_API_KEY": "invalid_key"})
    combined = stdout + stderr
    assert "warning" in combined.lower() or "error executing task via google-genai client" in combined.lower() or "falling back to simulation mode" in combined.lower()
    assert "simulation" in combined.lower() or "completed task via simulation" in combined.lower()
    assert exit_code == 0

# T4.04
def test_sequential_data_flow_integrity(run_main):
    exit_code, stdout, stderr = run_main()
    combined = stdout + stderr
    
    idx_finish_1 = combined.find("Finished task: 'Definir las especificaciones y reglas")
    idx_start_2 = combined.find("Starting task: 'Realizar un perfilamiento inicial de los datos")
    idx_finish_2 = combined.find("Finished task: 'Realizar un perfilamiento inicial de los datos")
    idx_start_3 = combined.find("Starting task: 'Desarrollar el script de carga ETL")
    idx_finish_3 = combined.find("Finished task: 'Desarrollar el script de carga ETL")
    idx_start_4 = combined.find("Starting task: 'Validar que no existan registros duplicados")
    idx_finish_4 = combined.find("Finished task: 'Validar que no existan registros duplicados")
    idx_start_5 = combined.find("Starting task: 'Construir la maqueta visual del dashboard")
    
    assert idx_finish_1 != -1 and idx_start_2 != -1
    assert idx_finish_1 < idx_start_2
    
    assert idx_finish_2 != -1 and idx_start_3 != -1
    assert idx_finish_2 < idx_start_3
    
    assert idx_finish_3 != -1 and idx_start_4 != -1
    assert idx_finish_3 < idx_start_4
    
    assert idx_finish_4 != -1 and idx_start_5 != -1
    assert idx_finish_4 < idx_start_5
