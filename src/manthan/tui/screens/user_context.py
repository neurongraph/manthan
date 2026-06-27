from textual.app import ComposeResult
from textual.containers import Vertical, Horizontal
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Input, Label, Select


FREQUENCY_OPTIONS = [
    ("Daily — it is part of my core workflow", "daily"),
    ("Several times a week", "several_weekly"),
    ("About once a week", "weekly"),
    ("Occasionally", "occasionally"),
    ("Rarely or never", "rarely"),
]

CONTEXT_OPTIONS = [
    ("Application engineering", "application"),
    ("Platform or infrastructure engineering", "platform"),
    ("Data engineering or ML", "data"),
    ("Architecture and system design", "architecture"),
    ("QA and testing", "qa"),
    ("Other", "other"),
]


class UserContextScreen(Screen):
    CSS = """
    UserContextScreen { padding: 0; }
    #context-box { width: 100%; height: 1fr; padding: 1 4; border: round $primary; }
    #ctx-title { text-style: bold; color: $primary; margin-bottom: 1; width: 100%; }
    .field-label { color: $text-muted; margin-top: 1; width: 100%; }
    Input { width: 100%; margin-bottom: 1; }
    Select { width: 100%; margin-bottom: 1; }
    #btn-row { margin-top: 2; height: auto; }
    #proceed-btn { width: 100%; }
    """

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Vertical(id="context-box"):
            yield Label("About You", id="ctx-title")
            yield Label("Name or alias (used in reports):", classes="field-label")
            yield Input(placeholder="e.g. surjit or anonymous", id="alias")
            yield Label("Current role:", classes="field-label")
            yield Input(placeholder="e.g. Senior Engineer, Tech Lead", id="role")
            yield Label("Years of software engineering experience:", classes="field-label")
            yield Input(placeholder="e.g. 8", id="years", type="integer")
            yield Label("How often do you use AI in your engineering work?", classes="field-label")
            yield Select(FREQUENCY_OPTIONS, id="frequency", prompt="Select frequency...")
            yield Label("Primary engineering context:", classes="field-label")
            yield Select(CONTEXT_OPTIONS, id="eng-context", prompt="Select context...")
            with Horizontal(id="btn-row"):
                yield Button("Continue →", id="proceed-btn", variant="primary")
                yield Button("Quit", id="_quit")
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id != "proceed-btn":
            return

        alias = self.query_one("#alias", Input).value.strip() or "anonymous"
        role = self.query_one("#role", Input).value.strip()
        years_str = self.query_one("#years", Input).value.strip()
        frequency_select = self.query_one("#frequency", Select)
        context_select = self.query_one("#eng-context", Select)

        try:
            years = int(years_str) if years_str else 0
        except ValueError:
            years = 0

        from manthan.storage import AssessmentSession, UserContext
        from manthan.config import Config
        from datetime import datetime, timezone

        config = Config()
        now = datetime.now(timezone.utc)
        assessment_id = now.strftime("%Y%m%d%H%M%S")

        user_ctx = UserContext(
            assessment_id=assessment_id,
            timestamp=now,
            alias=alias,
            role=role,
            years_experience=years,
            ai_usage_frequency=str(frequency_select.value) if frequency_select.value else "",
            engineering_context=str(context_select.value) if context_select.value else "",
        )

        self.app.session = AssessmentSession(
            model_id=self.app.capability_model.model_id,
            model_version=self.app.capability_model.version,
            sidecar_path=config.model_sidecar,
            user_context=user_ctx,
        )

        from manthan.tui.app import AssessmentFlow
        self.app.flow = AssessmentFlow(self.app.capability_model, self.app.sidecar)
        self.app.start_domain_primer()
