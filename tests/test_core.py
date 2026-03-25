import pytest

from applify.core import parse_idea


def test_parse_idea_extracts_key_fields_from_natural_language():
    brief = parse_idea(
        "Focus Flow is an app for students that helps manage assignments, with reminders, calendar sync, and progress tracking."
    )

    assert brief.name == "Focus Flow"
    assert brief.audience.startswith("students")
    assert "manage assignments" in brief.problem.lower()
    assert brief.core_features == ["reminders", "calendar sync", "progress tracking"]


def test_parse_idea_supports_sectioned_input():
    brief = parse_idea(
        """
        Name: Pantry Pilot
        Audience: busy families
        Problem: planning meals without wasting groceries
        Features: recipe suggestions, grocery sync, leftovers tracker
        """
    )

    assert brief.name == "Pantry Pilot"
    assert brief.audience == "busy families"
    assert brief.problem == "planning meals without wasting groceries"
    assert brief.core_features == ["recipe suggestions", "grocery sync", "leftovers tracker"]


def test_parse_idea_uses_defaults_when_clues_missing():
    brief = parse_idea("small utility")

    assert brief.name == "New App"
    assert brief.audience == "general users"
    assert brief.problem == "an identified user pain point"
    assert len(brief.core_features) == 3


def test_parse_idea_deduplicates_and_limits_features():
    brief = parse_idea("App for creators with upload, upload, analytics, alerts, exports, comments, search, sharing")

    assert brief.core_features == ["upload", "analytics", "alerts", "exports", "comments", "search", "sharing"]


def test_parse_idea_rejects_empty_values():
    with pytest.raises(ValueError):
        parse_idea("   ")
