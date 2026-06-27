from textual.app import ComposeResult
from textual.containers import Center, ScrollableContainer, Vertical
from textual.screen import Screen
from textual.widgets import Button, DataTable, Footer, Header, Label

from manthan.storage import SessionStore, AssessmentSession


class PreviousScreen(Screen):
    CSS = """
    PreviousScreen { align: center middle; }
    #prev-box { width: 85; max-height: 90%; padding: 2 4; border: round $primary; }
    #prev-title { text-style: bold; color: $primary; margin-bottom: 1; }
    #sessions-scroll { max-height: 35; margin-bottom: 2; }
    #back-btn { width: 100%; }
    """

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Center():
            with Vertical(id="prev-box"):
                yield Label("Previous Assessments", id="prev-title")
                with ScrollableContainer(id="sessions-scroll"):
                    yield self._build_table()
                yield Button("← Back", id="back-btn")
        yield Footer()

    def _build_table(self) -> DataTable:
        table = DataTable(id="sessions-table")
        table.cursor_type = "row"
        table.add_columns("Date", "Alias", "Level", "Status", "Path")

        store: SessionStore = self.app.store
        if store is None:
            return table

        for path in store.list_sessions():
            try:
                session = store.load(path)
                alias = session.user_context.alias if session.user_context else "unknown"
                date = session.started_at.strftime("%Y-%m-%d %H:%M")
                level = session.overall_level or "—"
                status = session.status
                table.add_row(date, alias, level, status, str(path), key=str(path))
            except Exception:
                pass
        return table

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        path_str = str(event.row_key.value)
        from pathlib import Path
        store: SessionStore = self.app.store
        try:
            session = store.load(Path(path_str))
            if session.status == "completed":
                from manthan.tui.screens.results import ResultsScreen
                self.app.push_screen(ResultsScreen(session=session, model=self.app.capability_model))
            else:
                self.app.pop_screen()
                self.app.action_resume_from_session(session)
        except Exception as e:
            self.notify(f"Could not load session: {e}", severity="error")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "back-btn":
            self.app.pop_screen()
