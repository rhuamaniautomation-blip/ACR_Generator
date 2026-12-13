import sqlite3
import os
import logging
from typing import List, Tuple

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "database.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")


class SQLiteManager:
    """Gestor robusto de base de datos SQLite para la plataforma ACR & AFA."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        db_dir = os.path.dirname(self.db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _ensure_columns(self, conn: sqlite3.Connection) -> None:
        migrations = {
            "acr": [
                ("initial_problem", "TEXT"),
                ("failed_task", "TEXT"),
                ("expected_condition", "TEXT"),
                ("scope_and_flows", "TEXT"),
                ("work_execution", "TEXT"),
                ("who_originated", "TEXT"),
                ("who_unaffected", "TEXT"),
                ("frequency_damage", "TEXT"),
                ("cost_impact", "TEXT"),
                ("product_format_brand", "TEXT"),
                ("attachments_info", "TEXT"),
            ],
            "afa": [
                ("initial_problem", "TEXT"),
                ("failed_task", "TEXT"),
                ("expected_condition", "TEXT"),
                ("scope_and_flows", "TEXT"),
                ("work_execution", "TEXT"),
                ("who_originated", "TEXT"),
                ("who_unaffected", "TEXT"),
                ("frequency_damage", "TEXT"),
                ("cost_impact", "TEXT"),
                ("product_format_brand", "TEXT"),
                ("attachments_info", "TEXT"),
            ],
        }
        for table, cols in migrations.items():
            cursor = conn.execute(f"PRAGMA table_info({table})")
            existing = {row[1] for row in cursor.fetchall()}
            for col_name, col_type in cols:
                if col_name not in existing:
                    conn.execute(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_type}")

    def init_db(self) -> None:
        try:
            if os.path.exists(SCHEMA_PATH):
                with open(SCHEMA_PATH, "r", encoding="utf-8") as sf:
                    schema_script = sf.read()
                conn = self.get_connection()
                conn.executescript(schema_script)
                self._ensure_columns(conn)
                conn.commit()
                conn.close()
                logger.info("Base de datos inicializada correctamente.")
            else:
                logger.error(f"No se encontró el archivo de esquema en: {SCHEMA_PATH}")
        except Exception as e:
            logger.error(f"Error crítico al inicializar la base de datos: {e}")
            raise

    def execute_query(self, query: str, params: Tuple = ()) -> List[sqlite3.Row]:
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            return rows
        except Exception as e:
            logger.error(f"Error en execute_query: {e}")
            return []

    def execute_non_query(self, query: str, params: Tuple = ()) -> int:
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            last_id = cursor.lastrowid
            conn.close()
            return last_id
        except Exception as e:
            logger.error(f"Error en execute_non_query: {e}")
            raise

    def log_audit(self, username: str, action: str, details: str) -> None:
        query = "INSERT INTO audit_logs (username, action, details) VALUES (?, ?, ?)"
        try:
            self.execute_non_query(query, (username, action, details))
        except Exception as e:
            logger.error(f"Error al registrar auditoría: {e}")
