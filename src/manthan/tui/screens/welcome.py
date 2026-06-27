from textual.app import ComposeResult
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Label


class WelcomeScreen(Screen):
    CSS = """
    WelcomeScreen { padding: 0; }
    #welcome-box { width: 100%; height: 1fr; padding: 2 4; border: round $primary; }
    #title { text-style: bold; text-align: center; color: $primary; margin-bottom: 1; width: 100%; }
    #subtitle { text-align: center; color: $text-muted; margin-bottom: 2; width: 100%; }
    #description { text-align: center; margin-bottom: 2; width: 100%; }
    #resume-banner { text-align: center; color: $warning; margin-bottom: 1; width: 100%; }
    Button { width: 100%; margin-bottom: 1; }
    """

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Vertical(id="welcome-box"):
            yield Label("Manthan", id="title")
            yield Label("AI Engineering Maturity Self-Assessment", id="subtitle")
            yield Label(
                "A 60-minute coach-led assessment of your AI engineering capabilities.\n"
                "Results are stored locally.",
                id="description",
            )
            yield Label("", id="resume-banner")
            yield Button("Start New Assessment", id="start", variant="primary")
            yield Button("Resume Assessment", id="resume")
            yield Button("View Previous Reports", id="previous")
            yield Button("Settings", id="settings")
            yield Button("Quit", id="_quit")
        yield Footer()

    def on_mount(self) -> None:
        store = self.app.store
        if store:
            incomplete = store.find_incomplete()
            if incomplete:
                try:
                    session = store.load(incomplete[0])
                    alias = session.user_context.alias if session.user_context else "unknown"
                    date = session.started_at.strftime("%Y-%m-%d %H:%M")
                    self.query_one("#resume-banner", Label).update(
                        f"In-progress session found ({alias}, {date})"
                    )
                    self.query_one("#resume", Button).variant = "primary"
                    self.query_one("#start", Button).variant = "default"
                except Exception:
                    pass

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            case "start":
                self.app.action_start_new()
            case "resume":
                self.app.action_resume()
            case "previous":
                self.app.push_screen("previous")
            case "settings":
                self.app.push_screen("settings")
