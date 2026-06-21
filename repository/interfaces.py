"""
Repository 인터페이스
────────────────────────────────────────────────────────────────────────────
DB 종류(DuckDB / MySQL / Oracle / Supabase)에 무관한 공통 추상화.

Service 계층은 이 인터페이스(ICubeRepository)에만 의존하고,
실제로 어떤 DB 구현체가 주입되는지는 신경 쓰지 않는다.
구현체 선택은 repository/__init__.py 가 .env의 DB_TYPE을 보고 담당한다.
"""

from abc import ABC, abstractmethod


# ── 데이터베이스 연결 인터페이스 ─────────────────────────────────────────────

class IDatabaseManager(ABC):
    """데이터베이스 연결 관리 인터페이스"""

    @abstractmethod
    def get_connection(self):
        """DB 커넥션(또는 커넥션 래퍼) 객체 반환"""
        ...

    @abstractmethod
    def close(self) -> None:
        """현재 활성화된 데이터베이스 커넥션 close"""
        ...


# ── 공통 레포지토리 인터페이스 ──────────────────────────────────────────────

class IRepository(ABC):
    """공통 인터페이스"""

    def __init__(self, db: IDatabaseManager):
        self._db = db
        self._con = db.get_connection()

    @abstractmethod
    def init_db(self) -> None:
        """스키마(DDL) 생성 및 초기 데이터(등급 테이블 등) 시드"""
        ...


# ── 큐브 시뮬레이터 전용 레포지토리 인터페이스 ──────────────────────────────

class ICubeRepository(IRepository):
    """
    메이플 큐브 시뮬레이터가 필요로 하는 모든 데이터 접근 동작.
    DuckDB/MySQL/Oracle/Supabase 구현체는 전부 이 인터페이스를 만족해야 한다.
    """

    # item
    @abstractmethod
    def upsert_item(self, item_id: int, item_name: str, item_type: str) -> None: ...

    # item_grade_history (1:N 단일화 — "현재 등급"은 최신 1건 조회로 구함)
    @abstractmethod
    def upsert_item_grade(self, item_id: int, grade_name: str) -> None: ...

    @abstractmethod
    def get_item_grade(self, item_id: int) -> str: ...

    # attempt_log
    @abstractmethod
    def insert_attempt(self, item_id: int) -> int: ...

    # cube
    @abstractmethod
    def insert_cube(self, attempt_id: int, cube_type: str, cube_use_number: int) -> int: ...

    # cube_option
    @abstractmethod
    def insert_cube_options(self, cube_id: int, lines: list, kind: str) -> None: ...

    # 통계
    @abstractmethod
    def get_stats(self) -> dict: ...

    # 큐브 상태 로드
    @abstractmethod
    def load_cube_states(self, item_names: list, item_id_map: dict) -> dict: ...

    # 초기화
    @abstractmethod
    def reset_cube_data(self) -> None: ...

    # JOIN 조회 (인벤토리 화면) — Entity 2개 + Relationship 1개 이상 join
    @abstractmethod
    def fetch_inventory_join(self) -> list: ...

    # 채번
    @abstractmethod
    def next_attempt_id(self) -> int: ...

    @abstractmethod
    def next_cube_id(self) -> int: ...

    @abstractmethod
    def next_option_id(self) -> int: ...

    @abstractmethod
    def next_cube_use_num(self) -> int: ...

    @abstractmethod
    def next_history_id(self) -> int: ...
