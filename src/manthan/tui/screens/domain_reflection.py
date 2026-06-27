from textual.app import ComposeResult
from textual.containers import Horizontal, ScrollableContainer, Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Label, Markdown

from manthan.model import CapabilityModel, Domain
from manthan.sidecar import CapabilityModelSidecar
from manthan.storage import Answer
from manthan.scoring import compute_capability_score


class DomainReflectionScreen(Screen):
    CSS = """
    DomainReflectionScreen { padding: 0; }
    #reflect-box { width: 100%; height: 1fr; padding: 1 4; border: round $primary; }
    #reflect-title { text-style: bold; color: $primary; margin-bottom: 1; width: 100%; }
    #reflect-subtitle { color: $text-muted; margin-bottom: 2; width: 100%; }
    #reflect-content { height: 1fr; margin-bottom: 2; }
    #continue-btn { width: 100%; }
    """

    def __init__(
        self,
        domain: Domain,
        sidecar: CapabilityModelSidecar,
        answers: dict[str, Answer],
        capability_model: CapabilityModel,
    ) -> None:
        super().__init__()
        self._domain = domain
        self._sidecar = sidecar
        self._answers = answers
        self._model = capability_model

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Vertical(id="reflect-box"):
            yield Label(f"Domain Complete: {self._domain.name}", id="reflect-title")
            yield Label("Here is a qualitative reflection on this domain.", id="reflect-subtitle")
            with ScrollableContainer(id="reflect-content"):
                yield Markdown(self._build_reflection())
            with Horizontal():
                yield Button("Continue to Next Domain →", id="continue-btn", variant="primary")
                yield Button("Quit", id="_quit")
        yield Footer()

    def _build_reflection(self) -> str:
        lines: list[str] = []
        strengths: list[str] = []
        emerging: list[str] = []
        gaps: list[str] = []

        for cap_id in self._domain.capabilities:
            cap = self._model.get_capability(cap_id)
            if cap is None:
                continue
            cap_qs = self._sidecar.questions.get(cap_id, [])
            score = compute_capability_score(cap_id, self._answers, cap_qs)
            helper = self._sidecar.capability_helpers.get(cap_id)
            if score >= 75:
                strengths.append(f"**{cap.name}** — solid foundation (score: {score:.0f})")
            elif score >= 45:
                emerging.append(f"**{cap.name}** — developing (score: {score:.0f})")
                if helper:
                    emerging.append(f"  _{helper.coaching.emerging}_")
            else:
                gaps.append(f"**{cap.name}** — needs attention (score: {score:.0f})")
                if helper:
                    gaps.append(f"  _{helper.coaching.low}_")

        if strengths:
            lines.append("### Strengths\n")
            lines.extend(f"- {s}" for s in strengths)
            lines.append("")
        if emerging:
            lines.append("### Emerging\n")
            lines.extend(f"- {e}" for e in emerging)
            lines.append("")
        if gaps:
            lines.append("### Potential Gaps\n")
            lines.extend(f"- {g}" for g in gaps)
            lines.append("")

        if not any([strengths, emerging, gaps]):
            lines.append("*No capability data available for this domain.*")

        return "\n".join(lines)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "continue-btn":
            self.app.pop_screen()
            self.app.start_domain_primer()
