import flet as ft


def border(color: str, w: int = 1) -> ft.Border:
    """4면 동일한 BorderSide를 가진 Border를 반환한다."""
    s = ft.BorderSide(w, color)
    return ft.Border(s, s, s, s)
