from textual.screen import Screen
from textual.app import ComposeResult
from textual.widgets import Label, Footer, Header

class QuestionScreen(Screen):
    def __init__(self, question=None, domain_name="", capability_name="", progress=(0,1)):
        super().__init__()
    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield Label("Question — coming soon")
        yield Footer()
