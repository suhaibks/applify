# Applify

Applify helps turn rough product ideas into implementation-ready app briefs.

## Development Phases

- **Phase 1 (implemented): Foundation + Idea Intake**
  - Project scaffolding and test harness
  - Core domain model for app briefs
  - Input parser for both free-form and sectioned ideas (`Name:`, `Audience:`, `Problem:`, `Features:`)
- **Phase 2 (implemented): Planning Engine**
  - Milestone generation
  - Deterministic feature prioritization
  - Markdown delivery-plan rendering
- **Phase 3 (planned): Delivery Outputs**
  - Export to markdown and JSON
  - Optional integrations

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
pytest
```

## Example idea formats

### Natural language

```text
Focus Flow is an app for students that helps manage assignments, with reminders, calendar sync, and progress tracking.
```

### Sectioned

```text
Name: Pantry Pilot
Audience: busy families
Problem: planning meals without wasting groceries
Features: recipe suggestions, grocery sync, leftovers tracker
```

## Phase 2 usage

```python
from applify import parse_idea, generate_plan, render_plan_markdown

brief = parse_idea("Name: Focus Flow\nAudience: students\nProblem: missed assignments\nFeatures: login, dashboard, analytics, alerts")
plan = generate_plan(brief)
print(render_plan_markdown(plan))
```
