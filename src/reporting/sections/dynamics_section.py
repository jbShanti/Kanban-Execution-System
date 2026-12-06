from __future__ import annotations

from src.analytics.models import ExecutionReport


def render_dynamics_section(report: ExecutionReport) -> str:
    """
    ## Dynamics
    
    Сравнение ключевых метрик с предыдущим днём (Показатель, Было, Стало, Изменение).
    """
    lines: list[str] = []
    
    lines.append("## Dynamics")
    lines.append("")
    
    if report.dynamics:
        lines.append("### Comparison with Previous Day")
        lines.append("")
        lines.append("| Metric | Previous | Current | Change |")
        lines.append("|--------|----------|---------|--------|")
        
        for metric in report.dynamics:
            change_str = metric.change
            # Add emoji for change direction
            if change_str.startswith("+"):
                change_str = f"📈 {change_str}"
            elif change_str.startswith("-"):
                change_str = f"📉 {change_str}"
            else:
                change_str = f"➡️ {change_str}"
            
            lines.append(
                f"| {metric.metric_name} | {metric.previous_value} | "
                f"{metric.current_value} | {change_str} |"
            )
        lines.append("")
    else:
        lines.append("### Comparison with Previous Day")
        lines.append("")
        lines.append("_No comparison data available (previous day report not found)._")
        lines.append("")
    
    return "\n".join(lines)