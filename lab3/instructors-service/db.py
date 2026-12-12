import os
import time

import psycopg
from psycopg.rows import dict_row


def conninfo():
    return (
        f"host={os.environ.get('DB_HOST', 'localhost')} "
        f"port={os.environ.get('DB_PORT', '5432')} "
        f"dbname={os.environ['DB_NAME']} "
        f"user={os.environ.get('POSTGRES_USER', 'postgres')} "
        f"password={os.environ.get('POSTGRES_PASSWORD', 'postgres')} "
        f"connect_timeout=5"
    )


def connect():
    return psycopg.connect(
        conninfo(),
        row_factory=dict_row,
        autocommit=True
    )


def init(schema_sql, retries=30):
    for attempt in range(1, retries + 1):
        try:
            with connect() as conn:
                conn.execute("SELECT pg_advisory_lock(42)")

                try:
                    conn.execute(schema_sql)
                finally:
                    conn.execute("SELECT pg_advisory_unlock(42)")

            print("DB ready", flush=True)
            return

        except Exception as e:
            print(
                f"DB not ready ({e}), retry {attempt}/{retries}",
                flush=True
            )
            time.sleep(2)

    raise RuntimeError("DB init failed")