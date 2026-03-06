# ============================================================
# JOB SCRAPER CONFIG - Edit this file to customize your search
# ============================================================

# OpenAI model - gpt-4o-mini is the cheapest capable model (~$0.01 per full run)
OPENAI_MODEL = "gpt-4o-mini"

# Max tokens to send per job description to AI (keeps costs minimal)
MAX_DESC_CHARS = 400

# Only send jobs to AI if there are fewer than this many new jobs per run
# If more, we rely on keyword filtering alone to save cost
AI_BATCH_LIMIT = 80

# -------------------------------------------------------
# RECENCY & POLLING SETTINGS
# -------------------------------------------------------
# Only show jobs posted/updated within this many hours
# Set to 48 on first run (to catch recent listings), then naturally becomes ~1h fresh
RECENCY_HOURS = 48

# How often to poll (in minutes) - hourly catches jobs before pile-up
POLL_INTERVAL_MINUTES = 1440  # 24 hours

# Minimum fit score to trigger an instant macOS notification
NOTIFY_THRESHOLD = 7

# -------------------------------------------------------
# YOUR PROFILE - used to give AI context for ranking
# -------------------------------------------------------
RESUME_SUMMARY = """
Candidate: Rithika Vennamaneni
Education: MS Information Management, UIUC (GPA 3.95, graduating May 2026)
Status: Requires H1B visa sponsorship

Core Skills:
- Languages/Frameworks: Python, FastAPI, SQL/PostgreSQL, React, TypeScript, Next.js
- AI/ML: LangChain, AutoGen, RAG pipelines, multi-agent orchestration, LLM evaluation
- Data: ETL pipelines, Power BI, data validation, schema design, 10M+ record optimization
- Infra: Docker, AWS, Azure, CI/CD, Railway, Supabase

Strongest Projects:
- ReviewLane: Full-stack human-in-the-loop LLM evaluation platform (deployed to production)
- AI Course Planning Agent: 1st place at Keywords AI / Lovable Hackathon (multi-agent, React, Supabase)
- Database Optimization: 85% query time reduction on 10M+ record PostgreSQL datasets
- Multi-Agent Research Assistant: Planner-Researcher-Writer-Critic with AutoGen + Streamlit

Work Experience:
- Graduate Research Assistant, UIUC (mHealth AI system, SQLite backend, FastAPI)
- NCSA Illinois Computes: Automated reporting pipelines, Power BI dashboards, 60% effort reduction
- Business Intelligence Group, UIUC: ETL pipelines for healthcare payer policy data (Python + SQL)

Best Fit Roles: Data Engineer, ML/AI Engineer, Applied AI Engineer, Backend Engineer, Analytics Engineer
"""

# -------------------------------------------------------
# TITLE EXCLUSIONS - jobs matching these are skipped
# Filters out overly senior roles requiring 8+ years
# -------------------------------------------------------
EXCLUDE_TITLE_KEYWORDS = [
    "staff ",
    "principal ",
    "senior staff",
    "sr. staff",
    "sr staff",
    "director",
    "vp ",
    "vice president",
    "head of",
    "distinguished",
    "fellow",
    "manager",
]

# -------------------------------------------------------
# TARGET JOB TITLE KEYWORDS (case-insensitive match)
# Jobs NOT matching any keyword are skipped before AI call
# -------------------------------------------------------
TARGET_KEYWORDS = [
    "data engineer",
    "ml engineer",
    "machine learning engineer",
    "ai engineer",
    "applied ai",
    "llm engineer",
    "software engineer",
    "backend engineer",
    "backend developer",
    "analytics engineer",
    "data scientist",
    "ai safety",
    "research engineer",
    "platform engineer",
    "full stack",
    "fullstack",
    "full-stack",
    "python engineer",
    "python developer",
    "mlops",
    "data platform",
    "ml platform",
    "ai platform",
]

# -------------------------------------------------------
# COMPANIES LIST
# Types:
#   "greenhouse" - uses Greenhouse ATS free JSON API
#   "lever"      - uses Lever ATS free JSON API
#   "scrape"     - direct HTTP scraping (best effort)
# -------------------------------------------------------
COMPANIES = [
    # ===== GREENHOUSE ATS (free JSON API - most reliable) =====
    # API: https://boards-api.greenhouse.io/v1/boards/{id}/jobs
    {"name": "Anthropic",         "type": "greenhouse", "id": "anthropic"},
    {"name": "Databricks",        "type": "greenhouse", "id": "databricks"},
    {"name": "Stripe",            "type": "greenhouse", "id": "stripe"},
    {"name": "Gusto",             "type": "greenhouse", "id": "gusto"},
    {"name": "Scale AI",          "type": "greenhouse", "id": "scaleai"},
    {"name": "Carta",             "type": "greenhouse", "id": "carta"},
    {"name": "Thumbtack",         "type": "greenhouse", "id": "thumbtack"},
    {"name": "Gong",              "type": "greenhouse", "id": "gongio"},
    {"name": "Postman",           "type": "greenhouse", "id": "postman"},
    {"name": "Harness",           "type": "greenhouse", "id": "harnessinc"},
    {"name": "Zscaler",           "type": "greenhouse", "id": "zscaler"},
    {"name": "Okta",              "type": "greenhouse", "id": "okta"},
    # --- new additions ---
    {"name": "Cloudflare",        "type": "greenhouse", "id": "cloudflare"},
    {"name": "MongoDB",           "type": "greenhouse", "id": "mongodb"},
    {"name": "Coinbase",          "type": "greenhouse", "id": "coinbase"},
    {"name": "Block",             "type": "greenhouse", "id": "block"},
    {"name": "Robinhood",         "type": "greenhouse", "id": "robinhood"},
    {"name": "Airbnb",            "type": "greenhouse", "id": "airbnb"},
    {"name": "Lyft",              "type": "greenhouse", "id": "lyft"},
    {"name": "Twilio",            "type": "greenhouse", "id": "twilio"},
    {"name": "Instacart",         "type": "greenhouse", "id": "instacart"},
    {"name": "Fivetran",          "type": "greenhouse", "id": "fivetran"},

    # ===== LEVER ATS (free JSON API) =====
    # API: https://api.lever.co/v0/postings/{id}?mode=json
    {"name": "Freshworks",        "type": "lever", "id": "freshworks"},

    # ===== SMARTRECRUITERS ATS (free JSON API) =====
    # API: https://api.smartrecruiters.com/v1/companies/{id}/postings
    {"name": "Endava",            "type": "smartrecruiters", "id": "Endava"},
    {"name": "ServiceTitan",      "type": "smartrecruiters", "id": "ServiceTitan"},
    {"name": "Synechron",         "type": "smartrecruiters", "id": "Synechron"},
    {"name": "Globant",           "type": "smartrecruiters", "id": "Globant"},
    {"name": "Slalom Consulting", "type": "smartrecruiters", "id": "Slalom"},
    {"name": "EPAM Systems",      "type": "smartrecruiters", "id": "EPAM"},
    {"name": "Grid Dynamics",     "type": "smartrecruiters", "id": "GridDynamics"},
    {"name": "BairesDev",         "type": "smartrecruiters", "id": "BairesDev"},
    {"name": "Perficient",        "type": "smartrecruiters", "id": "Perficient"},
    {"name": "DataArt",           "type": "smartrecruiters", "id": "DataArt"},
    {"name": "Sprinklr",          "type": "smartrecruiters", "id": "Sprinklr"},
    {"name": "Encora",            "type": "smartrecruiters", "id": "Encora"},
    {"name": "BrowserStack",      "type": "smartrecruiters", "id": "BrowserStack"},
    {"name": "Coda",              "type": "smartrecruiters", "id": "Coda"},
    {"name": "Nutanix",           "type": "smartrecruiters", "id": "Nutanix"},
    # --- new additions ---
    {"name": "OpenAI",            "type": "smartrecruiters", "id": "OpenAI"},
    {"name": "Snowflake",         "type": "smartrecruiters", "id": "Snowflake"},
    {"name": "Hugging Face",      "type": "smartrecruiters", "id": "HuggingFace"},
    {"name": "Cohere",            "type": "smartrecruiters", "id": "Cohere"},
    {"name": "Confluent",         "type": "smartrecruiters", "id": "Confluent"},
    {"name": "dbt Labs",          "type": "smartrecruiters", "id": "dbtLabs"},
    {"name": "Palantir",          "type": "smartrecruiters", "id": "Palantir"},
    {"name": "DoorDash",          "type": "smartrecruiters", "id": "DoorDash"},
    {"name": "Plaid",             "type": "smartrecruiters", "id": "Plaid"},
    {"name": "Uber",              "type": "smartrecruiters", "id": "Uber"},
    {"name": "Netflix",           "type": "smartrecruiters", "id": "Netflix"},
    {"name": "Perplexity",        "type": "smartrecruiters", "id": "Perplexity"},

    # ===== DIRECT SCRAPE (best effort - some may be JS-rendered) =====
    {
        "name": "LTIMindtree",
        "type": "scrape",
        "url": "https://careers.ltimindtree.com/jobs",
        "career_page": "https://careers.ltimindtree.com",
    },
    {
        "name": "Mindtree",  # Now part of LTIMindtree
        "type": "scrape",
        "url": "https://careers.ltimindtree.com/jobs",
        "career_page": "https://careers.ltimindtree.com",
    },
    {
        "name": "Hexaware Technologies",
        "type": "scrape",
        "url": "https://hexaware.com/careers/job-openings/",
        "career_page": "https://hexaware.com/careers",
    },
    {
        "name": "Zensar Technologies",
        "type": "scrape",
        "url": "https://www.zensar.com/careers/job-openings",
        "career_page": "https://www.zensar.com/careers",
    },
    {
        "name": "Persistent Systems",
        "type": "scrape",
        "url": "https://www.persistent.com/careers/current-openings/",
        "career_page": "https://www.persistent.com/careers",
    },
    {
        "name": "Nagarro",
        "type": "scrape",
        "url": "https://www.nagarro.com/en/careers/open-positions",
        "career_page": "https://www.nagarro.com/en/careers",
    },
    {
        "name": "Coforge",
        "type": "scrape",
        "url": "https://www.coforge.com/careers/current-openings",
        "career_page": "https://www.coforge.com/careers",
    },
    {
        "name": "Mphasis",
        "type": "scrape",
        "url": "https://careers.mphasis.com/home.html",
        "career_page": "https://careers.mphasis.com",
    },
    {
        "name": "Virtusa",
        "type": "scrape",
        "url": "https://www.virtusa.com/careers",
        "career_page": "https://www.virtusa.com/careers",
    },
    {
        "name": "Birlasoft",
        "type": "scrape",
        "url": "https://www.birlasoft.com/careers/current-openings",
        "career_page": "https://www.birlasoft.com/careers",
    },
    {
        "name": "Sonata Software",
        "type": "scrape",
        "url": "https://www.sonata-software.com/careers",
        "career_page": "https://www.sonata-software.com/careers",
    },
    {
        "name": "Atos Syntel",
        "type": "scrape",
        "url": "https://careers.atos.net/en/job-offers",
        "career_page": "https://careers.atos.net",
    },
    {
        "name": "KPIT Technologies",
        "type": "scrape",
        "url": "https://www.kpit.com/careers/open-positions/",
        "career_page": "https://www.kpit.com/careers",
    },
    {
        "name": "UST",
        "type": "scrape",
        "url": "https://www.ust.com/en/careers",
        "career_page": "https://www.ust.com/en/careers",
    },
    {
        "name": "L&T Technology Services",
        "type": "scrape",
        "url": "https://www.ltts.com/careers",
        "career_page": "https://www.ltts.com/careers",
    },
    {
        "name": "Softtek",
        "type": "scrape",
        "url": "https://www.softtek.com/en/career-opportunities",
        "career_page": "https://www.softtek.com/en/career-opportunities",
    },
    {
        "name": "Kforce",
        "type": "scrape",
        "url": "https://www.kforce.com/jobs/technology-jobs/",
        "career_page": "https://www.kforce.com/jobs",
    },
    {
        "name": "Insight Global",
        "type": "scrape",
        "url": "https://jobs.insightglobal.com",
        "career_page": "https://jobs.insightglobal.com",
    },
    {
        "name": "Apex Systems",
        "type": "scrape",
        "url": "https://www.apexsystems.com/careers",
        "career_page": "https://www.apexsystems.com/careers",
    },
    {
        "name": "TEKsystems",
        "type": "scrape",
        "url": "https://www.teksystems.com/en/jobs",
        "career_page": "https://www.teksystems.com/en/jobs",
    },
    {
        "name": "Collabera",
        "type": "scrape",
        "url": "https://jobs.collabera.com",
        "career_page": "https://jobs.collabera.com",
    },
    {
        "name": "Thoughtworks",
        "type": "scrape",
        "url": "https://www.thoughtworks.com/careers/jobs",
        "career_page": "https://www.thoughtworks.com/careers",
    },
]

# -------------------------------------------------------
# FAANG + Big Tech - JS-rendered portals, can't be scraped
# These appear as a daily reminder at the bottom of your digest
# Check them manually once a day - they hire heavily for your roles
# -------------------------------------------------------
MANUAL_CHECK = [
    {"name": "Google",    "url": "https://careers.google.com/jobs/results/?category=DATA_ANALYTICS,SOFTWARE_ENGINEERING,TECHNICAL_INFRASTRUCTURE_ENGINEERING"},
    {"name": "Meta",      "url": "https://www.metacareers.com/jobs?teams[0]=Data%20Engineering&teams[1]=Software%20Engineering%20-%20Infrastructure"},
    {"name": "Amazon",    "url": "https://www.amazon.jobs/en/search?base_query=data+engineer+OR+ml+engineer&loc_query=United+States"},
    {"name": "Microsoft", "url": "https://jobs.careers.microsoft.com/global/en/search?q=data%20engineer%20ml%20engineer&lc=United%20States"},
    {"name": "Apple",     "url": "https://jobs.apple.com/en-us/search?team=machine-learning-and-ai-MLAI,apps-and-frameworks-AF"},
]
