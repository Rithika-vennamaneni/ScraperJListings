"""
Job Scraper - catches fresh listings within hours of posting.

Usage:
    python3 main.py              # run once right now
    python3 main.py --watch      # run every hour automatically (recommended)
    python3 main.py --interval 30  # run every 30 minutes
"""

import argparse
import sys
import time
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from config import COMPANIES, POLL_INTERVAL_MINUTES
from database import init_db, get_seen_ids, save_jobs
from scraper import fetch_all_jobs
from ai_ranker import rank_jobs
from digest import save_digest
from notify import notify_new_jobs


def run():
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    print(f"\n{'='*55}")
    print(f"  Job Scraper — {now}")
    print(f"  Checking {len(COMPANIES)} companies for fresh listings")
    print(f"{'='*55}\n")

    init_db()
    seen_ids = get_seen_ids()

    # ── Scrape ──────────────────────────────────────────────
    print("── Scraping ────────────────────────────────────────")
    new_jobs = fetch_all_jobs(COMPANIES, seen_ids)

    if not new_jobs:
        print("\n  No new fresh jobs this round. Checking again next cycle.\n")
        return 0

    print(f"\n  {len(new_jobs)} new fresh jobs found\n")

    # ── Save + Digest ────────────────────────────────────────
    save_jobs(new_jobs)
    print(f"\n── Digest ──────────────────────────────────────────")
    save_digest(new_jobs, total_scraped=len(new_jobs))

    return len(new_jobs)


def run_watch(interval_minutes: int):
    """Poll every interval_minutes. Runs forever until Ctrl+C."""
    print(f"\n👀 Watch mode: checking every {interval_minutes} minutes")
    print("   Press Ctrl+C to stop\n")

    try:
        import schedule
    except ImportError:
        print("ERROR: run 'pip3 install schedule' first")
        sys.exit(1)

    # Run immediately, then on schedule
    run()
    schedule.every(interval_minutes).minutes.do(run)

    while True:
        schedule.run_pending()
        time.sleep(30)  # check schedule every 30s


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fresh job scraper")
    parser.add_argument(
        "--watch",
        action="store_true",
        help=f"Run every {POLL_INTERVAL_MINUTES} min automatically",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=POLL_INTERVAL_MINUTES,
        help="Poll interval in minutes (default: from config)",
    )
    args = parser.parse_args()

    try:
        if args.watch:
            run_watch(args.interval)
        else:
            run()
    except KeyboardInterrupt:
        print("\nStopped.")
        sys.exit(0)
