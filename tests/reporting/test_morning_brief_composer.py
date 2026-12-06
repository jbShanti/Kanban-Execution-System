"""Integration tests for compose_morning_brief."""

from __future__ import annotations

from datetime import date, datetime
from src.analytics.models import (
    ExecutionReport,
    BoardHealth,
    BoardSummary,
    BoardHealthStatus,
    ScoreCorridorSummary,
    SectionSummary,
    DecisionMatrixTask,
    RescheduledTask,
    DynamicsMetric,
    Insight,
    ExecutiveSummary,
)
from src.reporting.morning_brief_composer import compose_morning_brief


def _make_full_report() -> ExecutionReport:
    """Create a complete ExecutionReport for integration testing."""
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
        total_tasks=63,
        active_tasks=63,
        actionable_tasks=63,
        completed_tasks=22,
        cancelled_tasks=0,
        overdue_tasks=0,
        scored_tasks=63,
        unscored_tasks=0,
        total_score=1200,
        average_score=19.0,
        score_corridors={
            "21-25": ScoreCorridorSummary(task_count=5, scored_tasks=5, total_score=115),
            "16-20": ScoreCorridorSummary(task_count=9, scored_tasks=9, total_score=162),
            "11-15": ScoreCorridorSummary(task_count=19, scored_tasks=19, total_score=247),
            "6-10": ScoreCorridorSummary(task_count=27, scored_tasks=27, total_score=216),
            "1-5": ScoreCorridorSummary(task_count=3, scored_tasks=3, total_score=12),
            "0": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
            "no_score": ScoreCorridorSummary(task_count=0, scored_tasks=0, total_score=0),
        },
        sections={
            "Inbox": inbox_section,
            "Archive": SectionSummary(
                total_tasks=80,
                active_tasks=0,
                actionable_tasks=0,
                completed_tasks=80,
                cancelled_tasks=0,
                scored_tasks=80,
                total_score=1500,
            ),
        },
    )
    
    board_health = BoardHealth(
        total_tasks=63,
        active_tasks=63,
        score_coverage=1.0,
        tag_coverage=1.0,
        analytics_coverage=1.0,
        missing_score=0,
        missing_tag=0,
        orphan_tasks=0,
        sample_orphans=(),
        status=BoardHealthStatus.EXCELLENT,
    )
    
    decision_matrix = (
        DecisionMatrixTask(
            title="💻 Write Kanban board parser",
            score=21,
            status="[/]",
            estimated_time="1–2h",
            recommendation="🔴 Already started — continue",
        ),
        DecisionMatrixTask(
            title="🔄 Weekly priority review",
            score=17,
            status="[ ]",
            estimated_time="20m",
            recommendation="🟠 Sunday ritual",
        ),
        DecisionMatrixTask(
            title="🌿 Buy psyllium husk",
            score=17,
            status="[ ]",
            estimated_time="10m",
            recommendation="🟠 Online, 1 click",
        ),
        DecisionMatrixTask(
            title="🖼 Post Skazka poster",
            score=7,
            status="[ ]",
            estimated_time="30m",
            recommendation="🟢 Hanging for 3 weeks",
        ),
        DecisionMatrixTask(
            title="🎵 Listen to music [/]",
            score=4,
            status="[/]",
            estimated_time="—",
            recommendation="🟢 Background while working",
        ),
    )
    
    rescheduled_tasks = (
        RescheduledTask(title="🧪 Invitro tests (if not done)", score=18, new_date=date(2026, 6, 1)),
        RescheduledTask(title="🐾 Vaccinate cat Shiva", score=15, new_date=date(2026, 6, 2)),
        RescheduledTask(title="📝 Review clinic admin outcomes", score=15, new_date=date(2026, 6, 2)),
        RescheduledTask(title="🔄 Build weekly review system", score=15, new_date=date(2026, 6, 3)),
        RescheduledTask(title="🛒 Buy HRV bracelet", score=14, new_date=date(2026, 6, 4)),
    )
    
    dynamics = (
        DynamicsMetric(
            metric_name="Active 21–25",
            previous_value="4",
            current_value="5",
            change="+1 (parser 14→21)",
        ),
        DynamicsMetric(
            metric_name="Active 16–20",
            previous_value="9",
            current_value="9",
            change="→",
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
            change="→ ✅",
        ),
    )
    
    insights = (
        Insight(
            number=1,
            emoji="💻",
            text="Kanban parser [score::21, /] in progress. User raised score from 14 to 21 and started work ([/]). Significant: automatic board parser will replace manual task counting in each report. When done — next analytical sessions will be more accurate and faster.",
        ),
        Insight(
            number=2,
            emoji="🏆",
            text="Inbox empty, all corridors healthy — system in best shape ever. 22 tasks completed, 0 overdue, no corridor out of bounds. First Sunday without a single corrective action.",
        ),
        Insight(
            number=3,
            emoji="⚠️",
            text="17 tasks today — still moving. Sunday isn't rubber. 5 tasks max, rest — to the week.",
        ),
        Insight(
            number=4,
            emoji="🚭",
            text="No-smoking streak: last logged entry — Day 3 (29.05). Worth adding fresh task to system and continue tracking if streak continues.",
        ),
    )
    
    return ExecutionReport(
        schema_version="1.0",
        report_id="test-integration-123",
        analysis_date=date(2026, 5, 31),
        generated_at=datetime(2026, 5, 31, 16, 23, 0),
        board_path="test.md",
        board_health=board_health,
        board_summary=board_summary,
        executive_summary=ExecutiveSummary(summary="Test"),
        decision_matrix=decision_matrix,
        rescheduled_tasks=rescheduled_tasks,
        dynamics=dynamics,
        insights=insights,
    )


def test_compose_morning_brief_full():
    """Test composing a full morning brief."""
    report = _make_full_report()
    
    markdown = compose_morning_brief(report)
    
    # Check header
    assert "# 📊 Kanban Analytics Report" in markdown
    assert "Дата анализа:" in markdown
    assert "31 мая 2026" in markdown
    assert "воскресенье" in markdown
    assert "Weekly review" in markdown
    assert "Выходной" in markdown
    
    # Check task analysis table
    assert "## Task Analysis" in markdown
    assert "| Interval | Overdue | Active | Target | Status | Done | Archive |" in markdown
    assert "**21–25**" in markdown
    assert "**16–20**" in markdown
    assert "**TOTAL**" in markdown
    assert "Overdue: **0**" in markdown
    assert "Inbox: **пуст**" in markdown
    assert "Archive: **80**" in markdown
    
    # Check corridor status
    assert "## Corridor Status" in markdown
    assert "| Corridor | Current | Target | Status |" in markdown
    assert "21–25" in markdown
    assert "✅" in markdown
    
    # Check insights
    assert "## Insights" in markdown
    assert "1. 💻 Kanban parser" in markdown
    assert "2. 🏆 Inbox empty" in markdown
    assert "3. ⚠️" in markdown  # Generated insight about active tasks
    assert "4. 🚭 No-smoking streak" in markdown
    
    # Check decision matrix
    assert "## Decision Matrix" in markdown
    assert "### Top 5 Tasks for Today" in markdown
    assert "Write Kanban board parser" in markdown
    assert "Weekly priority review" in markdown
    assert "### Rescheduled Tasks" in markdown
    assert "Invitro tests" in markdown
    assert "2026-06-01" in markdown
    
    # Check inbox
    assert "## Inbox" in markdown
    assert "Пуст" in markdown
    assert "✅" in markdown
    
    # Check dynamics
    assert "## Dynamics" in markdown
    assert "### Comparison with Previous Day" in markdown
    assert "Active 21–25" in markdown
    assert "📈 +1" in markdown
    assert "➡️ →" in markdown
    
    # Check health index
    assert "## Health Index" in markdown
    assert "Health Index:" in markdown
    assert "Calculation Breakdown" in markdown
    assert "Recommendation" in markdown
    
    # Check footer
    assert "Report generated:" in markdown
    assert "KES v1.0" in markdown


def test_compose_morning_brief_deterministic():
    """Test that compose_morning_brief is deterministic."""
    report = _make_full_report()
    
    markdown1 = compose_morning_brief(report)
    markdown2 = compose_morning_brief(report)
    
    assert markdown1 == markdown2


def test_compose_morning_brief_with_compare_date():
    """Test composing morning brief with compare date."""
    report = _make_full_report()
    
    markdown = compose_morning_brief(report, compare_date=date(2026, 5, 30))
    
    assert "## Dynamics" in markdown
    assert "Comparison with Previous Day" in markdown


def test_compose_morning_brief_without_compare_date():
    """Test composing morning brief without compare date."""
    report = _make_full_report()
    # Remove dynamics to simulate no compare date
    from dataclasses import replace
    report = replace(report, dynamics=())
    
    markdown = compose_morning_brief(report, compare_date=None)
    
    assert "## Dynamics" in markdown
    assert "No comparison data available" in markdown