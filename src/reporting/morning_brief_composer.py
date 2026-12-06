from __future__ import annotations

from datetime import date
from src.analytics.models import ExecutionReport
from src.reporting.sections.corridor_analysis_section import render_corridor_analysis_section
from src.reporting.sections.inbox_section import render_inbox_section
from src.reporting.sections.health_index_section import render_health_index_section, calculate_health_index
from src.reporting.sections.decision_matrix_section import render_decision_matrix_section
from src.reporting.sections.dynamics_section import render_dynamics_section
from src.reporting.sections.insights_section import render_insights_section
from src.reporting.sections.task_analysis_table_section import render_task_analysis_table_section


def compose_morning_brief(report: ExecutionReport, compare_date: date | None = None) -> str:
    """
    Compose a Morning Brief from an ExecutionReport.
    
    The Morning Brief follows the structure from the reference document:
    1. Header (title, date, review type, update time, generator info)
    2. Task Analysis Table (corridor breakdown with targets)
    3. Summary line (overdue, inbox, archive)
    4. Corridor Status (compact table)
    5. Insights (numbered list with emojis)
    6. Decision Matrix (top 5 tasks + rescheduled)
    7. Inbox (compact)
    8. Dynamics (comparison with previous day)
    9. Health Index (detailed calculation)
    
    Args:
        report: ExecutionReport with all analytics data
        compare_date: Optional previous date for dynamics comparison
        
    Returns:
        Markdown string of the Morning Brief
    """
    # Enrich the report with Morning Brief specific data
    enriched_report = _enrich_report_for_morning_brief(report, compare_date)
    
    sections = [
        _render_header(enriched_report),
        "",
        render_task_analysis_table_section(enriched_report),
        render_corridor_analysis_section(enriched_report, style="compact"),
        render_insights_section(enriched_report),
        render_decision_matrix_section(enriched_report),
        render_inbox_section(enriched_report, style="compact"),
        render_dynamics_section(enriched_report),
        render_health_index_section(enriched_report),
        "---",
        f"*Report generated: {enriched_report.generated_at.strftime('%Y-%m-%d %H:%M')} · "
        f"KES v{enriched_report.schema_version}*",
    ]
    
    # Filter out None and join with newlines
    return "\n".join(s for s in sections if s is not None)


def _enrich_report_for_morning_brief(report: ExecutionReport, compare_date: date | None) -> ExecutionReport:
    """
    Enrich the ExecutionReport with Morning Brief specific computed data.
    
    This adds:
    - health_index_detail: Calculated health index breakdown
    - decision_matrix: Top 5 tasks for today (if not already present)
    - rescheduled_tasks: Tasks moved to other dates (if not already present)
    - dynamics: Comparison with previous day (if not already present and compare_date provided)
    - insights: Qualitative observations (if not already present)
    """
    # Calculate health index
    health_index_detail = calculate_health_index(report)
    
    # Build decision matrix (top 5 tasks) - only if not already present
    decision_matrix = report.decision_matrix if report.decision_matrix else _build_decision_matrix(report)
    
    # Build rescheduled tasks - only if not already present
    rescheduled_tasks = report.rescheduled_tasks if report.rescheduled_tasks else _build_rescheduled_tasks(report)
    
    # Build dynamics (comparison with previous day) - only if not already present
    dynamics = report.dynamics if report.dynamics else _build_dynamics(report, compare_date)
    
    # Build insights - only if not already present
    insights = report.insights if report.insights else _build_insights(report)
    
    # Create enriched report (since ExecutionReport is frozen, we need to create a new one)
    # We'll use object.__setattr__ to bypass frozen, or create a new instance
    # Since ExecutionReport is frozen, we create a new instance with all fields
    from dataclasses import replace
    
    return replace(
        report,
        health_index_detail=health_index_detail,
        decision_matrix=decision_matrix,
        rescheduled_tasks=rescheduled_tasks,
        dynamics=dynamics,
        insights=insights,
    )


def _render_header(report: ExecutionReport) -> str:
    """Render the Morning Brief header."""
    lines: list[str] = []
    
    # Title
    lines.append("# 📊 Kanban Analytics Report")
    lines.append("")
    
    # Date with weekday
    weekdays = ["понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье"]
    weekday = weekdays[report.analysis_date.weekday()]
    date_str = report.analysis_date.strftime("%d %B %Y")
    # Russian month names
    months = {
        "January": "января", "February": "февраля", "March": "марта",
        "April": "апреля", "May": "мая", "June": "июня",
        "July": "июля", "August": "августа", "September": "сентября",
        "October": "октября", "November": "ноября", "December": "декабря"
    }
    for en, ru in months.items():
        date_str = date_str.replace(en, ru)
    
    # Determine review type
    review_type = "🔄 Weekly review" if report.analysis_date.weekday() == 6 else "📅 Daily review"
    day_type = "🛋️ Выходной" if report.analysis_date.weekday() >= 5 else "💼 Рабочий день"
    
    lines.append(f"**Дата анализа:** {date_str} ({weekday}) · {review_type} · {day_type}")
    lines.append(f"**Файл обновлён:** {report.generated_at.strftime('%H:%M')} · **Сгенерирован:** KES {report.schema_version}")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    return "\n".join(lines)


def _build_decision_matrix(report: ExecutionReport) -> tuple:
    """Build top 5 tasks for today from the report."""
    if report.board_summary is None:
        return ()
    
    # For now, return placeholder data
    # In a real implementation, this would come from the analytics service
    # using task snapshots with priority scoring
    tasks = []
    
    # Get active tasks from board summary sections
    # This is a simplified version - real implementation would use task snapshots
    for _, section in report.board_summary.sections.items():
        if section.active_tasks > 0:
            # Placeholder - would need actual task data
            pass
    
    # Return empty for now - will be populated by analytics service
    return tuple(tasks)


def _build_rescheduled_tasks(report: ExecutionReport) -> tuple:
    """Build list of rescheduled tasks."""
    # Placeholder - would be populated by analytics service
    # based on tasks with scheduled_date != analysis_date
    return ()


def _build_dynamics(report: ExecutionReport, compare_date: date | None) -> tuple:
    """Build dynamics comparison with previous day."""
    if compare_date is None:
        return ()
    
    # Placeholder - would load previous day's report and compare
    # For now, return empty
    return ()


def _build_insights(report: ExecutionReport) -> tuple:
    """Build qualitative insights from the report."""
    from src.analytics.models import Insight
    
    insights = []
    insight_num = 1
    
    if report.board_summary is None:
        return ()
    
    bs = report.board_summary
    
    # Insight 1: Parser status (if there's a parser task)
    # This would be detected from task titles/tags
    
    # Insight 2: Inbox and corridor health
    inbox_section = bs.sections.get("Inbox")
    if inbox_section is None:
        inbox_section = next(
            (s for name, s in bs.sections.items() if name.lower() == "inbox"),
            None
        )
    
    inbox_empty = inbox_section is None or inbox_section.total_tasks == 0
    all_corridors_healthy = _check_all_corridors_healthy(report)
    
    if inbox_empty and all_corridors_healthy and bs.overdue_tasks == 0:
        insights.append(Insight(
            number=insight_num,
            emoji="🏆",
            text="Inbox пуст, все коридоры здоровы — система в лучшей форме."
        ))
        insight_num += 1
    
    # Insight 3: Task count vs capacity
    if bs.active_tasks > 15:
        insights.append(Insight(
            number=insight_num,
            emoji="⚠️",
            text=f"{bs.active_tasks} активных задач — рассмотрите перенос части на неделю."
        ))
        insight_num += 1
    
    # Insight 4: Overdue tasks
    if bs.overdue_tasks > 0:
        insights.append(Insight(
            number=insight_num,
            emoji="🔴",
            text=f"{bs.overdue_tasks} просроченных задач — требуется немедленное действие."
        ))
        insight_num += 1
    
    # Insight 5: Unscored tasks
    no_score = bs.score_corridors.get("no_score")
    if no_score and no_score.task_count > 0:
        insights.append(Insight(
            number=insight_num,
            emoji="📝",
            text=f"{no_score.task_count} задач без score — невозможно приоритизировать эффективно."
        ))
        insight_num += 1
    
    return tuple(insights)


def _check_all_corridors_healthy(report: ExecutionReport) -> bool:
    """Check if all score corridors are within their targets."""
    if report.board_summary is None:
        return False
    
    from src.config.scoring_loader import load_scoring_config
    from pathlib import Path
    
    config_path = Path("config/scoring.yaml")
    config = load_scoring_config(config_path) if config_path.exists() else {}
    corridors_config = config.get("corridors", [])
    
    target_map = {}
    for c in corridors_config:
        score_range = c.get("score", [])
        if len(score_range) == 2:
            key = f"{score_range[0]}-{score_range[1]}"
            target_map[key] = c.get("target", [0, 0])
    
    corridors = report.board_summary.score_corridors
    corridor_order = ["21-25", "16-20", "11-15", "6-10", "1-5"]
    
    for corridor_key in corridor_order:
        corridor = corridors.get(corridor_key)
        if corridor is None:
            continue
        target = target_map.get(corridor_key, [0, 0])
        if not (target[0] <= corridor.task_count <= target[1]):
            return False
    
    return True