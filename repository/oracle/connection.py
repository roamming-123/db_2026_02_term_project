"""
Oracle 연결 관리자.

필요 패키지: oracledb (requirements.txt 참고, python-oracledb의 thin 모드 사용
→ Oracle Instant Client 별도 설치 없이 동작)
"""

import oracledb

from repository.interfaces import IDatabaseManager


class OracleManager(IDatabaseManager):

    def __init__(self, host: str, port: int, user: str, password: str, service_name: str):
        dsn = oracledb.makedsn(host, port, service_name=service_name)
        self._con = oracledb.connect(user=user, password=password, dsn=dsn)
        self._con.autocommit = True

    def get_connection(self):
        return self._con

    def close(self) -> None:
        if self._con is not None:
            self._con.close()
            self._con = None
