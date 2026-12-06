from __future__ import annotations

from src.analytics.models import ExecutionReport


def render_insights_section(report: ExecutionReport) -> str:
    """
    ## Insights
    
    Нумерованный список с эмодзи, содержащий качественные наблюдения.
    """
    lines: list[str] = []
    
    lines.append("## Insights")
    lines.append("")
    
    if report.insights:
        for insight in report.insights:
            lines.append(f"{insight.number}. {insight.emoji} {insight.text}")
        lines.append("")
    else:
        lines.append("_No insights available._")
        lines.append("")
    
    return "\n".join(lines)