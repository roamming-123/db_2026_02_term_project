import flet as ft
from state.game_state import GameState


def build_cube_chart(state: GameState) -> ft.Container:
    gc = {"Rare→Epic": 0, "Epic→Unique": 0, "Unique→Legend": 0}
    for g in state.cube_grade_history:
        if g in gc:
            gc[g] += 1
    total  = sum(gc.values()) or 1
    colors = {
        "Rare→Epic":     "#9C27B0",
        "Epic→Unique":   "#FF9800",
        "Unique→Legend": "#4CAF50",
    }
    rows = [ft.Text("📊 큐브 등급업 현황 (누적)", size=11, color="grey")]
    for label, cnt in gc.items():
        pct = cnt / total
        rows.append(ft.Row([
            ft.Text(label, size=11, color="#ccc", width=115),
            ft.Stack([
                ft.Container(width=210, height=22, bgcolor="#222", border_radius=4),
                ft.Container(width=max(int(pct * 210), 4), height=22,
                             bgcolor=colors[label], border_radius=4),
            ]),
            ft.Text(f"{cnt}회", size=11, color="white", width=45),
        ], spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER))
    return ft.Container(
        content=ft.Column(rows, spacing=6),
        padding=10, bgcolor="#111", border_radius=8,
    )
