from __future__ import annotations

from src.analytics.models import ExecutionReport, HealthIndexDetail
from src.config.scoring_loader import load_scoring_config
from pathlib import Path


def render_health_index_section(report: ExecutionReport) -> str:
    """
    ## Health Index
    
    Детализированный расчёт индекса здоровья доски.
    
    База: 100.
    +3 если коридор 21-25 в цели.
    +5 за нулевые просрочки.
    +N за покрытие score/tags/analytics.
    Штрафы за WIP, stale, overdue.
    Итог ограничен 100.
    """
    lines: list[str] = []
    
    lines.append("## Health Index")
    lines.append("")
    
    if report.health_index_detail is None:
        lines.append("_Health Index data not available._")
        lines.append("")
        return "\n".join(lines)
    
    detail = report.health_index_detail
    
    # Final score with visual indicator
    score = detail.final_score
    if score >= 90:
        status_emoji = "🟢"
        status_text = "Excellent"
    elif score >= 75:
        status_emoji = "🟡"
        status_text = "Good"
    elif score >= 60:
        status_emoji = "🟠"
        status_text = "Warning"
    elif score >= 40:
        status_emoji = "🔴"
        status_text = "Poor"
    else:
        status_emoji = "⚫"
        status_text = "Critical"
    
    lines.append(f"### {status_emoji} **Health Index: {score}/100** ({status_text})")
    lines.append("")
    
    # Calculation breakdown
    lines.append("### Calculation Breakdown")
    lines.append("")
    
    # Base
    lines.append(f"- **Base Score**: {detail.base_score}")
    
    # Bonuses
    bonuses = []
    if detail.corridor_21_25_bonus > 0:
        bonuses.append(f"+{detail.corridor_21_25_bonus} (Corridor 21-25 in target)")
    if detail.zero_overdue_bonus > 0:
        bonuses.append(f"+{detail.zero_overdue_bonus} (Zero overdue tasks)")
    if detail.score_coverage_bonus > 0:
        bonuses.append(f"+{detail.score_coverage_bonus} (Score coverage)")
    if detail.tag_coverage_bonus > 0:
        bonuses.append(f"+{detail.tag_coverage_bonus} (Tag coverage)")
    if detail.analytics_coverage_bonus > 0:
        bonuses.append(f"+{detail.analytics_coverage_bonus} (Analytics coverage)")
    
    for bonus in bonuses:
        lines.append(f"- **Bonus**: {bonus}")
    
    if not bonuses:
        lines.append("- **Bonuses**: None")
    
    # Penalties
    penalties = []
    if detail.wip_penalty > 0:
        penalties.append(f"-{detail.wip_penalty} (WIP violations)")
    if detail.stale_penalty > 0:
        penalties.append(f"-{detail.stale_penalty} (Stale tasks)")
    if detail.overdue_penalty > 0:
        penalties.append(f"-{detail.overdue_penalty} (Overdue tasks)")
    
    for penalty in penalties:
        lines.append(f"- **Penalty**: {penalty}")
    
    if not penalties:
        lines.append("- **Penalties**: None")
    
    lines.append("")
    lines.append(f"**Final Score**: {detail.final_score}/100 (capped at 100)")
    lines.append("")
    
    # Recommendation
    lines.append("### Recommendation")
    lines.append("")
    if score >= 90:
        lines.append("✅ System is healthy. Maintain current practices.")
    elif score >= 75:
        lines.append("🟡 System is good. Minor improvements recommended.")
    elif score >= 60:
        lines.append("🟠 System needs attention. Address WIP/stale/overdue issues.")
    else:
        lines.append("🔴 System requires immediate intervention. Reduce WIP, clear overdue, add metadata.")
    lines.append("")
    
    return "\n".join(lines)


def calculate_health_index(report: ExecutionReport) -> HealthIndexDetail:
    """
    Calculate Health Index based on board state.
    
    This is a pure function that can be tested independently.
    """
    if report.board_summary is None or report.board_health is None:
        return HealthIndexDetail(final_score=0)
    
    bh = report.board_health
    bs = report.board_summary
    
    # Load scoring config for corridor targets
    config_path = Path("config/scoring.yaml")
    config = load_scoring_config(config_path) if config_path.exists() else {}
    corridors_config = config.get("corridors", [])
    
    # Find target for 21-25 corridor
    target_21_25 = None
    for c in corridors_config:
        if c.get("score") == [21, 25]:
            target_21_25 = c.get("target", [3, 5])
            break
    
    detail = HealthIndexDetail(base_score=100)
    
    # Bonus: Corridor 21-25 in target
    if target_21_25:
        corridor_21_25 = bs.score_corridors.get("21-25")
        if corridor_21_25:
            count = corridor_21_25.task_count
            if target_21_25[0] <= count <= target_21_25[1]:
                detail = HealthIndexDetail(
                    base_score=detail.base_score,
                    corridor_21_25_bonus=3,
                    zero_overdue_bonus=detail.zero_overdue_bonus,
                    score_coverage_bonus=detail.score_coverage_bonus,
                    tag_coverage_bonus=detail.tag_coverage_bonus,
                    analytics_coverage_bonus=detail.analytics_coverage_bonus,
                    wip_penalty=detail.wip_penalty,
                    stale_penalty=detail.stale_penalty,
                    overdue_penalty=detail.overdue_penalty,
                    final_score=detail.final_score,
                )
    
    # Bonus: Zero overdue
    if bs.overdue_tasks == 0:
        detail = HealthIndexDetail(
            base_score=detail.base_score,
            corridor_21_25_bonus=detail.corridor_21_25_bonus,
            zero_overdue_bonus=5,
            score_coverage_bonus=detail.score_coverage_bonus,
            tag_coverage_bonus=detail.tag_coverage_bonus,
            analytics_coverage_bonus=detail.analytics_coverage_bonus,
            wip_penalty=detail.wip_penalty,
            stale_penalty=detail.stale_penalty,
            overdue_penalty=detail.overdue_penalty,
            final_score=detail.final_score,
        )
    
    # Bonuses for coverage (scaled)
    detail = HealthIndexDetail(
        base_score=detail.base_score,
        corridor_21_25_bonus=detail.corridor_21_25_bonus,
        zero_overdue_bonus=detail.zero_overdue_bonus,
        score_coverage_bonus=int(bh.score_coverage * 10),  # up to +10
        tag_coverage_bonus=int(bh.tag_coverage * 10),      # up to +10
        analytics_coverage_bonus=int(bh.analytics_coverage * 10),  # up to +10
        wip_penalty=detail.wip_penalty,
        stale_penalty=detail.stale_penalty,
        overdue_penalty=detail.overdue_penalty,
        final_score=detail.final_score,
    )
    
    # Penalties
    # WIP penalty: based on orphan tasks (proxy for WIP issues)
    wip_penalty = min(bh.orphan_tasks * 2, 20)
    
    # Stale penalty: based on missing score/tags
    stale_penalty = min((bh.missing_score + bh.missing_tag) * 1, 15)
    
    # Overdue penalty
    overdue_penalty = min(bs.overdue_tasks * 5, 25)
    
    detail = HealthIndexDetail(
        base_score=detail.base_score,
        corridor_21_25_bonus=detail.corridor_21_25_bonus,
        zero_overdue_bonus=detail.zero_overdue_bonus,
        score_coverage_bonus=detail.score_coverage_bonus,
        tag_coverage_bonus=detail.tag_coverage_bonus,
        analytics_coverage_bonus=detail.analytics_coverage_bonus,
        wip_penalty=wip_penalty,
        stale_penalty=stale_penalty,
        overdue_penalty=overdue_penalty,
        final_score=detail.final_score,
    )
    
    # Calculate final score (capped at 100)
    final = detail.base_score + detail.corridor_21_25_bonus + detail.zero_overdue_bonus + \
            detail.score_coverage_bonus + detail.tag_coverage_bonus + detail.analytics_coverage_bonus - \
            detail.wip_penalty - detail.stale_penalty - detail.overdue_penalty
    final = max(0, min(100, final))
    
    return HealthIndexDetail(
        base_score=detail.base_score,
        corridor_21_25_bonus=detail.corridor_21_25_bonus,
        zero_overdue_bonus=detail.zero_overdue_bonus,
        score_coverage_bonus=detail.score_coverage_bonus,
        tag_coverage_bonus=detail.tag_coverage_bonus,
        analytics_coverage_bonus=detail.analytics_coverage_bonus,
        wip_penalty=detail.wip_penalty,
        stale_penalty=detail.stale_penalty,
        overdue_penalty=detail.overdue_penalty,
        final_score=final,
    )