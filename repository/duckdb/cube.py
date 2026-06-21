"""
DuckDB 기반 ICubeRepository 구현체.

────────────────────────────────────────────────────────────────────────────
ERD
────────────────────────────────────────────────────────────────────────────
  ITEM ||--o{ ITEM_GRADE_HISTORY : achieved
  ITEM ||--o{ ATTEMPT_LOG        : attempts
  CUBE_GRADE ||--o{ ITEM_GRADE_HISTORY : rates
  ATTEMPT_LOG ||--o{ CUBE        : uses
  CUBE ||--o{ CUBE_OPTION        : rolls

  ITEM                (item_id PK, item_name, item_type)
  CUBE_GRADE           (grade_id PK, grade_name)
  ITEM_GRADE_HISTORY   (history_id PK, item_id FK, grade_id FK, achieved_at) ← 이력
  ATTEMPT_LOG          (attempt_id PK, item_id FK)
  CUBE                 (cube_id PK, attempt_id FK, cube_type, cube_use_number)
  CUBE_OPTION          (option_id PK, cube_id FK, line_no, option_text, option_kind)
────────────────────────────────────────────────────────────────────────────

"""

from repository.interfaces import ICubeRepository, IDatabaseManager


class DuckDBCubeRepository(ICubeRepository):

    _DDL = [
        # ITEM
        """CREATE TABLE IF NOT EXISTS item (
            item_id   INTEGER NOT NULL PRIMARY KEY,
            item_name VARCHAR NOT NULL,
            item_type VARCHAR NOT NULL
        )""",

        # CUBE_GRADE
        """CREATE TABLE IF NOT EXISTS cube_grade (
            grade_id   INTEGER NOT NULL PRIMARY KEY,
            grade_name VARCHAR NOT NULL
        )""",

        # ITEM_GRADE_HISTORY — 대리키(history_id) PK. "현재 등급"은 여기서
        # item_id별 최신 1건(history_id 최댓값)을 조회해서 구한다.
        """CREATE TABLE IF NOT EXISTS item_grade_history (
            history_id  INTEGER NOT NULL PRIMARY KEY,
            item_id     INTEGER NOT NULL,             -- FK → item.item_id
            grade_id    INTEGER NOT NULL,              -- FK → cube_grade.grade_id
            achieved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (item_id)  REFERENCES item(item_id),
            FOREIGN KEY (grade_id) REFERENCES cube_grade(grade_id)
        )""",

        # ATTEMPT_LOG
        """CREATE TABLE IF NOT EXISTS attempt_log (
            attempt_id INTEGER NOT NULL PRIMARY KEY,
            item_id    INTEGER NOT NULL,   -- FK → item.item_id
            FOREIGN KEY (item_id) REFERENCES item(item_id)
        )""",

        # CUBE
        """CREATE TABLE IF NOT EXISTS cube (
            cube_id         INTEGER NOT NULL PRIMARY KEY,
            attempt_id      INTEGER NOT NULL,   -- FK → attempt_log.attempt_id
            cube_type       VARCHAR,
            cube_use_number INTEGER,
            FOREIGN KEY (attempt_id) REFERENCES attempt_log(attempt_id)
        )""",

        # CUBE_OPTION
        """CREATE TABLE IF NOT EXISTS cube_option (
            option_id   INTEGER NOT NULL PRIMARY KEY,
            cube_id     INTEGER NOT NULL,   -- FK → cube.cube_id
            line_no     INTEGER NOT NULL,
            option_text VARCHAR,
            option_kind VARCHAR,
            FOREIGN KEY (cube_id) REFERENCES cube(cube_id)
        )""",
    ]

    _GRADES = [
        (1, "Rare"),
        (2, "Epic"),
        (3, "Unique"),
        (4, "Legendary"),
    ]

    _GRADE_ID = {"Rare": 1, "Epic": 2, "Unique": 3, "Legendary": 4}

    _OLD_TABLES = [
        "cube_option", "cube", "attempt_log",
        "item_grade",          # 1:N 단일화 이전, BCNF 분리 이전 구버전 테이블
        "item_current_grade",  # 1:1 "현재 등급" 테이블 — item_grade_history로 단일화하며 제거
        "cube_grade", "item",
        "starForce", "Royal", "sf_states", "Item",
    ]

    def __init__(self, db: IDatabaseManager):
        super().__init__(db)

    #region 초기화 / 마이그레이션

    def init_db(self):
        self._migrate_legacy_tables()
        for ddl in self._DDL:
            self._con.execute(ddl)
        for gid, gname in self._GRADES:
            self._con.execute(
                "INSERT INTO cube_grade(grade_id, grade_name) VALUES(?,?) "
                "ON CONFLICT DO NOTHING",
                (gid, gname),
            )
        self._migrate_legacy_item_grade()

    def _migrate_legacy_tables(self):
        """예전 버전(스타포스 등)에서 쓰던 잔여 테이블 제거.
        주의: item_grade / item_current_grade는 여기서 DROP하지 않고
        _migrate_legacy_item_grade에서 데이터를 옮긴 뒤에 별도로 정리한다."""
        for t in self._OLD_TABLES:
            if t in ("item_grade", "item_current_grade"):
                continue
            try:
                self._con.execute(f"DROP TABLE IF EXISTS {t} CASCADE")
            except Exception:
                pass

    def _migrate_legacy_item_grade(self):
        """과거 버전과의 호환을 위한 1회성 이관(멱등):
          1) item_grade(복합 PK, BCNF 분리 이전) → item_grade_history
          2) item_current_grade(1:1, 구버전) → item_grade_history
        둘 다 이관 후 원본 테이블은 제거한다. 이미 이관됐으면 재실행하지
        않는다."""
        try:
            self._con.execute(
                "CREATE TABLE IF NOT EXISTS _grade_migration_done (done BOOLEAN)"
            )
            already_done = self._con.execute(
                "SELECT 1 FROM _grade_migration_done LIMIT 1"
            ).fetchone()
            if already_done:
                return

            # 1) item_grade(복합 PK) → item_grade_history
            legacy_exists = self._con.execute(
                "SELECT COUNT(*) FROM information_schema.tables "
                "WHERE table_name = 'item_grade'"
            ).fetchone()[0]
            if legacy_exists:
                rows = self._con.execute(
                    "SELECT item_id, MAX(grade_id) FROM item_grade GROUP BY item_id"
                ).fetchall()
                for item_id, grade_id in rows:
                    hid = self.next_history_id()
                    self._con.execute(
                        "INSERT INTO item_grade_history(history_id, item_id, grade_id) "
                        "VALUES(?,?,?)",
                        (hid, item_id, grade_id),
                    )
                self._con.execute("DROP TABLE IF EXISTS item_grade")

            # 2) item_current_grade(1:1) → item_grade_history
            current_exists = self._con.execute(
                "SELECT COUNT(*) FROM information_schema.tables "
                "WHERE table_name = 'item_current_grade'"
            ).fetchone()[0]
            if current_exists:
                rows = self._con.execute(
                    "SELECT item_id, grade_id FROM item_current_grade"
                ).fetchall()
                for item_id, grade_id in rows:
                    hid = self.next_history_id()
                    self._con.execute(
                        "INSERT INTO item_grade_history(history_id, item_id, grade_id) "
                        "VALUES(?,?,?)",
                        (hid, item_id, grade_id),
                    )
                self._con.execute("DROP TABLE IF EXISTS item_current_grade")

            self._con.execute("INSERT INTO _grade_migration_done VALUES (TRUE)")
        except Exception:
            pass

    #endregion

    #region 채번

    def _next_id(self, table: str, col: str) -> int:
        res = self._con.execute(
            f"SELECT COALESCE(MAX({col}), 0) FROM {table}"
        ).fetchone()
        return res[0] + 1

    def next_attempt_id(self)   -> int: return self._next_id("attempt_log",        "attempt_id")
    def next_cube_id(self)      -> int: return self._next_id("cube",               "cube_id")
    def next_option_id(self)    -> int: return self._next_id("cube_option",        "option_id")
    def next_cube_use_num(self) -> int: return self._next_id("cube",               "cube_use_number")
    def next_history_id(self)   -> int: return self._next_id("item_grade_history", "history_id")

    #endregion

    #region item

    def upsert_item(self, item_id: int, item_name: str, item_type: str):
        self._con.execute(
            "INSERT INTO item(item_id, item_name, item_type) VALUES(?,?,?) "
            "ON CONFLICT DO NOTHING",
            (item_id, item_name, item_type),
        )

    #endregion

    #region item_grade_history (현재 등급 = 최신 1건)

    def upsert_item_grade(self, item_id: int, grade_name: str):
        # 등급이 오르든 재도전으로 내려가든, 매번 그대로 이력에 적재한다.
        # "현재 등급"은 별도 테이블로 들고 있지 않고 get_item_grade에서
        # 이 이력의 최신 1건을 조회해서 구한다.
        gid = self._GRADE_ID[grade_name]
        hid = self.next_history_id()
        self._con.execute(
            "INSERT INTO item_grade_history(history_id, item_id, grade_id) "
            "VALUES(?,?,?)",
            (hid, item_id, gid),
        )

    def get_item_grade(self, item_id: int) -> str:
        res = self._con.execute(
            """SELECT cg.grade_name
               FROM item_grade_history h
               JOIN cube_grade cg ON h.grade_id = cg.grade_id
               WHERE h.item_id = ?
               ORDER BY h.history_id DESC
               LIMIT 1""",
            (item_id,),
        ).fetchone()
        return res[0] if res else "Rare"

    #endregion

    #region attempt_log

    def insert_attempt(self, item_id: int) -> int:
        aid = self.next_attempt_id()
        self._con.execute(
            "INSERT INTO attempt_log(attempt_id, item_id) VALUES(?,?)",
            (aid, item_id),
        )
        return aid

    #endregion

    #region cube

    def insert_cube(self, attempt_id: int, cube_type: str, cube_use_number: int) -> int:
        cid = self.next_cube_id()
        self._con.execute(
            "INSERT INTO cube(cube_id, attempt_id, cube_type, cube_use_number) "
            "VALUES(?,?,?,?)",
            (cid, attempt_id, cube_type, cube_use_number),
        )
        return cid

    #endregion

    #region cube_option

    def insert_cube_options(self, cube_id: int, lines: list, kind: str):
        oid = self.next_option_id()
        for i, text in enumerate(lines, start=1):
            self._con.execute(
                "INSERT INTO cube_option(option_id, cube_id, line_no, "
                "option_text, option_kind) VALUES(?,?,?,?,?)",
                (oid, cube_id, i, text, kind),
            )
            oid += 1

    #endregion

    #region 통계

    def get_stats(self) -> dict:
        total_cube = self._con.execute("SELECT COUNT(*) FROM cube").fetchone()[0]
        # item별 "현재 등급"(최신 history) 중 Rare(1)보다 높은 것의 개수
        grade_up = self._con.execute(
            """SELECT COUNT(*) FROM (
                   SELECT item_id, grade_id,
                          ROW_NUMBER() OVER (
                              PARTITION BY item_id ORDER BY history_id DESC
                          ) AS rn
                   FROM item_grade_history
               ) latest
               WHERE rn = 1 AND grade_id > 1"""
        ).fetchone()[0]
        return {"total_cube": total_cube, "grade_up": grade_up}

    #endregion

    #region 큐브 상태 로드

    def load_cube_states(self, item_names: list, item_id_map: dict) -> dict:
        out = {}
        for name in item_names:
            iid = item_id_map.get(name)
            if iid is None:
                out[name] = self._empty_state()
                continue

            row = self._con.execute(
                """SELECT c.cube_id
                   FROM cube c
                   JOIN attempt_log a ON c.attempt_id = a.attempt_id
                   WHERE a.item_id = ?
                   ORDER BY c.cube_use_number DESC LIMIT 1""",
                (iid,),
            ).fetchone()

            if not row:
                out[name] = self._empty_state()
                continue

            cube_id = row[0]
            main_rows = self._con.execute(
                "SELECT option_text FROM cube_option "
                "WHERE cube_id=? AND option_kind='main' ORDER BY line_no",
                (cube_id,),
            ).fetchall()

            grade = self.get_item_grade(iid)
            out[name] = {
                "main_grade": grade,
                "main_lines": [r[0] for r in main_rows] if main_rows else ["▫️ 잠재옵션 없음"] * 3,
            }
        return out

    @staticmethod
    def _empty_state() -> dict:
        return {
            "main_grade": "Rare",
            "main_lines": ["▫️ 잠재옵션 없음"] * 3,
        }

    #endregion

    #region 초기화

    def reset_cube_data(self):
        self._con.execute("DELETE FROM cube_option")
        self._con.execute("DELETE FROM cube")
        self._con.execute("DELETE FROM attempt_log")
        self._con.execute("DELETE FROM item_grade_history")

    #endregion

    #region JOIN 조회 (인벤토리 화면) — item ⋈ item_grade_history(최신) ⋈ cube_grade

    def fetch_inventory_join(self) -> list:
        # item_grade_history에서 item_id별 최신 1건(history_id 최댓값)을
        # 골라낸 뒤 cube_grade와 조인해 "현재 등급"을 구한다.
        sql = """
            WITH latest_grade AS (
                SELECT item_id, grade_id,
                       ROW_NUMBER() OVER (
                           PARTITION BY item_id ORDER BY history_id DESC
                       ) AS rn
                FROM item_grade_history
            )
            SELECT
                i.item_name,
                i.item_type,
                cg.grade_id        AS grade_id,
                COUNT(DISTINCT c.cube_id) AS cube_count
            FROM item i
            LEFT JOIN latest_grade lg ON i.item_id = lg.item_id AND lg.rn = 1
            LEFT JOIN cube_grade cg   ON lg.grade_id = cg.grade_id
            LEFT JOIN attempt_log a   ON i.item_id    = a.item_id
            LEFT JOIN cube c          ON a.attempt_id = c.attempt_id
            GROUP BY i.item_name, i.item_type, cg.grade_id
            ORDER BY cg.grade_id DESC NULLS LAST, i.item_name
        """
        rows = self._con.execute(sql).fetchall()

        id_to_name = {gid: gname for gid, gname in self._GRADES}
        return [
            (item_name, item_type, id_to_name.get(grade_id), cube_count)
            for item_name, item_type, grade_id, cube_count in rows
        ]

    #endregion
