from __future__ import annotations

from src.analytics.models import ExecutionReport


def render_corridor_analysis_section(report: ExecutionReport, style: str = "full") -> str:
    """
    ## Corridor Analysis
    
    Распределение задач по скоринговым коридорам.
    
    Для каждого коридора:
    - Название коридора (critical, high, medium, low, optional)
    - Количество задач
    - Процент от общего числа
    - Процент от общего score
    
    Включает визуализацию:
    critical ████████████ 40%
    high     ████████ 25%
    ...
    
    Args:
        report: ExecutionReport with board summary data
        style: "full" for detailed view, "compact" for morning brief table
    """
    lines: list[str] = []
    
    if style == "compact":
        return _render_compact_corridor_table(report)
    
    lines.append("## Corridor Analysis")
    lines.append("")
    
    if report.board_summary is None:
        lines.append("_Board summary data not available._")
        lines.append("")
        return "\n".join(lines)
    
    corridors = report.board_summary.score_corridors
    
    if not corridors:
        lines.append("No score corridor data available.")
        lines.append("")
        return "\n".join(lines)
    
    total_tasks = report.board_summary.total_tasks
    total_score = report.board_summary.total_score
    
    if total_tasks == 0:
        lines.append("No tasks to analyze.")
        lines.append("")
        return "\n".join(lines)
    
    # Define corridor order and labels
    corridor_order = [
        ("21-25", "Critical (21-25)"),
        ("16-20", "High (16-20)"),
        ("11-15", "Medium (11-15)"),
        ("6-10", "Low (6-10)"),
        ("1-5", "Optional (1-5)"),
        ("0", "Zero Score"),
        ("no_score", "No Score"),
    ]
    
    lines.append("### Task Distribution by Score Corridor")
    lines.append("")
    
    # Calculate max bar width for visualization
    max_bar_width = 20
    
    for corridor_key, corridor_label in corridor_order:
        corridor = corridors.get(corridor_key)
        if corridor is None:
            continue
            
        task_count = corridor.task_count
        if task_count == 0:
            continue
            
        percentage = (task_count / total_tasks) * 100
        score_share = (corridor.total_score / total_score * 100) if total_score > 0 else 0
        
        # Visual bar
        bar_length = int(percentage / 5)  # 20 chars = 100%
        bar_length = min(bar_length, max_bar_width)
        bar = "█" * bar_length + "░" * (max_bar_width - bar_length)
        
        lines.append(
            f"- **{corridor_label}**: {task_count} tasks "
            f"({percentage:.1f}%) | Score share: {score_share:.1f}% "
            f"`{bar}`"
        )
    
    lines.append("")
    
    # Summary metrics
    lines.append("### Summary")
    lines.append("")
    
    focus_tasks = sum(
        c.task_count for name, c in corridors.items() if "21-25" in name
    )
    high_value_tasks = sum(
        c.task_count for name, c in corridors.items()
        if "16-20" in name or "21-25" in name
    )
    no_score_tasks = corridors.get("no_score", None)
    no_score_count = no_score_tasks.task_count if no_score_tasks else 0
    
    lines.append(f"- **Critical Focus Tasks (21-25)**: {focus_tasks} ({focus_tasks/total_tasks*100:.1f}%)")
    lines.append(f"- **High Value Tasks (16-25)**: {high_value_tasks} ({high_value_tasks/total_tasks*100:.1f}%)")
    lines.append(f"- **Tasks Without Score**: {no_score_count} ({no_score_count/total_tasks*100:.1f}%)")
    lines.append(f"- **Total Score**: {total_score}")
    lines.append(f"- **Average Score**: {total_score/total_tasks:.1f}" if total_tasks > 0 else "- **Average Score**: N/A")
    
    lines.append("")
    
    return "\n".join(lines)


def _render_compact_corridor_table(report: ExecutionReport) -> str:
    """Render compact corridor status table for Morning Brief."""
    lines: list[str] = []
    
    lines.append("## Corridor Status")
    lines.append("")
    
    if report.board_summary is None:
        lines.append("_Board summary data not available._")
        lines.append("")
        return "\n".join(lines)
    
    corridors = report.board_summary.score_corridors
    
    if not corridors:
        lines.append("No score corridor data available.")
        lines.append("")
        return "\n".join(lines)
    
    total_tasks = report.board_summary.total_tasks
    
    if total_tasks == 0:
        lines.append("No tasks to analyze.")
        lines.append("")
        return "\n".join(lines)
    
    # Load corridor targets from config
    from src.config.scoring_loader import load_scoring_config
    from pathlib import Path
    
    config_path = Path("config/scoring.yaml")
    config = load_scoring_config(config_path) if config_path.exists() else {}
    corridors_config = config.get("corridors", [])
    
    # Build target map
    target_map = {}
    for c in corridors_config:
        score_range = c.get("score", [])
        if len(score_range) == 2:
            key = f"{score_range[0]}-{score_range[1]}"
            target_map[key] = c.get("target", [0, 0])
    
    # Table header
    lines.append("| Corridor | Current | Target | Status |")
    lines.append("|----------|---------|--------|--------|")
    
    corridor_order = [
        ("21-25", "21-25"),
        ("16-20", "16-20"),
        ("11-15", "11-15"),
        ("6-10", "6-10"),
        ("1-5", "1-5"),
    ]
    
    for corridor_key, display_name in corridor_order:
        corridor = corridors.get(corridor_key)
        if corridor is None:
            continue
        
        current = corridor.task_count
        target = target_map.get(corridor_key, [0, 0])
        target_str = f"{target[0]}-{target[1]}"
        
        # Determine status
        if target[0] <= current <= target[1]:
            status = "✅"
        elif current < target[0]:
            status = "⬇️ Below"
        else:
            status = "⬆️ Above"
        
        lines.append(f"| {display_name} | {current} | {target_str} | {status} |")
    
    lines.append("")
    
    return "\n".join(lines)