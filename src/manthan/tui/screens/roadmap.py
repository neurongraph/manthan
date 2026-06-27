from textual.app import ComposeResult
from textual.containers import Horizontal, ScrollableContainer, Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Label, Markdown

from manthan.model import CapabilityModel
from manthan.storage import AssessmentSession


class RoadmapScreen(Screen):
    CSS = """
    RoadmapScreen { padding: 0; }
    #roadmap-box { width: 100%; height: 1fr; padding: 1 4; border: round $primary; }
    #roadmap-title { text-style: bold; color: $primary; margin-bottom: 1; width: 100%; }
    #roadmap-level { color: $text-muted; margin-bottom: 2; width: 100%; }
    #roadmap-content { height: 1fr; margin-bottom: 2; }
    #export-btn { width: 100%; }
    """

    def __init__(self, session: AssessmentSession, model: CapabilityModel) -> None:
        super().__init__()
        self._session = session
        self._model = model

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Vertical(id="roadmap-box"):
            yield Label("Your Learning Roadmap", id="roadmap-title")
            level_desc = self._session.level_description or self._session.overall_level or "Unknown"
            yield Label(f"Current level: {level_desc}", id="roadmap-level")
            with ScrollableContainer(id="roadmap-content"):
                yield Markdown(self._build_roadmap_markdown())
            with Horizontal():
                yield Button("Export Results", id="export-btn", variant="primary")
                yield Button("Quit", id="_quit")
        yield Footer()

    def _build_roadmap_markdown(self) -> str:
        roadmap = self._session.roadmap
        if not roadmap:
            return "*No roadmap items available.*"

        sections: dict[str, list[dict]] = {
            "blocking": [],
            "needs_reinforcement": [],
            "strong": [],
            "stretch": [],
        }
        for item in roadmap:
            status = item.get("status", "stretch")
            sections.setdefault(status, []).append(item)

        lines: list[str] = []

        if sections["blocking"]:
            lines.append("## Blocking — Required for Next Level\n")
            for item in sections["blocking"]:
                lines.append(f"### {item['capability_name']}")
                lines.append(f"*Domain: {item['domain_name']}  |  Current score: {item['current_score']:.0f}/100*\n")
                if item.get("guidance"):
                    lines.append(item["guidance"])
                lines.append("")

        if sections["needs_reinforcement"]:
            lines.append("## Needs Reinforcement — Current Level\n")
            for item in sections["needs_reinforcement"]:
                lines.append(f"### {item['capability_name']}")
                lines.append(f"*Domain: {item['domain_name']}  |  Current score: {item['current_score']:.0f}/100*\n")
                if item.get("guidance"):
                    lines.append(item["guidance"])
                lines.append("")

        if sections["strong"]:
            lines.append("## Strengths — Continue Deepening\n")
            for item in sections["strong"]:
                lines.append(f"- **{item['capability_name']}** ({item['domain_name']}): {item['current_score']:.0f}/100")
            lines.append("")

        if sections["stretch"]:
            lines.append("## Stretch — Future Focus\n")
            for item in sections["stretch"]:
                lines.append(f"- **{item['capability_name']}** ({item['domain_name']})")
            lines.append("")

        if self.app.ollama_available:
            lines.append("\n---\n*Ollama coaching available — deeper guidance can be requested.*")

        return "\n".join(lines)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "export-btn":
            from manthan.tui.screens.export import ExportScreen
            self.app.push_screen(ExportScreen(session=self._session, model=self._model))
