from __future__ import annotations
from pathlib import Path

from textual.app import App
from textual.reactive import reactive

from manthan.config import Config
from manthan.model import CapabilityModel
from manthan.sidecar import CapabilityModelSidecar
from manthan.storage import AssessmentSession, SessionStore, Answer, UserContext
from manthan.scoring import (
    compute_capability_score,
    compute_domain_score,
    compute_overall_level,
    compute_confidence,
    generate_roadmap,
)


class AssessmentFlow:
    def __init__(self, model: CapabilityModel, sidecar: CapabilityModelSidecar) -> None:
        self.model = model
        self.sidecar = sidecar
        self.domain_idx = 0
        self.cap_idx = 0
        self.question_idx = 0

    @property
    def current_domain(self):
        return self.model.domains[self.domain_idx]

    @property
    def current_capability_id(self) -> str:
        return self.current_domain.capabilities[self.cap_idx]

    @property
    def current_questions(self):
        return self.sidecar.questions.get(self.current_capability_id, [])

    @property
    def current_question(self):
        qs = self.current_questions
        return qs[self.question_idx] if self.question_idx < len(qs) else None

    def advance(self) -> str:
        qs = self.current_questions
        if self.question_idx + 1 < len(qs):
            self.question_idx += 1
            return "next_question"
        self.question_idx = 0
        caps = self.current_domain.capabilities
        if self.cap_idx + 1 < len(caps):
            self.cap_idx += 1
            return "next_capability"
        self.cap_idx = 0
        if self.domain_idx + 1 < len(self.model.domains):
            self.domain_idx += 1
            return "next_domain"
        return "complete"

    def progress(self) -> tuple[int, int]:
        total = sum(
            len(self.sidecar.questions.get(cap_id, []))
            for domain in self.model.domains
            for cap_id in domain.capabilities
        )
        completed = 0
        for di, domain in enumerate(self.model.domains):
            for ci, cap_id in enumerate(domain.capabilities):
                cap_qs = self.sidecar.questions.get(cap_id, [])
                if di < self.domain_idx:
                    completed += len(cap_qs)
                elif di == self.domain_idx:
                    if ci < self.cap_idx:
                        completed += len(cap_qs)
                    elif ci == self.cap_idx:
                        completed += self.question_idx
        return completed, total


class ManthanApp(App):
    TITLE = "Manthan"
    CSS_PATH = None
    SCREENS = {}
    BINDINGS = [("ctrl+q", "quit", "Quit")]

    capability_model: CapabilityModel | None = None
    sidecar: CapabilityModelSidecar | None = None
    ollama_available: bool = False
    session: AssessmentSession | None = None
    flow: AssessmentFlow | None = None
    store: SessionStore | None = None

    def on_mount(self) -> None:
        config = Config()
        self.store = SessionStore(config.output_dir_path)
        self._register_screens()
        self.run_worker(self._load_model_and_sidecar(), exclusive=False)
        self.push_screen("welcome")

    async def _load_model_and_sidecar(self) -> None:
        from manthan.model import load_capability_model
        from manthan.sidecar import load_sidecar
        config = Config()
        try:
            self.capability_model = load_capability_model(config.capability_model_path)
            self.sidecar = load_sidecar(config.model_sidecar_path)
        except Exception:
            pass

    def _register_screens(self) -> None:
        from manthan.tui.screens.welcome import WelcomeScreen
        from manthan.tui.screens.setup_check import SetupCheckScreen
        from manthan.tui.screens.user_context import UserContextScreen
        from manthan.tui.screens.domain_primer import DomainPrimerScreen
        from manthan.tui.screens.question import QuestionScreen
        from manthan.tui.screens.domain_reflection import DomainReflectionScreen
        from manthan.tui.screens.results import ResultsScreen
        from manthan.tui.screens.roadmap import RoadmapScreen
        from manthan.tui.screens.export import ExportScreen
        from manthan.tui.screens.previous import PreviousScreen
        from manthan.tui.screens.settings import SettingsScreen

        self.install_screen(WelcomeScreen, name="welcome")
        self.install_screen(SetupCheckScreen, name="setup_check")
        self.install_screen(UserContextScreen, name="user_context")
        self.install_screen(PreviousScreen, name="previous")
        self.install_screen(SettingsScreen, name="settings")

    def on_button_pressed(self, event) -> None:
        if getattr(event.button, "id", None) == "_quit":
            self.exit()

    def action_start_new(self) -> None:
        self.push_screen("setup_check")

    def action_resume(self) -> None:
        if not self.store:
            return
        incomplete = self.store.find_incomplete()
        if not incomplete:
            self.notify("No incomplete assessments found.", severity="warning")
            return
        if self.capability_model is None or self.sidecar is None:
            self.notify("Still loading model — try again in a moment.", severity="warning")
            return
        try:
            session = self.store.load(incomplete[0])
            self.action_resume_from_session(session)
        except Exception as e:
            self.notify(f"Could not resume session: {e}", severity="error")

    def action_resume_from_session(self, session: AssessmentSession) -> None:
        if self.capability_model is None or self.sidecar is None:
            self.notify("Model or sidecar not loaded. Start from Setup Check.", severity="error")
            return

        self.session = session
        self.flow = AssessmentFlow(self.capability_model, self.sidecar)
        self.flow.domain_idx = session.current_domain_idx
        self.flow.cap_idx = session.current_capability_idx
        self.flow.question_idx = session.current_question_idx

        self._push_question_screen()

    def advance_flow(self, answer: Answer | None) -> None:
        if self.flow is None or self.session is None:
            return

        if answer:
            self.session.answers[answer.question_id] = answer
            self.session.current_question_idx = self.flow.question_idx
            self.session.current_capability_idx = self.flow.cap_idx
            self.session.current_domain_idx = self.flow.domain_idx
            if self.store:
                self.store.save(self.session)

        result = self.flow.advance()

        if result == "next_question":
            self._push_question_screen()
        elif result == "next_capability":
            self._push_question_screen()
        elif result == "next_domain":
            self._push_domain_reflection_then_primer()
        elif result == "complete":
            self._finalize_assessment()

    def _push_question_screen(self) -> None:
        from manthan.tui.screens.question import QuestionScreen
        q = self.flow.current_question
        if q is None:
            return
        domain = self.flow.current_domain
        cap_id = self.flow.current_capability_id
        cap = self.capability_model.get_capability(cap_id)
        completed, total = self.flow.progress()
        self.push_screen(QuestionScreen(
            question=q,
            domain_name=domain.name,
            capability_name=cap.name if cap else cap_id,
            progress=(completed, total),
        ))

    def _push_domain_reflection_then_primer(self) -> None:
        prev_domain = self.capability_model.domains[self.flow.domain_idx - 1]
        from manthan.tui.screens.domain_reflection import DomainReflectionScreen
        self.push_screen(DomainReflectionScreen(
            domain=prev_domain,
            sidecar=self.sidecar,
            answers=self.session.answers,
            capability_model=self.capability_model,
        ))

    def start_domain_primer(self) -> None:
        from manthan.tui.screens.domain_primer import DomainPrimerScreen
        domain = self.flow.current_domain
        primer = self.sidecar.domain_primers.get(domain.id)
        self.push_screen(DomainPrimerScreen(domain=domain, primer=primer))

    def _finalize_assessment(self) -> None:
        try:
            model = self.capability_model
            sidecar = self.sidecar
            answers = self.session.answers

            for cap in model.capabilities:
                cap_qs = sidecar.questions.get(cap.id, [])
                self.session.capability_scores[cap.id] = compute_capability_score(
                    cap.id, answers, cap_qs
                )

            for domain in model.domains:
                self.session.domain_scores[domain.id] = compute_domain_score(
                    domain, self.session.capability_scores
                )

            all_qs = [q for qs in sidecar.questions.values() for q in qs]
            self.session.confidence = compute_confidence(all_qs, answers)
            level_id, description = compute_overall_level(model, self.session.capability_scores)
            self.session.overall_level = level_id
            self.session.level_description = description

            roadmap_items = generate_roadmap(
                model, self.session.capability_scores, level_id, sidecar.capability_helpers
            )
            self.session.roadmap = [vars(item) for item in roadmap_items]

            from datetime import datetime, timezone
            self.session.completed_at = datetime.now(timezone.utc)
            self.session.status = "completed"
            if self.store:
                self.store.save(self.session)

            from manthan.tui.screens.results import ResultsScreen
            self.push_screen(ResultsScreen(session=self.session, model=model))
        except Exception as e:
            self.notify(f"Error finalizing assessment: {e}", severity="error")


def run_app() -> None:
    app = ManthanApp()
    app.run()
