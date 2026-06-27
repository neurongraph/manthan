from textual.screen import Screen
from textual.app import ComposeResult
from textual.widgets import Label, Footer, Header

class DomainPrimerScreen(Screen):
    def __init__(self, domain=None, primer=None):
        super().__init__()
    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield Label("Domain Primer — coming soon")
        yield Footer()
