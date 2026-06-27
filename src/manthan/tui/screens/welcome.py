from textual.app import ComposeResult
from textual.containers import Center, Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Label


class WelcomeScreen(Screen):
    CSS = """
    WelcomeScreen {
        align: center middle;
    }
    #welcome-box {
        width: 60;
        padding: 2 4;
        border: round $primary;
    }
    #title {
        text-style: bold;
        text-align: center;
        color: $primary;
        margin-bottom: 1;
    }
    #subtitle {
        text-align: center;
        color: $text-muted;
        margin-bottom: 2;
    }
    #description {
        text-align: center;
        margin-bottom: 2;
    }
    Button {
        width: 100%;
        margin-bottom: 1;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Center():
            with Vertical(id="welcome-box"):
                yield Label("Manthan", id="title")
                yield Label("AI Engineering Maturity Self-Assessment", id="subtitle")
                yield Label(
                    "A 60-minute coach-led assessment of your AI engineering capabilities.\n"
                    "Results are stored locally.",
                    id="description",
                )
                yield Button("Start New Assessment", id="start", variant="primary")
                yield Button("Resume Assessment", id="resume")
                yield Button("View Previous Reports", id="previous")
                yield Button("Settings", id="settings")
        yield Footer()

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
