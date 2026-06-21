"""
GameState — 현재 화면/세션의 휘발성 상태(메모리)를 들고 있는 객체.
DB 접근은 직접 하지 않고, 생성자에서 주입받은 CubeService를 통해서만
데이터를 읽고 쓴다.
"""

from data.items import CUBE_ITEMS, ITEM_TYPE_MAP, ITEM_ID_MAP
from service.cube_service import CubeService


class GameState:
    def __init__(self, service: CubeService):
        self.service = service

        # item 테이블 시드
        self.service.seed_items(CUBE_ITEMS, ITEM_TYPE_MAP, ITEM_ID_MAP)

        self.stats: dict       = self.service.get_stats()
        self.cube_states: dict = self.service.load_cube_states(CUBE_ITEMS, ITEM_ID_MAP)
        self.cube_grade_history: list[str] = []

        self.cur_cube_item: str = CUBE_ITEMS[0]
        self.cur_cube_type: str = "블랙 큐브"

    def refresh_stats(self):
        self.stats = self.service.get_stats()

    def reset_cube(self):
        self.service.reset_cube()
        self.cube_grade_history.clear()
        for k in self.cube_states:
            self.cube_states[k] = {
                "main_grade": "Rare",
                "main_lines": ["▫️ 잠재옵션 없음"] * 3,
            }
        self.stats = self.service.get_stats()
