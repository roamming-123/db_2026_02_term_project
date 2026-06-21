"""
Repository 패키지 진입점
────────────────────────────────────────────────────────────────────────────
.env 의 DB_TYPE 값(DUCKDB / MYSQL / ORACLE / SUPABASE)에 따라
실제로 사용할 DatabaseManager / CubeRepository 구현체를 선택해 노출한다.

main.py(Controller)와 service/cube_service.py(Service)는 이 모듈에서
DatabaseManager, CubeRepository 이름만 가져다 쓰면 되고,
실제 어떤 DB가 동작하는지는 신경 쓰지 않는다.
"""

import os
from dotenv import load_dotenv

load_dotenv()
DB_TYPE = os.getenv("DB_TYPE", "DUCKDB").upper()

# ── DB_TYPE에 따른 실제 구현체 매핑 ──────────────────────────────────────────

if DB_TYPE == "DUCKDB":
    from .duckdb.connection import DuckDBManager as DatabaseManager
    from .duckdb.cube import DuckDBCubeRepository as CubeRepository

elif DB_TYPE == "MYSQL":
    from .mysql.connection import MySQLManager as DatabaseManager
    from .mysql.cube import MySQLCubeRepository as CubeRepository

elif DB_TYPE == "ORACLE":
    from .oracle.connection import OracleManager as DatabaseManager
    from .oracle.cube import OracleCubeRepository as CubeRepository

elif DB_TYPE == "SUPABASE":
    from .supabase.connection import SupabaseManager as DatabaseManager
    from .supabase.cube import SupabaseCubeRepository as CubeRepository

else:
    raise ValueError(f"지원하지 않는 DB_TYPE 설정입니다: {DB_TYPE}")


# ── 활성화된 DB 환경 정보 출력 ───────────────────────────────────────────────

print(f"[INFO] Database: {DB_TYPE}")


# ── 연결 정보 조립 (DB_TYPE별로 .env에서 필요한 값만 읽는다) ────────────────

def build_database_manager() -> "DatabaseManager":
    """현재 DB_TYPE에 맞는 연결 정보를 .env에서 읽어 DatabaseManager를 생성한다."""
    if DB_TYPE == "DUCKDB":
        return DatabaseManager(os.getenv("DUCKDB_PATH", "maple_simulator.db"))

    if DB_TYPE == "MYSQL":
        return DatabaseManager(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            db=os.getenv("MYSQL_DB", "maple_simulator"),
        )

    if DB_TYPE == "ORACLE":
        return DatabaseManager(
            host=os.getenv("ORACLE_HOST", "localhost"),
            port=int(os.getenv("ORACLE_PORT", "1521")),
            user=os.getenv("ORACLE_USER", ""),
            password=os.getenv("ORACLE_PASSWORD", ""),
            service_name=os.getenv("ORACLE_SERVICE_NAME", "xe"),
        )

    if DB_TYPE == "SUPABASE":
        return DatabaseManager(
            host=os.getenv("SUPABASE_HOST", ""),
            port=int(os.getenv("SUPABASE_PORT", "5432")),
            user=os.getenv("SUPABASE_USER", ""),
            password=os.getenv("SUPABASE_PASSWORD", ""),
            db=os.getenv("SUPABASE_DB", "postgres"),
        )

    raise ValueError(f"지원하지 않는 DB_TYPE 설정입니다: {DB_TYPE}")


# ── 패키지 외부 노출 ─────────────────────────────────────────────────────────

__all__ = [
    "DB_TYPE",
    "DatabaseManager",
    "CubeRepository",
    "build_database_manager",
]
