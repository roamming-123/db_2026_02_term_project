"""
Controller 계층 — main.py

애플리케이션 진입점이자 Controller. 사용자의 화면 전환/탭 클릭 같은
최상위 이벤트를 처리하고, Repository → Service → GameState를 생성해
View(ui/*)에 주입한다. 비즈니스 로직이나 SQL은 직접 다루지 않는다.
"""

import flet as ft

from repository import CubeRepository, build_database_manager
from service.cube_service import CubeService
from state.game_state import GameState
from ui.cube_tab import build_cube_tab
from ui.join_tab import build_join_tab
from ui.shared_ui import SharedUI


def main(page: ft.Page):
    page.title        = "🍁 메이플 큐브 시뮬레이터"
    page.theme_mode   = ft.ThemeMode.DARK
    page.bgcolor      = "#0A0A0A"
    page.padding      = 0
    page.window.width  = 1280
    page.window.height = 860

    #region 계층 조립 (DatabaseManager → Repository → Service → GameState)
    db_manager = build_database_manager()
    repo       = CubeRepository(db_manager)
    service    = CubeService(repo)
    service.init_db()

    state  = GameState(service)
    shared = SharedUI()
    #endregion

    #region View 구성 (큐브 탭 / JOIN 탭)
    cube_content              = build_cube_tab(state, page, shared)
    join_content, run_join_fn = build_join_tab(state, page)

    cube_view = ft.Container(cube_content, padding=12, expand=True, visible=True)
    join_view = ft.Container(join_content, padding=12, expand=True, visible=False)
    #endregion

    #region 탭 전환 로직
    def switch_tab(idx: int):
        cube_view.visible = (idx == 0)
        join_view.visible = (idx == 1)
        btn_cube.style = ft.ButtonStyle(
            bgcolor="#6200EA" if idx == 0 else "#222",
            color="white",
        )
        btn_join.style = ft.ButtonStyle(
            bgcolor="#0277BD" if idx == 1 else "#222",
            color="white",
        )
        if idx == 1:
            run_join_fn()
        page.update()
    #endregion

    #region 탭 버튼
    btn_cube = ft.FilledButton(
        "💎 큐브 강화",
        on_click=lambda e: switch_tab(0),
        style=ft.ButtonStyle(bgcolor="#6200EA", color="white"),
    )
    btn_join = ft.FilledButton(
        "🔗 JOIN 조회",
        on_click=lambda e: switch_tab(1),
        style=ft.ButtonStyle(bgcolor="#222", color="white"),
    )

    tab_bar = ft.Container(
        content=ft.Row([btn_cube, btn_join], spacing=8),
        padding=ft.Padding(left=16, top=10, right=0, bottom=10),
        bgcolor="#111",
    )
    #endregion

    #region 페이지 레이아웃
    page.add(
        tab_bar,
        ft.Container(
            content=ft.Stack([cube_view, join_view]),
            expand=True,
        )
    )
    #endregion


ft.run(main)
