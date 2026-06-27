from textual.screen import Screen
from textual.app import ComposeResult
from textual.widgets import Label, Footer, Header

class PreviousScreen(Screen):
    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield Label("Previous Assessments — coming soon")
        yield Footer()
