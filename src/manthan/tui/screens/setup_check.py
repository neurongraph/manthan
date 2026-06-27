from textual.app import ComposeResult
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Label, LoadingIndicator


class SetupCheckScreen(Screen):
    CSS = """
    SetupCheckScreen { padding: 0; }
    #check-box { width: 100%; height: 1fr; padding: 1 4; border: round $primary; }
    #check-title { text-style: bold; color: $primary; margin-bottom: 1; width: 100%; }
    .check-item { margin-bottom: 1; width: 100%; }
    .check-ok { color: $success; }
    .check-warn { color: $warning; }
    .check-fail { color: $error; }
    #error-detail { color: $error; margin-top: 1; width: 100%; }
    #proceed-btn { margin-top: 2; width: 100%; }
    """

    def __init__(self) -> None:
        super().__init__()
        self._checks: list[tuple[str, bool, str]] = []

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Vertical(id="check-box"):
            yield Label("Setup Check", id="check-title")
            yield LoadingIndicator(id="spinner")
        yield Footer()

    def on_mount(self) -> None:
        self.run_worker(self._run_checks(), exclusive=True)

    async def _run_checks(self) -> None:
        from manthan.config import Config
        from manthan.model import load_capability_model
        from manthan.sidecar import load_sidecar, validate_sidecar_compatibility
        from manthan.ollama_client import OllamaClient

        config = Config()
        errors: list[str] = []

        self._checks = []

        try:
            model = load_capability_model(config.capability_model_path)
            self._checks.append(("Capability model loaded", True, config.capability_model))
        except FileNotFoundError:
            self._checks.append(("Capability model", False, f"Not found: {config.capability_model}"))
            errors.append(f"Capability model not found: {config.capability_model}")
            model = None

        if model:
            try:
                sidecar = load_sidecar(config.model_sidecar_path)
                errs = validate_sidecar_compatibility(
                    sidecar, model.model_id, model.version, model.all_capability_ids()
                )
                if errs:
                    self._checks.append(("Sidecar compatible", False, errs[0]))
                    errors.extend(errs)
                else:
                    self._checks.append(("Sidecar loaded and compatible", True, config.model_sidecar))
                    self.app.sidecar = sidecar
            except FileNotFoundError:
                self._checks.append(("Sidecar", False, f"Not found: {config.model_sidecar}"))
                errors.append(
                    "Sidecar missing. Run: uv run manthan --prepare"
                )

        client = OllamaClient(config.ollama_base_url, config.ollama_model)
        if client.check_health():
            if client.model_available():
                self._checks.append(("Ollama model available", True, config.ollama_model))
                self.app.ollama_available = True
            else:
                self._checks.append(("Ollama model", False, f"'{config.ollama_model}' not pulled"))
                self.app.ollama_available = False
        else:
            self._checks.append(("Ollama", False, f"Not reachable at {config.ollama_base_url}"))
            self.app.ollama_available = False

        if model:
            self.app.capability_model = model

        self._render_results(errors)

    def _render_results(self, errors: list[str]) -> None:
        box = self.query_one("#check-box")
        box.query_one(LoadingIndicator).remove()

        for label_text, ok, detail in self._checks:
            status = "✓" if ok else "✗"
            css_class = "check-ok" if ok else "check-fail"
            box.mount(Label(f"{status}  {label_text}: {detail}", classes=f"check-item {css_class}"))

        if not self.app.ollama_available:
            box.mount(Label(
                "ℹ Ollama unavailable — coaching will use static sidecar guidance.",
                classes="check-item check-warn",
            ))

        fatal = [e for e in errors if "missing" in e.lower() or "not found" in e.lower()]
        if fatal:
            box.mount(Label("\n".join(fatal), id="error-detail"))
        else:
            box.mount(Button("Continue →", id="proceed-btn", variant="primary"))
        box.mount(Button("Quit", id="_quit"))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "proceed-btn":
            self.app.push_screen("user_context")
        # _quit handled by ManthanApp.on_button_pressed
