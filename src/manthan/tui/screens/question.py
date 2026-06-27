from __future__ import annotations
from textual.app import ComposeResult
from textual.containers import Horizontal, ScrollableContainer, Vertical
from textual.events import Key
from textual.message import Message
from textual.screen import Screen
from textual.widget import Widget
from textual.widgets import Button, Footer, Header, Label, ProgressBar, Static

from manthan.sidecar import Question
from manthan.storage import Answer


class OptionItem(Widget):
    """Focusable selectable option with a wrapping label."""

    DEFAULT_CSS = """
    OptionItem {
        width: 100%;
        height: auto;
        padding: 0 1;
        margin-bottom: 1;
        border-left: thick transparent;
    }
    OptionItem > Horizontal { height: auto; }
    OptionItem:focus { border-left: thick $primary; }
    OptionItem.active { border-left: thick $primary; }
    OptionItem.active ._sym { color: $primary; }
    OptionItem.active ._text { color: $primary; text-style: bold; }
    ._sym { width: 3; height: auto; }
    ._text { width: 1fr; height: auto; }
    """

    can_focus = True

    class Selected(Message):
        def __init__(self, item: "OptionItem") -> None:
            super().__init__()
            self.item = item

    def __init__(self, text: str, opt_id: str, radio: bool = False) -> None:
        super().__init__(id=f"opt_{opt_id}")
        self._text = text
        self._radio = radio
        self._active = False

    def compose(self) -> ComposeResult:
        with Horizontal():
            yield Static(self._sym(), classes="_sym")
            yield Label(self._text, classes="_text")

    def _sym(self) -> str:
        if self._radio:
            return "◉" if self._active else "○"
        return "☑" if self._active else "☐"

    @property
    def value(self) -> bool:
        return self._active

    def set_active(self, active: bool) -> None:
        self._active = active
        try:
            self.query_one("._sym", Static).update(self._sym())
        except Exception:
            pass
        self.set_class(active, "active")

    def on_click(self) -> None:
        self.post_message(self.Selected(self))

    def on_key(self, event: Key) -> None:
        if event.key in ("space", "enter"):
            event.prevent_default()
            self.post_message(self.Selected(self))


class QuestionAnswered(Message):
    def __init__(self, answer: Answer) -> None:
        super().__init__()
        self.answer = answer


class QuestionScreen(Screen):
    CSS = """
    QuestionScreen { padding: 0; }
    #q-box { width: 100%; height: 1fr; padding: 1 4; border: round $primary; }
    #location { color: $text-muted; margin-bottom: 1; width: 100%; }
    #q-progress { margin-bottom: 2; width: 100%; }
    #q-prompt { text-style: bold; margin-bottom: 1; width: 100%; }
    #q-help { color: $text-muted; margin-bottom: 2; width: 100%; }
    #q-options { height: 1fr; margin-bottom: 2; }
    #btn-row { height: auto; }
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
        is_radio = q.type in ("single_choice", "scenario_choice", "frequency_scale")
        yield Header(show_clock=False)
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
                for opt in q.options:
                    yield OptionItem(opt.text, opt.id, radio=is_radio)
            with Horizontal(id="btn-row"):
                yield Button("Next →", id="next-btn", variant="primary")
                yield Button("Skip", id="skip-btn")
                yield Button("Quit", id="_quit")
        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#q-progress", ProgressBar).advance(self._completed)

    def on_option_item_selected(self, event: OptionItem.Selected) -> None:
        q = self._question
        item = event.item
        if q.type in ("single_choice", "scenario_choice", "frequency_scale"):
            for opt in q.options:
                w = self.query_one(f"#opt_{opt.id}", OptionItem)
                w.set_active(w is item)
        else:
            item.set_active(not item.value)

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
                if self.query_one(f"#opt_{opt.id}", OptionItem).value
            ]
            value: str | list[str] | None = selected
        elif q.type in ("single_choice", "scenario_choice", "frequency_scale"):
            active = next(
                (opt.id for opt in q.options
                 if self.query_one(f"#opt_{opt.id}", OptionItem).value),
                None,
            )
            if active is None:
                self.notify("Please select an option before continuing.", severity="warning")
                return
            value = active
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
