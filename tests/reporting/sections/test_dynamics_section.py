"""Tests for dynamics_section.py"""

from __future__ import annotations

from datetime import date, datetime
from src.analytics.models import (
    ExecutionReport,
    BoardHealth,
    BoardSummary,
    BoardHealthStatus,
    ScoreCorridorSummary,
    DynamicsMetric,
)
from src.reporting.sections.dynamics_section import render_dynamics_section


def _make_report(with_dynamics: bool = True) -> ExecutionReport:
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
    dynamics = ()
    if with_dynamics:
        dynamics = (
            DynamicsMetric(
                metric_name="Active 21-25",
                previous_value="4",
                current_value="5",
                change="+1",
            ),
            DynamicsMetric(
                metric_name="Active 16-20",
                previous_value="9",
                current_value="9",
                change="0",
            ),
            DynamicsMetric(
                metric_name="Completed yesterday",
                previous_value="—",
                current_value="2",
                change="+2",
            ),
            DynamicsMetric(
                metric_name="Inbox",
                previous_value="0",
                current_value="0",
                change="0",
            ),
        )
    
    return ExecutionReport(
        schema_version="1.0",
        report_id="test-id",
        analysis_date=date(2026, 1, 15),
        generated_at=datetime(2026, 1, 15, 8, 0, 0),
        board_path="test.md",
        board_health=board_health,
        board_summary=board_summary,
        executive_summary=ExecutiveSummary(summary="Test"),
        dynamics=dynamics,
    )


def test_render_dynamics_section_with_data():
    """Test rendering dynamics with comparison data."""
    report = _make_report(with_dynamics=True)
    
    output = render_dynamics_section(report)
    
    assert "## Dynamics" in output
    assert "### Comparison with Previous Day" in output
    assert "| Metric | Previous | Current | Change |" in output
    assert "Active 21-25" in output
    assert "📈 +1" in output
    assert "➡️ 0" in output


def test_render_dynamics_section_no_data():
    """Test rendering dynamics without comparison data."""
    report = _make_report(with_dynamics=False)
    
    output = render_dynamics_section(report)
    
    assert "## Dynamics" in output
    assert "### Comparison with Previous Day" in output
    assert "No comparison data available" in output