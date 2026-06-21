"""
DuckDB 연결 관리자.
"""

import duckdb

from repository.interfaces import IDatabaseManager


class DuckDBManager(IDatabaseManager):

    def __init__(self, db_path: str = "maple_simulator.db"):
        self._path = db_path
        self._con = duckdb.connect(db_path)

    def get_connection(self):
        return self._con

    def close(self) -> None:
        if self._con is not None:
            self._con.close()
            self._con = None
