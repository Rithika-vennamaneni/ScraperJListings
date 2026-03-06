"""
Digest - formats today's job results into a readable markdown report.
Saved as daily_digest_YYYY-MM-DD.md in the project folder.
"""

import os
from datetime import date, datetime, timezone
from config import MANUAL_CHECK


def _score_label(score) -> str:
    if score is None:
        return "?"
    if score >= 8:
        return f"★ {score}/10"
    if score >= 6:
        return f"◆ {score}/10"
    return f"  {score}/10"


def _time_ago(posted_at_iso: str | None) -> str:
    """Convert ISO timestamp to human-readable 'X hours ago'."""
    if not posted_at_iso:
        return ""
    try:
        posted = datetime.fromisoformat(posted_at_iso)
        now = datetime.now(timezone.utc)
        delta = now - posted
        mins = int(delta.total_seconds() / 60)
        if mins < 60:
            return f"🔴 {mins}m ago"
        hours = mins // 60
        if hours < 24:
            return f"🟠 {hours}h ago"
        days = hours // 24
        return f"🟡 {days}d ago"
    except Exception:
        return ""


def build_digest(jobs: list[dict], total_scraped: int) -> str:
    today = date.today().isoformat()
    now = datetime.now().strftime("%I:%M %p")

    lines = [
        f"# Jobs — {today}",
        "",
        f"{len(jobs)} new listings — scraped at {now}",
        "",
    ]

    for j in sorted(jobs, key=lambda x: x.get("posted_at") or "", reverse=True):
        age_str = _time_ago(j.get("posted_at"))
        age_part = f" ({age_str})" if age_str else ""
        lines.append(f"### {j['title']} @ {j['company']}{age_part}")
        lines.append(f"{j.get('location') or 'Location not specified'}")
        lines.append(j.get('url') or 'See career page')
        lines.append("")

    # FAANG reminder - check these manually once a day
    lines += [
        "---",
        "## 👀 Check Manually (FAANG — JS portals, can't be auto-scraped)",
        "_These are the biggest H1B sponsors. Check once a day:_",
        "",
    ]
    for c in MANUAL_CHECK:
        lines.append(f"- **{c['name']}** → {c['url']}")
    lines.append("")

    return "\n".join(lines)


def save_digest(jobs: list[dict], total_scraped: int) -> str:
    """Save digest to file and print a summary to terminal. Returns file path."""
    content = build_digest(jobs, total_scraped)
    today = date.today().isoformat()
    filename = f"daily_digest_{today}.md"
    filepath = os.path.join(os.path.dirname(__file__), filename)

    with open(filepath, "w") as f:
        f.write(content)

    print(f"\n  {len(jobs)} new jobs saved to: {filename}\n")

    return filepath
