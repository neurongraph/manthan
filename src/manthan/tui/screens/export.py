from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Label

from manthan.model import CapabilityModel
from manthan.storage import AssessmentSession


class ExportScreen(Screen):
    CSS = """
    ExportScreen { padding: 0; }
    #export-box { width: 100%; height: 1fr; padding: 1 4; border: round $primary; }
    #export-title { text-style: bold; color: $primary; margin-bottom: 1; width: 100%; }
    #export-desc { color: $text-muted; margin-bottom: 2; width: 100%; }
    .export-result { color: $success; margin-bottom: 1; width: 100%; }
    .export-error { color: $error; margin-bottom: 1; width: 100%; }
    Button { width: 100%; margin-bottom: 1; }
    """

    def __init__(self, session: AssessmentSession, model: CapabilityModel) -> None:
        super().__init__()
        self._session = session
        self._model = model

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Vertical(id="export-box"):
            yield Label("Export Results", id="export-title")
            yield Label("Choose which outputs to generate:", id="export-desc")
            yield Button("Export All (JSON + CSV + Excel + Report + Chart)", id="all-btn", variant="primary")
            yield Button("Export CSV only", id="csv-btn")
            yield Button("Export Report + Chart", id="report-btn")
            with Horizontal():
                yield Button("← Back", id="back-btn")
                yield Button("Quit", id="_quit")
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            case "all-btn":
                self._run_exports(json=True, csv=True, excel=True, report=True, chart=True)
            case "csv-btn":
                self._run_exports(csv=True)
            case "report-btn":
                self._run_exports(report=True, chart=True)
            case "back-btn":
                self.app.pop_screen()

    def _run_exports(self, json=False, csv=False, excel=False, report=False, chart=False) -> None:
        from manthan.config import Config
        from manthan.sidecar import load_sidecar
        from manthan.exports import export_json, export_answers_csv, export_scores_csv, export_excel
        from manthan.report import generate_markdown_report
        from manthan.charts import generate_radar_chart
        from pathlib import Path

        config = Config()
        alias = self._session.user_context.alias if self._session.user_context else "unknown"
        ts = self._session.started_at.strftime("%Y-%m-%d_%H%M")
        out_dir = config.output_dir_path / "assessments" / f"{ts}_{alias}"

        box = self.query_one("#export-box")
        sidecar = None
        if csv or excel or report:
            try:
                sidecar = load_sidecar(config.model_sidecar_path)
            except Exception as e:
                box.mount(Label(f"✗ Could not load sidecar: {e}", classes="export-error"))
                return

        try:
            if json:
                p = export_json(self._session, out_dir)
                box.mount(Label(f"✓ {p}", classes="export-result"))
            if csv and sidecar:
                p = export_answers_csv(self._session, self._model, sidecar, out_dir)
                box.mount(Label(f"✓ {p}", classes="export-result"))
                p = export_scores_csv(self._session, self._model, out_dir)
                box.mount(Label(f"✓ {p}", classes="export-result"))
            if excel and sidecar:
                p = export_excel(self._session, self._model, sidecar, out_dir)
                box.mount(Label(f"✓ {p}", classes="export-result"))
            if report and sidecar:
                p = generate_markdown_report(self._session, self._model, sidecar, out_dir)
                box.mount(Label(f"✓ {p}", classes="export-result"))
            if chart:
                p = generate_radar_chart(self._session, self._model, out_dir)
                box.mount(Label(f"✓ {p}", classes="export-result"))
        except Exception as e:
            box.mount(Label(f"✗ Export failed: {e}", classes="export-error"))
