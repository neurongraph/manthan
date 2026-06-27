from __future__ import annotations
from pathlib import Path
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from manthan.model import CapabilityModel
from manthan.storage import AssessmentSession


def generate_radar_chart(
    session: AssessmentSession,
    model: CapabilityModel,
    output_dir: Path,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)

    labels = [d.name for d in model.domains]
    scores = [session.domain_scores.get(d.id, 0.0) for d in model.domains]
    N = len(labels)

    angles = [n / float(N) * 2 * math.pi for n in range(N)]
    angles += angles[:1]
    scores_plot = scores + scores[:1]

    fig, ax = plt.subplots(figsize=(7, 7), subplot_kw={"polar": True})
    ax.set_theta_offset(math.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, size=9)
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(["20", "40", "60", "80", "100"], size=7)
    ax.plot(angles, scores_plot, linewidth=2, linestyle="solid", color="#4A90E2")
    ax.fill(angles, scores_plot, alpha=0.25, color="#4A90E2")

    alias = session.user_context.alias if session.user_context else "unknown"
    level = session.level_description or session.overall_level or ""
    ax.set_title(f"AI Engineering Maturity\n{alias}  |  {level}", size=11, pad=20)

    path = output_dir / "radar_chart.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path
