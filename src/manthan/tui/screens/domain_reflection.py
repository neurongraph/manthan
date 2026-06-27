from textual.screen import Screen
from textual.app import ComposeResult
from textual.widgets import Label, Footer, Header

class DomainReflectionScreen(Screen):
    def __init__(self, domain=None, sidecar=None, answers=None, capability_model=None):
        super().__init__()
    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield Label("Domain Reflection — coming soon")
        yield Footer()
