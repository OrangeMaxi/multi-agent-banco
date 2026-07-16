import os
import sys
import time
import pytest

# T2.01
def test_missing_env_file(run_main):
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env_file_path = os.path.join(project_root, ".env")
    backup_path = os.path.join(project_root, ".env.backup")
    has_env = os.path.exists(env_file_path)
    if has_env:
        os.replace(env_file_path, backup_path)
    try:
        exit_code, stdout, stderr = run_main()
        combined = stdout + stderr
        # Fails gracefully or continues using system environment
        assert exit_code in [0, 1]
    finally:
        if has_env:
            os.replace(backup_path, env_file_path)

# T2.02
def test_empty_env_file(run_main, temp_env_file):
    with temp_env_file({}):
        exit_code, stdout, stderr = run_main()
        combined = stdout + stderr
        assert "connection failed" in combined.lower() or "failed" in combined.lower() or "missing" in combined.lower() or "validation" in combined.lower()

# T2.03
def test_db_host_invalid(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "invalid_host_12345",
        "DB_PORT": "5433",
        "DB_NAME": "banco_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "postgres",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main()
        combined = stdout + stderr
        assert exit_code != 0 or "connection failed" in combined.lower() or "failed" in combined.lower() or "connection to server at" in combined.lower()

# T2.04
def test_db_port_out_of_range(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "localhost",
        "DB_PORT": "99999",
        "DB_NAME": "banco_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "postgres",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main()
        combined = stdout + stderr
        assert exit_code != 0 or "port" in combined.lower() or "bounds" in combined.lower()

# T2.05
def test_db_port_invalid_type(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "localhost",
        "DB_PORT": "abc",
        "DB_NAME": "banco_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "postgres",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main()
        combined = stdout + stderr
        assert exit_code != 0 or "invalid literal for int" in combined.lower() or "port" in combined.lower() or "value error" in combined.lower()

# T2.06
def test_db_name_missing(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "localhost",
        "DB_PORT": "5433",
        "DB_NAME": "non_existent_db_12345",
        "DB_USER": "postgres",
        "DB_PASSWORD": "postgres",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main()
        combined = stdout + stderr
        assert exit_code != 0 or "database" in combined.lower() or "does not exist" in combined.lower()

# T2.07
def test_db_user_invalid(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "localhost",
        "DB_PORT": "5433",
        "DB_NAME": "banco_db",
        "DB_USER": "invalid_user_12345",
        "DB_PASSWORD": "postgres",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main()
        combined = stdout + stderr
        assert exit_code != 0 or "role" in combined.lower() or "does not exist" in combined.lower() or "authentication failed" in combined.lower()

# T2.08
def test_db_password_invalid(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "localhost",
        "DB_PORT": "5433",
        "DB_NAME": "banco_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "wrong_password_12345",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main()
        combined = stdout + stderr
        assert exit_code != 0 or "password authentication failed" in combined.lower() or "authentication failed" in combined.lower()

# T2.09
def test_missing_gemini_api_key(run_main):
    exit_code, stdout, stderr = run_main({"GEMINI_API_KEY": ""})
    combined = stdout + stderr
    assert exit_code == 0
    assert "simulation mode" in combined.lower() or "running in simulation mode" in combined.lower()

# T2.10
def test_empty_gemini_api_key(run_main):
    exit_code, stdout, stderr = run_main({"GEMINI_API_KEY": ""})
    combined = stdout + stderr
    assert exit_code == 0
    assert "simulation mode" in combined.lower() or "running in simulation mode" in combined.lower()

# T2.11
def test_invalid_gemini_api_key(run_main):
    exit_code, stdout, stderr = run_main({"GEMINI_API_KEY": "invalid_key"})
    combined = stdout + stderr
    assert "falling back to simulation mode" in combined.lower() or "simulation mode" in combined.lower() or "api_key" in combined.lower() or "invalid" in combined.lower()

# T2.12
def test_db_connection_timeout_handling(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "192.0.2.1",
        "DB_PORT": "5433",
        "DB_NAME": "banco_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "postgres",
        "DB_TIMEOUT": "2",
    }
    with temp_env_file(env_data):
        start_time = time.time()
        exit_code, stdout, stderr = run_main()
        duration = time.time() - start_time
        assert duration < 30.0
        combined = stdout + stderr
        assert "connection failed" in combined.lower() or "failed" in combined.lower() or "timeout" in combined.lower() or "could not connect" in combined.lower() or exit_code != 0

# T2.13
def test_special_characters_in_password(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "localhost",
        "DB_PORT": "5433",
        "DB_NAME": "banco_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "pass@#$:word",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main()
        combined = stdout + stderr
        assert "SyntaxError" not in combined
        assert "successful PostgreSQL connection" in combined or "password authentication failed" in combined or "does not exist" in combined or "could not connect" in combined

# T2.14
def test_agent_name_with_whitespaces(run_main):
    exit_code, stdout, stderr = run_main()
    combined = stdout + stderr
    assert "Agent 'Analista Funcional'" in combined

# T2.15
def test_empty_orchestrator_tasks(run_main):
    exit_code, stdout, stderr = run_main({"EMPTY_TASKS": "true"})
    combined = stdout + stderr
    assert exit_code == 0 or "zero tasks" in combined.lower() or "0 tasks" in combined.lower() or "completed successfully" in combined.lower()
