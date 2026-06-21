"""
Supabase(PostgreSQL) 연결 관리자.

필요 패키지: psycopg2-binary (requirements.txt 참고)
"""

import psycopg2

from repository.interfaces import IDatabaseManager


class SupabaseManager(IDatabaseManager):

    def __init__(self, host: str, port: int, user: str, password: str, db: str):
        self._con = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            dbname=db,
            sslmode="require",
        )
        self._con.autocommit = True

    def get_connection(self):
        return self._con

    def close(self) -> None:
        if self._con is not None:
            self._con.close()
            self._con = None
