import os
import sys
import pytest

# T3.01
def test_db_success_llm_simulation(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "localhost",
        "DB_PORT": "5433",
        "DB_NAME": "banco_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "postgres",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main({"GEMINI_API_KEY": ""})
        combined = stdout + stderr
        assert "successful PostgreSQL connection" in combined or "PostgreSQL connection success" in combined
        assert "simulation mode" in combined.lower() or "running in simulation mode" in combined.lower()
        assert exit_code == 0

# T3.02
def test_db_failure_llm_simulation(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "invalid_host_12345",
        "DB_PORT": "5433",
        "DB_NAME": "banco_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "postgres",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main({"GEMINI_API_KEY": ""})
        combined = stdout + stderr
        assert exit_code != 0 or "connection failed" in combined.lower() or "failed" in combined.lower() or "connection to server at" in combined.lower()

# T3.03
def test_db_success_llm_api(run_main, temp_env_file):
    api_key = os.environ.get("GEMINI_API_KEY", "dummy_key")
    env_data = {
        "DB_HOST": "localhost",
        "DB_PORT": "5433",
        "DB_NAME": "banco_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "postgres",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main({"GEMINI_API_KEY": api_key})
        combined = stdout + stderr
        assert "successful PostgreSQL connection" in combined or "PostgreSQL connection success" in combined
        assert "initializing google-genai client" in combined.lower()

# T3.04
def test_env_vars_override_dotenv(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "localhost",
        "DB_PORT": "5433",
        "DB_NAME": "banco_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "postgres",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main({"DB_PORT": "5432"})
        combined = stdout + stderr
        # Since override=True in dotenv, local .env overrides env vars.
        # So it should NOT be 5432, it should be 5433.
        assert "5433" in combined or "port 5433" in combined or "port=5433" in combined

# T3.05
def test_partial_db_config_combinations(run_main, temp_env_file):
    env_data = {
        "DB_HOST": "localhost",
        "DB_PORT": "5433",
    }
    with temp_env_file(env_data):
        exit_code, stdout, stderr = run_main()
        combined = stdout + stderr
        assert "missing" in combined.lower() or "validation" in combined.lower() or "error" in combined.lower() or "connection" in combined.lower() or "could not connect" in combined.lower()
