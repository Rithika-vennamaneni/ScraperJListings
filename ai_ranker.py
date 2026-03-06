"""
AI Ranker - uses OpenAI gpt-4o-mini to score jobs by fit.

COST OPTIMIZATION:
- Uses gpt-4o-mini (~$0.15/1M input tokens) - cheapest capable model
- Sends ALL new jobs in ONE single API call (not one call per job)
- Truncates description to MAX_DESC_CHARS before sending
- Skips AI entirely if no new jobs pass the keyword filter
- Typical cost per daily run: $0.01 - $0.05
"""

import json
import os
from openai import OpenAI
from config import OPENAI_MODEL, RESUME_SUMMARY, MAX_DESC_CHARS, AI_BATCH_LIMIT


def rank_jobs(jobs: list[dict]) -> list[dict]:
    """
    Score each job 1-10 for fit with the candidate profile.
    Returns the same jobs list with 'fit_score' and 'fit_reason' added.
    Falls back gracefully if API call fails.
    """
    if not jobs:
        return jobs

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("  [ai] WARNING: OPENAI_API_KEY not set - skipping AI ranking")
        for job in jobs:
            job["fit_score"] = None
            job["fit_reason"] = "AI ranking skipped - no API key"
        return jobs

    # If too many jobs, skip AI to avoid unexpected cost
    if len(jobs) > AI_BATCH_LIMIT:
        print(f"  [ai] {len(jobs)} new jobs exceeds batch limit ({AI_BATCH_LIMIT}) - skipping AI ranking")
        for job in jobs:
            job["fit_score"] = None
            job["fit_reason"] = "Too many new jobs - run again tomorrow for AI ranking"
        return jobs

    # Build compact job list for the prompt (truncate descriptions)
    job_lines = []
    for i, job in enumerate(jobs):
        desc = (job.get("description") or "")[:MAX_DESC_CHARS]
        job_lines.append(
            f"{i+1}. [{job['company']}] {job['title']} | {job.get('location','')} | {desc}"
        )
    jobs_text = "\n".join(job_lines)

    prompt = f"""You are a job fit evaluator. Score each job for the candidate below.

CANDIDATE PROFILE:
{RESUME_SUMMARY.strip()}

JOBS TO EVALUATE (one per line):
{jobs_text}

INSTRUCTIONS:
- Score each job 1-10 for fit (10 = perfect match).
- Prioritize: Data Engineer, ML Engineer, Applied AI, Backend Engineer, Analytics Engineer.
- Penalize: too senior (Staff/Principal/Director), off-track (QA, Sales, Marketing).
- Return ONLY a valid JSON array, no other text.

FORMAT:
[{{"job_num": 1, "fit_score": 8}}, {{"job_num": 2, "fit_score": 4}}]"""

    client = OpenAI(api_key=api_key)
    try:
        print(f"  [ai] Sending {len(jobs)} jobs to {OPENAI_MODEL}...")
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=len(jobs) * 25 + 50,   # ~25 tokens per job entry
        )
        raw = response.choices[0].message.content.strip()

        # Strip markdown code fences if model wraps response
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
            raw = raw.strip()

        # Parse JSON response
        results = json.loads(raw)
        result_map = {r["job_num"]: r for r in results}

        for i, job in enumerate(jobs):
            res = result_map.get(i + 1, {})
            job["fit_score"] = res.get("fit_score")
            job["fit_reason"] = ""  # disabled to save tokens

        # Estimate cost for user's info
        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens
        cost = (input_tokens / 1_000_000 * 0.15) + (output_tokens / 1_000_000 * 0.60)
        print(f"  [ai] Done. Tokens used: {input_tokens}in + {output_tokens}out | Estimated cost: ${cost:.4f}")

    except json.JSONDecodeError as e:
        print(f"  [ai] JSON parse error: {e} - applying default scores")
        for job in jobs:
            job["fit_score"] = None
            job["fit_reason"] = "AI parse error - review manually"
    except Exception as e:
        print(f"  [ai] API error: {e} - skipping AI ranking")
        for job in jobs:
            job["fit_score"] = None
            job["fit_reason"] = f"AI error: {e}"

    return jobs
