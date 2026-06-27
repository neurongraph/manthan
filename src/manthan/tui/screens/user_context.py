from textual.screen import Screen
from textual.app import ComposeResult
from textual.widgets import Label, Footer, Header

class UserContextScreen(Screen):
    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield Label("User Context — coming soon")
        yield Footer()
