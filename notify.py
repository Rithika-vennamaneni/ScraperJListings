"""
macOS instant notifications when high-fit jobs drop.
Uses osascript (built into macOS) - no extra install needed.
"""

import subprocess
from config import NOTIFY_THRESHOLD


def notify(title: str, message: str, sound: bool = True):
    """Send a macOS notification."""
    sound_str = 'sound name "Glass"' if sound else ""
    script = (
        f'display notification "{message}" '
        f'with title "{title}" '
        f'subtitle "Job Scraper Alert" '
        f'{sound_str}'
    )
    try:
        subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            timeout=5,
        )
    except Exception:
        pass  # Notifications are best-effort


def notify_new_jobs(new_jobs: list[dict]):
    """
    Send notification for high-fit jobs.
    Called immediately after AI ranking, before digest is saved.
    """
    high_fit = [j for j in new_jobs if j.get("fit_score") and j["fit_score"] >= NOTIFY_THRESHOLD]

    if not high_fit:
        return

    count = len(high_fit)
    top = high_fit[0]

    if count == 1:
        title = f"New job: {top['company']}"
        msg = f"{top['title']} — Score {top['fit_score']}/10. Apply now!"
    else:
        title = f"{count} new high-fit jobs!"
        top_names = ", ".join(f"{j['company']}({j['fit_score']})" for j in high_fit[:3])
        msg = f"{top_names}{'...' if count > 3 else ''} — Apply now!"

    notify(title, msg, sound=True)
    print(f"\n  NOTIFICATION SENT: {count} high-fit job(s) found (score >= {NOTIFY_THRESHOLD})")
