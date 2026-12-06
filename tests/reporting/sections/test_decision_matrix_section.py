"""Tests for decision_matrix_section.py"""

from __future__ import annotations

from datetime import date, datetime
from src.analytics.models import (
    ExecutionReport,
    BoardHealth,
    BoardSummary,
    BoardHealthStatus,
    ScoreCorridorSummary,
    DecisionMatrixTask,
    RescheduledTask,
)
from src.reporting.sections.decision_matrix_section import render_decision_matrix_section


def _make_report() -> ExecutionReport:
    """Create a minimal ExecutionReport for testing."""
    board_summary = BoardSummary(
        total_tasks=10,
        active_tasks=5,
        actionable_tasks=5,
        completed_tasks=3,
        cancelled_tasks=2,
        overdue_tasks=0,
        scored_tasks=8,
        unscored_tasks=2,
        total_score=150,
        average_score=18.75,
        score_corridors={
            "21-25": ScoreCorridorSummary(task_count=2, scored_tasks=2, total_score=46),
            "16-20": ScoreCorridorSummary(task_count=3, scored_tasks=3, total_score=54),
            "11-15": ScoreCorridorSummary(task_count=2, scored_tasks=2, total_score=26),
            "6-10": ScoreCorridorSummary(task_count=1, scored_tasks=1, total_score=8),
            "1-5": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
            "0": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
            "no_score": ScoreCorridorSummary(task_count=2, scored_tasks=0, total_score=0),
        },
        sections={},
    )
    
    board_health = BoardHealth(
        total_tasks=10,
        active_tasks=5,
        score_coverage=0.8,
        tag_coverage=0.7,
        analytics_coverage=0.75,
        missing_score=2,
        missing_tag=3,
        orphan_tasks=1,
        sample_orphans=(),
        status=BoardHealthStatus.GOOD,
    )
    
    from src.analytics.models import ExecutiveSummary
    return ExecutionReport(
        schema_version="1.0",
        report_id="test-id",
        analysis_date=date(2026, 1, 15),
        generated_at=datetime(2026, 1, 15, 8, 0, 0),
        board_path="test.md",
        board_health=board_health,
        board_summary=board_summary,
        executive_summary=ExecutiveSummary(summary="Test"),
        decision_matrix=(
            DecisionMatrixTask(
                title="Task 1",
                score=23,
                status="[/]",
                estimated_time="1-2h",
                recommendation="🔴 Already started — continue",
            ),
            DecisionMatrixTask(
                title="Task 2",
                score=18,
                status="[ ]",
                estimated_time="30m",
                recommendation="🟠 High priority",
            ),
            DecisionMatrixTask(
                title="Task 3",
                score=15,
                status="[ ]",
                estimated_time="1h",
                recommendation="🟢 Normal priority",
            ),
        ),
        rescheduled_tasks=(
            RescheduledTask(title="Deferred Task", score=12, new_date=date(2026, 1, 20)),
        ),
    )


def test_render_decision_matrix_section_with_data():
    """Test rendering decision matrix with tasks."""
    report = _make_report()
    
    output = render_decision_matrix_section(report)
    
    assert "## Decision Matrix" in output
    assert "### Top 5 Tasks for Today" in output
    assert "Task 1" in output
    assert "Task 2" in output
    assert "Task 3" in output
    assert "| # | Task | Score | Status | ~Time | Recommendation |" in output
    assert "### Rescheduled Tasks" in output
    assert "Deferred Task" in output
    assert "2026-01-20" in output


def test_render_decision_matrix_section_empty():
    """Test rendering decision matrix with no data."""
    from src.analytics.models import ExecutiveSummary
    report = ExecutionReport(
        schema_version="1.0",
        report_id="test-id",
        analysis_date=date(2026, 1, 15),
        generated_at=datetime(2026, 1, 15, 8, 0, 0),
        board_path="test.md",
        board_health=None,
        board_summary=None,
        executive_summary=ExecutiveSummary(summary="Test"),
    )
    
    output = render_decision_matrix_section(report)
    
    assert "## Decision Matrix" in output
    assert "### Top 5 Tasks for Today" in output
    assert "No task recommendations available" in output
    assert "### Rescheduled Tasks" in output
    assert "No rescheduled tasks" in output