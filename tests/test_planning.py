from applify.core import parse_idea
from applify.planning import generate_plan, render_plan_markdown


def test_generate_plan_creates_three_milestones():
    brief = parse_idea(
        "Focus Flow is an app for students that helps manage assignments, with login, dashboard, analytics, alerts, search"
    )

    plan = generate_plan(brief)

    assert len(plan.milestones) == 3
    assert plan.milestones[0].name.startswith("M1")
    assert plan.milestones[1].name.startswith("M2")
    assert plan.milestones[2].name.startswith("M3")


def test_generate_plan_orders_higher_impact_features_earlier():
    brief = parse_idea("Name: Planner Pro\nFeatures: export, analytics, login")
    plan = generate_plan(brief)

    all_tasks = [task for milestone in plan.milestones for task in milestone.tasks]
    names = [task.name for task in all_tasks]

    assert names.index("login") < names.index("analytics")
    assert names.index("analytics") < names.index("export")


def test_render_plan_markdown_contains_sections_and_tasks():
    brief = parse_idea("Name: Pantry Pilot\nFeatures: grocery sync, alerts, search")
    plan = generate_plan(brief)
    doc = render_plan_markdown(plan)

    assert "# Delivery Plan: Pantry Pilot" in doc
    assert "## M1 - MVP Foundation" in doc
    assert "priority" in doc
    assert "effort" in doc
