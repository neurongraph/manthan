from textual.app import ComposeResult
from textual.containers import Center, ScrollableContainer, Vertical, Horizontal
from textual.screen import Screen
from textual.widgets import Button, DataTable, Footer, Header, Label

from manthan.model import CapabilityModel
from manthan.storage import AssessmentSession


class ResultsScreen(Screen):
    CSS = """
    ResultsScreen { align: center middle; }
    #results-box { width: 90; max-height: 92%; padding: 2 4; border: round $primary; }
    #results-title { text-style: bold; color: $primary; margin-bottom: 0; }
    #level-label { text-style: bold; margin-bottom: 1; }
    #confidence-label { color: $text-muted; margin-bottom: 2; }
    #scores-scroll { max-height: 35; margin-bottom: 2; }
    DataTable { margin-bottom: 1; }
    #btn-row { margin-top: 1; }
    #roadmap-btn { margin-right: 2; }
    """

    def __init__(self, session: AssessmentSession, model: CapabilityModel) -> None:
        super().__init__()
        self._session = session
        self._model = model

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Center():
            with Vertical(id="results-box"):
                yield Label("Assessment Complete", id="results-title")
                level_desc = self._session.level_description or self._session.overall_level or "Unknown"
                yield Label(f"Overall Maturity: {level_desc}", id="level-label")
                yield Label(f"Confidence: {self._session.confidence or 'unknown'}", id="confidence-label")
                with ScrollableContainer(id="scores-scroll"):
                    yield self._build_domain_table()
                    yield Label("")
                    yield self._build_capability_table()
                with Horizontal(id="btn-row"):
                    yield Button("View Roadmap →", id="roadmap-btn", variant="primary")
                    yield Button("Export Results", id="export-btn")
        yield Footer()

    def _build_domain_table(self) -> DataTable:
        table = DataTable(id="domain-table")
        table.add_columns("Domain", "Score")
        for domain in self._model.domains:
            score = self._session.domain_scores.get(domain.id, 0.0)
            bar = self._score_bar(score)
            table.add_row(domain.name, f"{score:.0f}/100  {bar}")
        return table

    def _build_capability_table(self) -> DataTable:
        table = DataTable(id="cap-table")
        table.add_columns("Capability", "Domain", "Score")
        for cap in self._model.capabilities:
            score = self._session.capability_scores.get(cap.id, 0.0)
            domain = self._model.get_domain(cap.domain_id)
            domain_name = domain.name if domain else cap.domain_id
            table.add_row(cap.name, domain_name, f"{score:.0f}/100")
        return table

    @staticmethod
    def _score_bar(score: float) -> str:
        filled = int(score / 10)
        return "█" * filled + "░" * (10 - filled)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "roadmap-btn":
            from manthan.tui.screens.roadmap import RoadmapScreen
            self.app.push_screen(RoadmapScreen(session=self._session, model=self._model))
        elif event.button.id == "export-btn":
            from manthan.tui.screens.export import ExportScreen
            self.app.push_screen(ExportScreen(session=self._session, model=self._model))
