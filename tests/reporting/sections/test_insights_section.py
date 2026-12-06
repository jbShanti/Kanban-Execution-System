"""Tests for insights_section.py"""

from __future__ import annotations

from datetime import date, datetime
from src.analytics.models import (
    ExecutionReport,
    BoardHealth,
    BoardSummary,
    BoardHealthStatus,
    ScoreCorridorSummary,
    SectionSummary,
    Insight,
)
from src.reporting.sections.insights_section import render_insights_section


def _make_report(insights: tuple = ()) -> ExecutionReport:
    """Create a minimal ExecutionReport for testing."""
    inbox_section = SectionSummary(
        total_tasks=0,
        active_tasks=0,
        actionable_tasks=0,
        completed_tasks=0,
        cancelled_tasks=0,
        scored_tasks=0,
        total_score=0,
    )
    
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
            "21-25": ScoreCorridorSummary(task_count=4, scored_tasks=4, total_score=92),
            "16-20": ScoreCorridorSummary(task_count=3, scored_tasks=3, total_score=54),
            "11-15": ScoreCorridorSummary(task_count=2, scored_tasks=2, total_score=26),
            "6-10": ScoreCorridorSummary(task_count=1, scored_tasks=1, total_score=8),
            "1-5": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
            "0": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
            "no_score": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
        },
        sections={"Inbox": inbox_section},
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
        insights=insights,
    )


def test_render_insights_section_with_data():
    """Test rendering insights with data."""
    insights = (
        Insight(number=1, emoji="🏆", text="Inbox пуст, все коридоры здоровы — система в лучшей форме."),
        Insight(number=2, emoji="⚠️", text="15 активных задач — рассмотрите перенос части на неделю."),
    )
    report = _make_report(insights=insights)
    
    output = render_insights_section(report)
    
    assert "## Insights" in output
    assert "1. 🏆 Inbox пуст" in output
    assert "2. ⚠️ 15 активных задач" in output


def test_render_insights_section_empty():
    """Test rendering insights without data."""
    report = _make_report(insights=())
    
    output = render_insights_section(report)
    
    assert "## Insights" in output
    assert "No insights available" in output