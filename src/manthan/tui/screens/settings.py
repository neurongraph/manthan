from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Label


class SettingsScreen(Screen):
    CSS = """
    SettingsScreen { padding: 0; }
    #settings-box { width: 100%; height: 1fr; padding: 1 4; border: round $primary; }
    #settings-title { text-style: bold; color: $primary; margin-bottom: 1; width: 100%; }
    .field-label { color: $text-muted; margin-top: 1; width: 100%; }
    .field-value { margin-bottom: 1; width: 100%; }
    #back-btn { width: 100%; margin-top: 2; }
    """

    def compose(self) -> ComposeResult:
        from manthan.config import Config
        config = Config()
        yield Header(show_clock=False)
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
            with Horizontal():
                yield Button("← Back", id="back-btn")
                yield Button("Quit", id="_quit")
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "back-btn":
            self.app.pop_screen()
