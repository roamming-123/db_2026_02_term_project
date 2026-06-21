"""
View 계층 — 큐브 강화 탭의 화면 구성과 이벤트 위임만 담당한다.
실제 강화 확률 계산/등급 판정/DB 저장은 모두 state.service(CubeService)에
위임하며, 이 파일은 그 결과를 받아 화면(flet 위젯)에 반영하는 역할만 한다.
"""

import flet as ft

from data.items import CUBE_ITEMS, ITEM_POOL, ITEM_ID_MAP
from data.cube_data import CUBE_POOL, GRADE_THEME
from state.game_state import GameState
from ui.charts import build_cube_chart
from utils.ui_helpers import border


def build_cube_tab(state: GameState, page: ft.Page, shared) -> ft.Column:

    cube_log_lv  = ft.ListView(expand=True, spacing=3)
    chart_holder = ft.Container(
        content=ft.Text("큐브를 사용하면 차트가 업데이트됩니다.", color="grey", size=12)
    )
    cube_emoji_txt = ft.Text(CUBE_POOL[state.cur_cube_type]["emoji"], size=44)

    dd_item = ft.Dropdown(
        options=[ft.dropdown.Option(n) for n in CUBE_ITEMS],
        value=state.cur_cube_item, width=320, label="큐브 강화 아이템",
    )
    dd_type = ft.Dropdown(
        options=[ft.dropdown.Option(k) for k in CUBE_POOL],
        value=state.cur_cube_type, width=200, label="큐브 종류",
    )

    def build_detail_panel(item_name: str) -> ft.Container:
        info = next((i for i in ITEM_POOL if i["name"] == item_name), ITEM_POOL[0])
        s    = state.cube_states[item_name]
        mt   = GRADE_THEME[s["main_grade"]]

        return ft.Container(
            content=ft.Column([
                ft.Text("🛠️ 장비 상세 진단 패널", size=12, color="grey"),
                ft.Container(
                    content=ft.Column([
                        ft.Text(info["emoji"], size=48, text_align=ft.TextAlign.CENTER),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4),
                    padding=12, bgcolor="#1E272C", border_radius=10,
                    border=border("#444"), width=120, height=90,
                ),
                ft.Row([
                    ft.Container(
                        content=ft.Text(f"주잠재: {mt['name']}", color="white", size=11,
                                        weight=ft.FontWeight.BOLD),
                        bgcolor=mt["color"], padding=6, border_radius=5),
                ], alignment=ft.MainAxisAlignment.CENTER, spacing=8),
                ft.Text(f"사용 큐브: {state.stats['total_cube']}개", size=12,
                        weight=ft.FontWeight.BOLD),
                ft.Container(height=1, bgcolor="#333"),
                ft.Text("✨ 기본 잠재옵션", size=12, color="amber",
                        weight=ft.FontWeight.BOLD),
                *[ft.Text(l, size=12, color=mt["color"]) for l in s["main_lines"]],
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=7),
            width=360, height=500, bgcolor="#111", border_radius=10,
            border=border("#333"), padding=14,
        )

    def refresh_detail():
        shared.detail_holder.content = build_detail_panel(state.cur_cube_item)

    shared.refresh_cube_detail = refresh_detail

    def on_item_change(e):
        state.cur_cube_item = e.control.value
        refresh_detail()
        page.update()

    def on_type_change(e):
        state.cur_cube_type = e.control.value
        cube_emoji_txt.value = CUBE_POOL[state.cur_cube_type]["emoji"]
        page.update()

    dd_item.on_select = on_item_change
    dd_type.on_select = on_type_change

    def _log_result(short: str, cube_type: str, result):
        cinfo = CUBE_POOL[cube_type]
        cube_log_lv.controls.insert(0,
            ft.Text(f"{cinfo['emoji']} [{short}] 주잠재 재설정"))

        if result.grade_up:
            cube_log_lv.controls.insert(0, ft.Text(
                f"🔥 [{short}] 주잠재 등급 상승! [{result.old_grade} ➔ {result.new_grade}]",
                color="red", weight=ft.FontWeight.BOLD))
            state.cube_grade_history.append(
                "Rare→Epic"   if result.old_grade == "Rare" else
                "Epic→Unique" if result.old_grade == "Epic" else "Unique→Legend")

    def use_cube(target_legendary=False):
        state.cur_cube_item = dd_item.value
        state.cur_cube_type = dd_type.value
        item_name = state.cur_cube_item
        cube_type = state.cur_cube_type
        s_item    = state.cube_states[item_name]
        short     = item_name.split("(")[0].strip()

        results = state.service.use_cube(
            item_name, cube_type, s_item,
            target_legendary=target_legendary,
        )
        for result in results:
            _log_result(short, cube_type, result)

        state.refresh_stats()
        chart_holder.content = build_cube_chart(state)
        refresh_detail()
        page.update()

    def reset_cube(e):
        state.reset_cube()
        cube_log_lv.controls.clear()
        cube_log_lv.controls.insert(0,
            ft.Text("🔄 큐브 전체 초기화 완료", color="yellow"))
        chart_holder.content = ft.Text(
            "큐브를 사용하면 차트가 업데이트됩니다.", color="grey", size=12)
        refresh_detail()
        page.update()

    shared.detail_holder.content = build_detail_panel(state.cur_cube_item)

    return ft.Column([
        ft.Text("💎 큐브 강화 시각화실", size=15,
                weight=ft.FontWeight.BOLD, color="purple"),
        ft.Container(
            content=ft.Row([
                ft.Column([dd_item], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column([dd_type], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                cube_emoji_txt,
                ft.Column([
                    ft.FilledButton("큐브 1개 사용",
                                    on_click=lambda e: use_cube(False),
                                    style=ft.ButtonStyle(bgcolor="deeporange", color="white")),
                    ft.FilledButton("레전더리까지 난사 (렉 주의)",
                                    on_click=lambda e: use_cube(True),
                                    style=ft.ButtonStyle(bgcolor="purple", color="white")),
                ]),
                ft.FilledButton("전체 초기화", on_click=reset_cube,
                                style=ft.ButtonStyle(bgcolor="#D32F2F", color="white")),
            ], alignment=ft.MainAxisAlignment.SPACE_EVENLY,
               vertical_alignment=ft.CrossAxisAlignment.CENTER),
            padding=10, height=110, bgcolor="#1A1520",
            border_radius=10, border=border("purple"),
        ),
        ft.Container(content=chart_holder, padding=10, bgcolor="#0D0D0D",
                     border_radius=8, border=border("#2a2a2a")),
        ft.Row([
            shared.detail_holder,
            ft.Container(
                content=ft.Column([
                    ft.Text("📋 큐브 강화 로그", size=12, color="grey"),
                    cube_log_lv,
                ]),
                expand=True, height=480, bgcolor="#0A0A0A", padding=10,
                border_radius=10, border=border("#222"),
            ),
        ], spacing=15),
    ], spacing=12)
