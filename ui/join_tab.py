"""
View 계층 — 인벤토리(JOIN 조회) 탭의 화면 구성만 담당한다.
실제 SQL 실행은 Repository에, 그 호출은 Service(state.service)에
위임한다.
"""

import flet as ft

from state.game_state import GameState
from utils.ui_helpers import border

_HDR_COLS = [
    ("아이템명",           220),
    ("아이템 종류",        100),
    ("현재 등급",          120),
    ("총 큐브 사용횟수",   130),
]


def _make_header() -> ft.Container:
    cells = [
        ft.Container(
            content=ft.Text(label, size=11, color="#90CAF9",
                            weight=ft.FontWeight.BOLD),
            width=w,
            padding=ft.Padding(left=5, top=3, right=5, bottom=3),
        )
        for label, w in _HDR_COLS
    ]
    return ft.Container(
        content=ft.Row(cells, spacing=0),
        bgcolor="#1A237E",
        border_radius=ft.border_radius.BorderRadius(
            top_left=6, top_right=6, bottom_left=0, bottom_right=0),
    )


_GRADE_COLOR = {
    "Rare":      "#9E9E9E",
    "Epic":      "#AA00FF",
    "Unique":    "#FF6F00",
    "Legendary": "#4CAF50",
}


def _make_row(row: tuple, idx: int) -> ft.Container:
    item_name, item_type, grade_name, cube_count = row
    bg = "#0D0D1A" if idx % 2 == 0 else "#111126"
    grade_color = _GRADE_COLOR.get(grade_name or "Rare", "#9E9E9E")

    vals = [
        (str(item_name  or "")[:30], 220, "#E0E0E0"),
        (str(item_type  or "")[:14], 100, "#E0E0E0"),
        (str(grade_name or "Rare"),  120, grade_color),
        (str(cube_count or 0),       130, "#888"),
    ]
    cells = [
        ft.Container(
            content=ft.Text(val, size=12, color=color,
                            weight=ft.FontWeight.BOLD if i == 2 else ft.FontWeight.NORMAL),
            width=w,
            padding=ft.Padding(left=5, top=5, right=5, bottom=5),
        )
        for i, (val, w, color) in enumerate(vals)
    ]
    return ft.Container(content=ft.Row(cells, spacing=0), bgcolor=bg)


def build_join_tab(state: GameState, page: ft.Page):
    result_col = ft.Column(spacing=2, scroll=ft.ScrollMode.AUTO, expand=True)

    def run_join(e=None):
        try:
            rows = state.service.get_inventory_rows()
        except Exception as ex:
            result_col.controls.clear()
            result_col.controls.append(ft.Text(f"쿼리 오류: {ex}", color="red"))
            page.update()
            return

        result_col.controls.clear()
        result_col.controls.append(_make_header())
        for idx, row in enumerate(rows):
            result_col.controls.append(_make_row(row, idx))

        page.update()

    return ft.Column([
        ft.Text("🎒 인벤토리  —  item ⋈ item_grade_history(최신) ⋈ cube_grade",
                size=14, weight=ft.FontWeight.BOLD, color="#29B6F6"),
        ft.Container(
            content=ft.Row([
                ft.FilledButton("🔄 새로고침", on_click=run_join,
                                style=ft.ButtonStyle(bgcolor="#0277BD", color="white")),
            ]),
            padding=12, bgcolor="#0D1B2A", border_radius=10, border=border("#0277BD"),
        ),
        ft.Container(
            content=result_col,
            expand=True, bgcolor="#0A0A0A", padding=10,
            border_radius=10, border=border("#1A1A1A"),
        ),
    ], spacing=12, expand=True), run_join