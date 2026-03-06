# Job Scraper

Scrapes 50 target companies for fresh job listings every 24 hours, ranks them by fit using OpenAI, and outputs a daily digest.

## Quick Start

```bash
# 1. Install dependencies
pip3 install -r requirements.txt

# 2. Add your OpenAI API key
#    Open .env and replace: sk-your-key-here
nano .env

# 3. Run it
python3 main.py
```

Your results appear in `daily_digest_YYYY-MM-DD.md`.

## Running Daily (Automatic)

```bash
python3 main.py --schedule
```

This runs every 24 hours automatically. Keep the terminal open or use `nohup`:

```bash
nohup python3 main.py --schedule &
```

## Files

| File | Purpose |
|------|---------|
| `config.py` | Companies list, role keywords, your resume summary |
| `scraper.py` | Fetches jobs via Greenhouse/Lever APIs + scraping |
| `ai_ranker.py` | Ranks jobs with OpenAI gpt-4o-mini |
| `database.py` | SQLite - remembers seen jobs across runs |
| `digest.py` | Formats daily markdown report |
| `main.py` | Runs the whole pipeline |
| `jobs.db` | Auto-created SQLite database |

## Cost

- Uses `gpt-4o-mini` - cheapest capable OpenAI model
- All new jobs batched into **ONE** API call per run
- Typical cost: **$0.01 - $0.05 per daily run**
- First run costs more (~$0.10-0.20) because everything is "new"

## Customizing

**Add/remove companies:** Edit `COMPANIES` in `config.py`

**Change role keywords:** Edit `TARGET_KEYWORDS` in `config.py`

**Update your profile for better AI matching:** Edit `RESUME_SUMMARY` in `config.py`

## Scraping Coverage

| Method | Companies | Reliability |
|--------|-----------|-------------|
| Greenhouse API (free JSON) | ~26 companies | ★★★ Very reliable |
| Lever API (free JSON) | ~2 companies | ★★★ Very reliable |
| Direct scrape | ~22 companies | ★★ Best effort |

The Greenhouse/Lever companies are the most valuable ones (Anthropic, Databricks, Stripe, Scale AI, etc.) and work perfectly.
