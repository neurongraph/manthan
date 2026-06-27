from textual.screen import Screen
from textual.app import ComposeResult
from textual.widgets import Label, Footer, Header

class ExportScreen(Screen):
    def __init__(self, session=None, model=None):
        super().__init__()
    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield Label("Export — coming soon")
        yield Footer()
