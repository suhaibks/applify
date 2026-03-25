"""Phase 2 planning engine for generating delivery plans from an AppBrief."""

from __future__ import annotations

from dataclasses import dataclass

from .core import AppBrief


@dataclass(frozen=True)
class FeatureTask:
    """A single planned feature item with priority and effort metadata."""

    name: str
    priority: int
    effort: str
    rationale: str


@dataclass(frozen=True)
class Milestone:
    """A milestone grouping related feature tasks."""

    name: str
    objective: str
    tasks: list[FeatureTask]


@dataclass(frozen=True)
class DeliveryPlan:
    """Plan generated from an AppBrief."""

    app_name: str
    audience: str
    problem: str
    milestones: list[Milestone]


KEYWORD_WEIGHTS: dict[str, int] = {
    "auth": 4,
    "login": 4,
    "onboarding": 3,
    "dashboard": 3,
    "analytics": 2,
    "notification": 2,
    "alert": 2,
    "search": 2,
    "sync": 2,
    "export": 1,
}

LOW_EFFORT_KEYWORDS = {"login", "auth", "alerts", "notification", "search", "export"}
HIGH_EFFORT_KEYWORDS = {"analytics", "sync", "recommendation", "ai"}



def generate_plan(brief: AppBrief) -> DeliveryPlan:
    """Generate a deterministic delivery plan from an app brief.

    Phase 2 strategy:
    - Rank features by weighted keyword impact.
    - Split into three milestones: MVP Foundation, Core Value, and Growth & Optimization.
    """

    ranked = _rank_features(brief.core_features)

    m1 = ranked[:2]
    m2 = ranked[2:5]
    m3 = ranked[5:]

    milestones = [
        Milestone(
            name="M1 - MVP Foundation",
            objective="Launch a usable first version with essential capabilities.",
            tasks=m1,
        ),
        Milestone(
            name="M2 - Core Value Expansion",
            objective="Strengthen core workflows and user retention.",
            tasks=m2,
        ),
        Milestone(
            name="M3 - Growth & Optimization",
            objective="Improve scale, insights, and polish.",
            tasks=m3,
        ),
    ]

    return DeliveryPlan(
        app_name=brief.name,
        audience=brief.audience,
        problem=brief.problem,
        milestones=milestones,
    )



def render_plan_markdown(plan: DeliveryPlan) -> str:
    """Render a delivery plan as markdown."""

    lines = [
        f"# Delivery Plan: {plan.app_name}",
        "",
        f"**Audience:** {plan.audience}",
        f"**Problem:** {plan.problem}",
        "",
    ]

    for milestone in plan.milestones:
        lines.extend([
            f"## {milestone.name}",
            milestone.objective,
            "",
        ])
        if not milestone.tasks:
            lines.append("- _No tasks assigned in this phase._")
            lines.append("")
            continue

        for task in milestone.tasks:
            lines.append(
                f"- **{task.name}** (priority {task.priority}, effort: {task.effort}) — {task.rationale}"
            )
        lines.append("")

    return "\n".join(lines).strip() + "\n"



def _rank_features(features: list[str]) -> list[FeatureTask]:
    scored: list[FeatureTask] = []

    for idx, feature in enumerate(features):
        lower = feature.lower()
        weight = 0
        matches: list[str] = []

        for keyword, score in KEYWORD_WEIGHTS.items():
            if keyword in lower:
                weight += score
                matches.append(keyword)

        # Stable fallback weighting by original order to avoid random ordering.
        priority = max(1, 10 - weight - min(idx, 5))

        scored.append(
            FeatureTask(
                name=feature,
                priority=priority,
                effort=_estimate_effort(lower),
                rationale=_build_rationale(matches),
            )
        )

    return sorted(scored, key=lambda task: (task.priority, task.name.lower()))



def _estimate_effort(lower_feature: str) -> str:
    if any(k in lower_feature for k in HIGH_EFFORT_KEYWORDS):
        return "high"
    if any(k in lower_feature for k in LOW_EFFORT_KEYWORDS):
        return "low"
    return "medium"



def _build_rationale(keyword_matches: list[str]) -> str:
    if not keyword_matches:
        return "Prioritized by baseline roadmap order and core feature presence."

    labels = ", ".join(sorted(set(keyword_matches)))
    return f"Prioritized due to impact keywords: {labels}."
