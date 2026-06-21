"""
Service 계층
────────────────────────────────────────────────────────────────────────────
큐브 강화의 비즈니스 로직(등급 상승 확률 판정, 잠재옵션 추첨, 통계 갱신,
인벤토리 조회 가공)을 전담한다. flet UI 객체를 직접 다루지 않으며,
DB 접근은 전부 Repository에 위임한다.

Controller(main.py / View 이벤트 핸들러)는 이 Service를 통해서만
게임 상태를 변경한다.

[정리 메모] CUBE_POOL에 더 이상 "에디셔널 큐브"가 없어 모든 큐브는
주잠재(main) 타입 하나뿐이다. 과거의 main/additional 분기는 죽은
코드였으므로 제거했다.
"""

import random
from dataclasses import dataclass, field

from data.cube_data import CUBE_POOL, MAIN_OPT, GRADE_ORDER
from data.items import ITEM_ID_MAP
from repository.interfaces import ICubeRepository


@dataclass
class CubeUseResult:
    """큐브 1회 사용 결과를 Controller/View에 전달하기 위한 데이터 객체."""
    grade_up: bool
    old_grade: str
    new_grade: str
    lines: list = field(default_factory=list)
    reached_legendary: bool = False


class CubeService:

    def __init__(self, repo: ICubeRepository):
        self.repo = repo

    #region 초기화

    def init_db(self):
        self.repo.init_db()

    def seed_items(self, item_names: list, item_type_map: dict, item_id_map: dict):
        for name in item_names:
            self.repo.upsert_item(item_id_map[name], name, item_type_map[name])

    def load_cube_states(self, item_names: list, item_id_map: dict) -> dict:
        return self.repo.load_cube_states(item_names, item_id_map)

    def get_stats(self) -> dict:
        return self.repo.get_stats()

    def reset_cube(self):
        self.repo.reset_cube_data()

    #endregion

    #region 큐브 강화 핵심 로직

    def use_cube_once(self, cube_type: str, s_item: dict) -> CubeUseResult:
        """큐브 1회 사용. s_item(해당 아이템의 현재 강화 상태)을 직접 갱신하고
        결과를 CubeUseResult로 반환한다. DB 저장은 별도로 save_cube_result에서
        수행한다."""
        cinfo = CUBE_POOL[cube_type]

        old = s_item["main_grade"]
        grade_up = False

        if old != "Legendary" and random.random() < cinfo["rate"][old]:
            s_item["main_grade"] = GRADE_ORDER[GRADE_ORDER.index(old) + 1]
            grade_up = True

        new = s_item["main_grade"]
        lines = random.choices(MAIN_OPT[new], k=3)
        s_item["main_lines"] = [f"▫️ {l}" for l in lines]

        return CubeUseResult(
            grade_up=grade_up,
            old_grade=old,
            new_grade=new,
            lines=s_item["main_lines"],
            reached_legendary=(new == "Legendary"),
        )

    def save_cube_result(self, item_name: str, cube_type: str, s_item: dict):
        """큐브 사용 1회 결과를 DB에 영속화한다."""
        iid = ITEM_ID_MAP[item_name]
        grade = s_item["main_grade"]
        use_num = self.repo.next_cube_use_num()
        aid = self.repo.insert_attempt(iid)
        cid = self.repo.insert_cube(aid, cube_type, use_num)
        self.repo.upsert_item_grade(iid, grade)
        self.repo.insert_cube_options(cid, s_item["main_lines"], "main")

    def use_cube(self, item_name: str, cube_type: str, s_item: dict,
                 target_legendary: bool = False, max_attempts: int = 1000) -> list:
        """큐브를 1회 또는 레전더리가 나올 때까지 반복 사용한다.
        각 시도 결과를 리스트로 반환하여 Controller/View가 로그로 보여줄 수
        있게 한다."""
        results = []
        limit = max_attempts if target_legendary else 1

        for _ in range(limit):
            result = self.use_cube_once(cube_type, s_item)
            self.save_cube_result(item_name, cube_type, s_item)
            results.append(result)
            if result.reached_legendary and target_legendary:
                break

        return results

    #endregion

    #region 인벤토리(JOIN) 조회

    def get_inventory_rows(self) -> list:
        return self.repo.fetch_inventory_join()

    #endregion
