import flet as ft


class SharedUI:
    def __init__(self):
        self.detail_holder: ft.Container = ft.Container()
        self.refresh_cube_detail = lambda: None
