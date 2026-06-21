"""
MySQL 연결 관리자.

필요 패키지: pymysql (requirements.txt 참고)
"""

import pymysql
import pymysql.cursors

from repository.interfaces import IDatabaseManager


class MySQLManager(IDatabaseManager):

    def __init__(self, host: str, port: int, user: str, password: str, db: str):
        self._con = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.Cursor,
            autocommit=True,
        )

    def get_connection(self):
        return self._con

    def close(self) -> None:
        if self._con is not None:
            self._con.close()
            self._con = None
