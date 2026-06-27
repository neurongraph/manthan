from textual.app import ComposeResult
from textual.containers import Horizontal, ScrollableContainer, Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Label, Markdown

from manthan.model import Domain
from manthan.sidecar import DomainPrimer


class DomainPrimerScreen(Screen):
    CSS = """
    DomainPrimerScreen { padding: 0; }
    #primer-box { width: 100%; height: 1fr; padding: 1 4; border: round $primary; }
    #domain-label { text-style: bold; color: $text-muted; margin-bottom: 0; width: 100%; }
    #domain-title { text-style: bold; color: $primary; margin-bottom: 1; width: 100%; }
    #primer-content { height: 1fr; margin-bottom: 2; }
    Label { width: 100%; }
    #continue-btn { width: 100%; }
    """

    def __init__(self, domain: Domain, primer: DomainPrimer | None) -> None:
        super().__init__()
        self._domain = domain
        self._primer = primer

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Vertical(id="primer-box"):
            yield Label("Domain", id="domain-label")
            yield Label(self._domain.name, id="domain-title")
            with ScrollableContainer(id="primer-content"):
                if self._primer:
                    content = (
                        f"**What it means:** {self._primer.what_it_means}\n\n"
                        f"**Why it matters:** {self._primer.why_it_matters}\n\n"
                        f"**Primary concern:** {self._domain.primary_concern}\n\n"
                        "**Examples:**\n"
                        + "\n".join(f"- {e}" for e in self._primer.examples)
                    )
                    yield Markdown(content)
                else:
                    yield Label(f"{self._domain.description}\n\nPrimary concern: {self._domain.primary_concern}")
            with Horizontal():
                yield Button("Start Questions →", id="continue-btn", variant="primary")
                yield Button("Quit", id="_quit")
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "continue-btn":
            self.app.pop_screen()
            self.app._push_question_screen()
