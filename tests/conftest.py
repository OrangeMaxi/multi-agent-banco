import os
import sys
import subprocess
import pytest
import psycopg2
import contextlib

@pytest.fixture
def run_main():
    def _run(env_overrides=None):
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        main_path = os.path.join(project_root, "main.py")
        env = os.environ.copy()
        if env_overrides:
            env.update(env_overrides)
        res = subprocess.run(
            [sys.executable, main_path],
            capture_output=True,
            text=True,
            env=env,
            cwd=project_root
        )
        return res.returncode, res.stdout, res.stderr
    return _run

@pytest.fixture
def temp_env_file():
    @contextlib.contextmanager
    def _create_env(env_dict):
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        env_file_path = os.path.join(project_root, ".env")
        old_content = None
        if os.path.exists(env_file_path):
            with open(env_file_path, "r", encoding="utf-8") as f:
                old_content = f.read()
        
        with open(env_file_path, "w", encoding="utf-8") as f:
            for k, v in env_dict.items():
                f.write(f"{k}={v}\n")
        
        try:
            yield env_file_path
        finally:
            if old_content is not None:
                with open(env_file_path, "w", encoding="utf-8") as f:
                    f.write(old_content)
            else:
                if os.path.exists(env_file_path):
                    os.remove(env_file_path)
    return _create_env

@pytest.fixture
def postgres_conn():
    host = os.environ.get("DB_HOST", "localhost")
    port = os.environ.get("DB_PORT", "5433")
    dbname = os.environ.get("DB_NAME", "banco_db")
    user = os.environ.get("DB_USER", "postgres")
    password = os.environ.get("DB_PASSWORD", "postgres")
    
    conn = None
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password
        )
        yield conn
    except Exception:
        yield None
    finally:
        if conn:
            conn.close()
