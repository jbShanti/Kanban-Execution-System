from __future__ import annotations

from src.analytics.models import ExecutionReport
from src.config.scoring_loader import load_scoring_config
from pathlib import Path


def render_task_analysis_table_section(report: ExecutionReport) -> str:
    """
    ## Task Analysis Table
    
    Таблица анализа задач по коридорам (Интервал, Просроч., Активные, Цель, Статус, Выполнено, Архив).
    """
    lines: list[str] = []
    
    lines.append("## Task Analysis")
    lines.append("")
    
    if report.board_summary is None:
        lines.append("_Board summary data not available._")
        lines.append("")
        return "\n".join(lines)
    
    bs = report.board_summary
    corridors = bs.score_corridors
    
    # Load corridor targets from config
    config_path = Path("config/scoring.yaml")
    config = load_scoring_config(config_path) if config_path.exists() else {}
    corridors_config = config.get("corridors", [])
    
    # Build target map
    target_map = {}
    for c in corridors_config:
        score_range = c.get("score", [])
        if len(score_range) == 2:
            key = f"{score_range[0]}–{score_range[1]}"
            target_map[key] = c.get("target", [0, 0])
    
    # Table header
    lines.append("| Interval | Overdue | Active | Target | Status | Done | Archive |")
    lines.append("|:--------:|:-------:|:------:|:------:|:------:|:----:|:-------:|")
    
    corridor_order = [
        ("21-25", "21–25"),
        ("16-20", "16–20"),
        ("11-15", "11–15"),
        ("6-10", "6–10"),
        ("1-5", "1–5"),
    ]
    
    total_active = 0
    total_done = 0
    total_archive = 0
    
    for corridor_key, display_name in corridor_order:
        corridor = corridors.get(corridor_key)
        if corridor is None:
            continue
        
        active = corridor.task_count
        target = target_map.get(corridor_key, [0, 0])
        target_str = f"{target[0]}–{target[1]}" if target[1] > 0 else f"≤{target[0]}"
        
        # Determine status
        if target[0] <= active <= target[1]:
            status = "✅"
        elif active < target[0]:
            status = "⬇️"
        else:
            status = "⬆️"
        
        # For now, we don't have done/archive per corridor in the model
        # These would need to be computed from the board
        done = 0
        archive = 0
        
        lines.append(f"| **{display_name}** | 0 | {active} | {target_str} | {status} | {done} | {archive} |")
        
        total_active += active
    
    # Global active target
    global_target = config.get("global_active", {}).get("target", [60, 70])
    global_target_str = f"{global_target[0]}–{global_target[1]}"
    
    if global_target[0] <= total_active <= global_target[1]:
        global_status = "✅"
    elif total_active < global_target[0]:
        global_status = "⬇️"
    else:
        global_status = "⬆️"
    
    lines.append(f"| **TOTAL** | **{bs.overdue_tasks}** | **{total_active}** | **{global_target_str}** | {global_status} | **{total_done}** | **{total_archive}** |")
    lines.append("")
    
    # Summary line
    inbox_count = 0
    inbox_section = bs.sections.get("Inbox")
    if inbox_section is None:
        inbox_section = next(
            (s for name, s in bs.sections.items() if name.lower() == "inbox"),
            None
        )
    if inbox_section:
        inbox_count = inbox_section.total_tasks
    
    archive_total = bs.sections.get("Archive", None)
    archive_count = archive_total.total_tasks if archive_total else 0
    
    inbox_status = "🏆" if inbox_count == 0 else "📥"
    overdue_status = "🟢" if bs.overdue_tasks == 0 else "🔴"
    
    lines.append(f"> 📌 Overdue: **{bs.overdue_tasks}** {overdue_status} · Inbox: **{'пуст' if inbox_count == 0 else inbox_count}** {inbox_status} · Archive: **{archive_count}**")
    lines.append("")
    
    return "\n".join(lines)