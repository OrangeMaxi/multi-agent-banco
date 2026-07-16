"""
Herramientas de conexion a bases de datos.
Agrega nuevas clases Tool aqui para soportar otros motores (MySQL, SQLite, etc.)
"""

import os
import logging
import dotenv
import psycopg2
from src.core import Tool

logger = logging.getLogger("MultiAgentFramework")


def _load_env():
    """Busca y carga el archivo .env mas cercano."""
    dotenv_path = dotenv.find_dotenv()
    if not dotenv_path:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        for _ in range(3):
            possible_path = os.path.join(current_dir, '.env')
            if os.path.exists(possible_path):
                dotenv_path = possible_path
                break
            current_dir = os.path.dirname(current_dir)
        if not dotenv_path:
            dotenv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
    dotenv.load_dotenv(dotenv_path, override=True)


class PostgresConnectionTool(Tool):
    """
    Herramienta para conectarse a PostgreSQL.
    Lee las credenciales desde el archivo .env:
      DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD
    """
    name: str = "PostgresConnectionTool"
    description: str = "Se conecta a PostgreSQL y ejecuta una consulta de verificacion (SELECT 1)"

    def run(self, *args, **kwargs) -> str:
        _load_env()

        db_host = os.getenv('DB_HOST')
        db_port = os.getenv('DB_PORT')
        db_name = os.getenv('DB_NAME')
        db_user = os.getenv('DB_USER')
        db_password = os.getenv('DB_PASSWORD')

        logger.info(f"Conectando a PostgreSQL: Host={db_host}, Port={db_port}, DB={db_name}")

        try:
            conn = psycopg2.connect(
                host=db_host, port=db_port, dbname=db_name,
                user=db_user, password=db_password
            )
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            res = cur.fetchone()
            cur.close()
            conn.close()

            msg = f"Conexion a PostgreSQL exitosa. Verificacion retorno: {res}"
            logger.info(msg)
            return msg
        except Exception as e:
            err_msg = f"Conexion a PostgreSQL fallida: {e}"
            logger.error(err_msg)
            return err_msg


# =========================================================
# PLANTILLA: Agrega nuevos motores de BD abajo
# =========================================================
#
# class MySQLConnectionTool(Tool):
#     name: str = "MySQLConnectionTool"
#     description: str = "Se conecta a MySQL y ejecuta SELECT 1"
#
#     def run(self, *args, **kwargs) -> str:
#         import mysql.connector
#         _load_env()
#         conn = mysql.connector.connect(
#             host=os.getenv('MYSQL_HOST'),
#             port=os.getenv('MYSQL_PORT'),
#             database=os.getenv('MYSQL_DB'),
#             user=os.getenv('MYSQL_USER'),
#             password=os.getenv('MYSQL_PASSWORD')
#         )
#         cur = conn.cursor()
#         cur.execute("SELECT 1")
#         res = cur.fetchone()
#         cur.close()
#         conn.close()
#         return f"MySQL connection OK: {res}"
#
# class SQLiteConnectionTool(Tool):
#     name: str = "SQLiteConnectionTool"
#     description: str = "Se conecta a una base de datos SQLite local"
#
#     def run(self, *args, **kwargs) -> str:
#         import sqlite3
#         db_path = os.getenv('SQLITE_PATH', 'database.db')
#         conn = sqlite3.connect(db_path)
#         cur = conn.cursor()
#         cur.execute("SELECT 1")
#         res = cur.fetchone()
#         cur.close()
#         conn.close()
#         return f"SQLite connection OK: {res}"
