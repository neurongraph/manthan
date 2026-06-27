from __future__ import annotations
from textual.app import ComposeResult
from textual.containers import Center, Horizontal, ScrollableContainer, Vertical
from textual.message import Message
from textual.screen import Screen
from textual.widgets import (
    Button,
    Checkbox,
    Footer,
    Header,
    Label,
    Markdown,
    ProgressBar,
    RadioButton,
    RadioSet,
)

from manthan.sidecar import Question
from manthan.storage import Answer


class QuestionAnswered(Message):
    def __init__(self, answer: Answer) -> None:
        super().__init__()
        self.answer = answer


class QuestionScreen(Screen):
    CSS = """
    QuestionScreen { align: center middle; }
    #q-box { width: 85; max-height: 92%; padding: 2 4; border: round $primary; }
    #location { color: $text-muted; margin-bottom: 1; }
    #q-progress { margin-bottom: 2; }
    #q-prompt { text-style: bold; margin-bottom: 1; }
    #q-help { color: $text-muted; margin-bottom: 2; }
    #q-options { max-height: 25; margin-bottom: 2; }
    Checkbox { margin-bottom: 1; }
    RadioButton { margin-bottom: 1; }
    #btn-row { }
    #next-btn { margin-right: 2; }
    """

    def __init__(
        self,
        question: Question,
        domain_name: str,
        capability_name: str,
        progress: tuple[int, int],
    ) -> None:
        super().__init__()
        self._question = question
        self._domain_name = domain_name
        self._capability_name = capability_name
        self._completed, self._total = progress

    def compose(self) -> ComposeResult:
        q = self._question
        yield Header(show_clock=False)
        with Center():
            with Vertical(id="q-box"):
                yield Label(
                    f"{self._domain_name}  ›  {self._capability_name}",
                    id="location",
                )
                yield ProgressBar(total=self._total, id="q-progress", show_eta=False)
                yield Label(q.prompt, id="q-prompt")
                if q.help_text:
                    yield Label(q.help_text, id="q-help")
                with ScrollableContainer(id="q-options"):
                    if q.type in ("multi_select", "evidence_checklist"):
                        for opt in q.options:
                            yield Checkbox(opt.text, id=f"opt_{opt.id}", value=False)
                    elif q.type in ("single_choice", "scenario_choice", "frequency_scale"):
                        with RadioSet(id="radio-group"):
                            for opt in q.options:
                                yield RadioButton(opt.text, id=f"opt_{opt.id}")
                with Horizontal(id="btn-row"):
                    yield Button("Next →", id="next-btn", variant="primary")
                    yield Button("Skip", id="skip-btn")
        yield Footer()

    def on_mount(self) -> None:
        progress = self.query_one("#q-progress", ProgressBar)
        progress.advance(self._completed)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "next-btn":
            self._submit()
        elif event.button.id == "skip-btn":
            self._skip()

    def _submit(self) -> None:
        q = self._question
        if q.type in ("multi_select", "evidence_checklist"):
            selected = [
                opt.id
                for opt in q.options
                if self.query_one(f"#opt_{opt.id}", Checkbox).value
            ]
            value: str | list[str] | None = selected
        elif q.type in ("single_choice", "scenario_choice", "frequency_scale"):
            radio_set = self.query_one("#radio-group", RadioSet)
            if radio_set.pressed_button is None:
                self.notify("Please select an option before continuing.", severity="warning")
                return
            value = radio_set.pressed_button.id.replace("opt_", "", 1)
        else:
            value = None

        score = self._compute_score(value)
        answer = Answer(
            question_id=q.id,
            capability_id=q.capability_id,
            domain_id=self.app.flow.current_domain.id if self.app.flow else "",
            value=value,
            score=score,
            skipped=False,
        )
        self.app.pop_screen()
        self.app.advance_flow(answer)

    def _skip(self) -> None:
        q = self._question
        answer = Answer(
            question_id=q.id,
            capability_id=q.capability_id,
            domain_id=self.app.flow.current_domain.id if self.app.flow else "",
            value=None,
            score=0.0,
            skipped=True,
        )
        self.app.pop_screen()
        self.app.advance_flow(answer)

    def _compute_score(self, value: str | list[str] | None) -> float:
        q = self._question
        if value is None:
            return 0.0
        if q.type in ("single_choice", "scenario_choice", "frequency_scale"):
            opt = next((o for o in q.options if o.id == value), None)
            return float(opt.score) if opt else 0.0
        if q.type in ("multi_select", "evidence_checklist"):
            selected = set(value)
            return min(100.0, float(sum(o.score for o in q.options if o.id in selected)))
        return 0.0
