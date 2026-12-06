from __future__ import annotations

from src.analytics.models import ExecutionReport


def render_decision_matrix_section(report: ExecutionReport) -> str:
    """
    ## Decision Matrix
    
    Топ-5 задач на сегодня (Задача, Score, Статус, ~Время, Рекомендация).
    Перенос задач (Задача, Score, Новая дата).
    """
    lines: list[str] = []
    
    lines.append("## Decision Matrix")
    lines.append("")
    
    # Top 5 tasks for today
    if report.decision_matrix:
        lines.append("### Top 5 Tasks for Today")
        lines.append("")
        lines.append("| # | Task | Score | Status | ~Time | Recommendation |")
        lines.append("|---|------|-------|--------|-------|----------------|")
        
        for i, task in enumerate(report.decision_matrix[:5], 1):
            lines.append(
                f"| {i} | {task.title} | {task.score} | {task.status} | "
                f"{task.estimated_time} | {task.recommendation} |"
            )
        lines.append("")
    else:
        lines.append("### Top 5 Tasks for Today")
        lines.append("")
        lines.append("_No task recommendations available._")
        lines.append("")
    
    # Rescheduled tasks
    if report.rescheduled_tasks:
        lines.append("### Rescheduled Tasks")
        lines.append("")
        lines.append("| Task | Score | New Date |")
        lines.append("|------|-------|----------|")
        
        for task in report.rescheduled_tasks:
            lines.append(f"| {task.title} | {task.score} | {task.new_date.isoformat()} |")
        lines.append("")
    else:
        lines.append("### Rescheduled Tasks")
        lines.append("")
        lines.append("_No rescheduled tasks._")
        lines.append("")
    
    return "\n".join(lines)