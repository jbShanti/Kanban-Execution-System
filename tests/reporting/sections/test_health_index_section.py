"""Tests for health_index_section.py"""

from __future__ import annotations

from datetime import date, datetime
from src.analytics.models import (
    ExecutionReport,
    BoardHealth,
    BoardSummary,
    BoardHealthStatus,
    ScoreCorridorSummary,
    HealthIndexDetail,
)
from src.reporting.sections.health_index_section import render_health_index_section, calculate_health_index


def _make_report(overdue: int = 0, corridor_21_25_count: int = 0) -> ExecutionReport:
    """Create a minimal ExecutionReport for testing."""
    corridors = {
        "21-25": ScoreCorridorSummary(task_count=corridor_21_25_count, scored_tasks=corridor_21_25_count, total_score=corridor_21_25_count * 23),
        "16-20": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
        "11-15": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
        "6-10": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
        "1-5": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
        "0": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
        "no_score": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
    }
    
    board_summary = BoardSummary(
        total_tasks=corridor_21_25_count,
        active_tasks=corridor_21_25_count,
        actionable_tasks=corridor_21_25_count,
        completed_tasks=0,
        cancelled_tasks=0,
        overdue_tasks=overdue,
        scored_tasks=corridor_21_25_count,
        unscored_tasks=0,
        total_score=corridor_21_25_count * 23,
        average_score=23.0 if corridor_21_25_count > 0 else 0.0,
        score_corridors=corridors,
        by_status={},
        sections={},
    )
    
    board_health = BoardHealth(
        total_tasks=corridor_21_25_count,
        active_tasks=corridor_21_25_count,
        score_coverage=1.0,
        tag_coverage=1.0,
        analytics_coverage=1.0,
        missing_score=0,
        missing_tag=0,
        orphan_tasks=0,
        sample_orphans=(),
        status=BoardHealthStatus.EXCELLENT,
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
    )


def test_render_health_index_section_basic():
    """Test basic rendering of health index section."""
    report = _make_report(overdue=0, corridor_21_25_count=4)
    # Enrich with health index
    from dataclasses import replace
    detail = calculate_health_index(report)
    report = replace(report, health_index_detail=detail)
    
    output = render_health_index_section(report)
    
    assert "## Health Index" in output
    assert "Health Index:" in output
    assert "Calculation Breakdown" in output
    assert "Recommendation" in output


def test_render_health_index_section_no_data():
    """Test rendering when health index data is not available."""
    report = _make_report()
    # Don't enrich with health index
    
    output = render_health_index_section(report)
    
    assert "Health Index data not available" in output


def test_calculate_health_index_zero_overdue_bonus():
    """Test that zero overdue gives +5 bonus."""
    report = _make_report(overdue=0, corridor_21_25_count=4)
    detail = calculate_health_index(report)
    
    assert detail.zero_overdue_bonus == 5


def test_calculate_health_index_overdue_penalty():
    """Test that overdue tasks give penalty."""
    report = _make_report(overdue=2, corridor_21_25_count=4)
    detail = calculate_health_index(report)
    
    assert detail.overdue_penalty == 10  # 2 * 5


def test_calculate_health_index_corridor_bonus():
    """Test corridor 21-25 in target gives +3 bonus."""
    # Target is 3-5, so 4 tasks should be in target
    report = _make_report(overdue=0, corridor_21_25_count=4)
    detail = calculate_health_index(report)
    
    assert detail.corridor_21_25_bonus == 3


def test_calculate_health_index_corridor_no_bonus():
    """Test corridor 21-25 outside target gives no bonus."""
    # Target is 3-5, so 10 tasks is above target
    report = _make_report(overdue=0, corridor_21_25_count=10)
    detail = calculate_health_index(report)
    
    assert detail.corridor_21_25_bonus == 0


def test_calculate_health_index_final_score_capped():
    """Test final score is capped at 100."""
    report = _make_report(overdue=0, corridor_21_25_count=4)
    detail = calculate_health_index(report)
    
    assert detail.final_score <= 100


def test_calculate_health_index_minimum_zero():
    """Test final score doesn't go below 0."""
    # Create report with many penalties
    report = _make_report(overdue=20, corridor_21_25_count=0)
    # Need to adjust board_health for high penalties
    from src.analytics.models import BoardHealth, BoardHealthStatus
    report = report.__class__(
        **{**report.__dict__, "board_health": BoardHealth(
            total_tasks=20,
            active_tasks=20,
            score_coverage=0.0,
            tag_coverage=0.0,
            analytics_coverage=0.0,
            missing_score=20,
            missing_tag=20,
            orphan_tasks=20,
            sample_orphans=(),
            status=BoardHealthStatus.CRITICAL,
        )}
    )
    detail = calculate_health_index(report)
    
    assert detail.final_score >= 0


def test_health_index_detail_to_dict():
    """Test HealthIndexDetail.to_dict() method."""
    detail = HealthIndexDetail(
        base_score=100,
        corridor_21_25_bonus=3,
        zero_overdue_bonus=5,
        score_coverage_bonus=10,
        tag_coverage_bonus=10,
        analytics_coverage_bonus=10,
        wip_penalty=0,
        stale_penalty=0,
        overdue_penalty=0,
        final_score=100,
    )
    
    d = detail.to_dict()
    
    assert d["base_score"] == 100
    assert d["corridor_21_25_bonus"] == 3
    assert d["zero_overdue_bonus"] == 5
    assert d["final_score"] == 100