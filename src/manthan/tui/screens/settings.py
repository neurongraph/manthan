from textual.app import ComposeResult
from textual.containers import Center, Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Label


class SettingsScreen(Screen):
    CSS = """
    SettingsScreen { align: center middle; }
    #settings-box { width: 70; padding: 2 4; border: round $primary; }
    #settings-title { text-style: bold; color: $primary; margin-bottom: 1; }
    .field-label { color: $text-muted; margin-top: 1; }
    .field-value { margin-bottom: 1; }
    #back-btn { width: 100%; margin-top: 2; }
    """

    def compose(self) -> ComposeResult:
        from manthan.config import Config
        config = Config()
        yield Header(show_clock=False)
        with Center():
            with Vertical(id="settings-box"):
                yield Label("Settings", id="settings-title")
                yield Label("Capability model:", classes="field-label")
                yield Label(config.capability_model, classes="field-value")
                yield Label("Sidecar file:", classes="field-label")
                yield Label(config.model_sidecar, classes="field-value")
                yield Label("Ollama base URL:", classes="field-label")
                yield Label(config.ollama_base_url, classes="field-value")
                yield Label("Ollama model:", classes="field-label")
                yield Label(config.ollama_model, classes="field-value")
                yield Label("Output directory:", classes="field-label")
                yield Label(config.output_dir, classes="field-value")
                yield Label("Edit .env to change settings.", classes="field-label")
                yield Button("← Back", id="back-btn")
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "back-btn":
            self.app.pop_screen()
