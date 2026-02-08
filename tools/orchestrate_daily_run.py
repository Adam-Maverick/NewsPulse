#!/usr/bin/env python3
"""
NewsPulse - Master Orchestrator
Coordinates the full daily pipeline: Fetch → Categorize → Store → Email
"""

import os
import sys
import json
import subprocess
from datetime import datetime, timezone
from typing import List, Dict, Any


def run_tool(script_name: str, input_data: str = None) -> tuple[bool, Any]:
    """Run a Python tool and return (success, output)."""
    try:
        cmd = [sys.executable, f"tools/{script_name}"]
        
        result = subprocess.run(
            cmd,
            input=input_data,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode != 0:
            print(f"ERROR: {script_name} failed with exit code {result.returncode}:", file=sys.stderr)
            if result.stderr:
                print(f"Stderr: {result.stderr}", file=sys.stderr)
            if result.stdout:
                print(f"Stdout: {result.stdout[:500]}", file=sys.stderr)
            return False, None
        
        # Parse JSON output
        try:
            output = json.loads(result.stdout)
            return True, output
        except json.JSONDecodeError:
            # Return raw stdout if not JSON
            return True, result.stdout
            
    except subprocess.TimeoutExpired:
        print(f"ERROR: {script_name} timed out", file=sys.stderr)
        return False, None
    except Exception as e:
        print(f"ERROR: Failed to run {script_name}: {e}", file=sys.stderr)
        return False, None


def fetch_all_sources() -> List[Dict[str, Any]]:
    """Fetch articles from all RSS sources."""
    all_articles = []
    
    print("\n=== Phase 1: Fetching Articles ===")
    
    # Fetch Ben's Bites
    print("\n[1/4] Fetching Ben's Bites...")
    success, result = run_tool("fetch_bensbites.py")
    if success and isinstance(result, dict) and "articles" in result:
        for article in result["articles"]:
            article["source"] = "bens_bites"
        all_articles.extend(result["articles"])
        print(f"      [OK] Fetched {len(result['articles'])} articles")
    else:
        print(f"      [FAIL] Failed (success={success}, has_articles={isinstance(result, dict) and 'articles' in result})")
    
    # Fetch TechCrunch AI
    print("\n[2/4] Fetching TechCrunch AI...")
    success, result = run_tool("fetch_techcrunch_ai.py")
    if success and isinstance(result, dict) and "articles" in result:
        for article in result["articles"]:
            article["source"] = "techcrunch_ai"
        all_articles.extend(result["articles"])
        print(f"      [OK] Fetched {len(result['articles'])} articles")
    else:
        print(f"      [FAIL] Failed (success={success}, has_articles={isinstance(result, dict) and 'articles' in result})")
    
    # Fetch Reddit (all 3 subreddits with delays built-in)
    print("\n[3/4] Fetching Reddit (r/MachineLearning, r/artificial, r/Singularity)...")
    success, result = run_tool("fetch_reddit_rss.py")
    if success and isinstance(result, dict) and "articles" in result:
        # Articles already have source tag from fetch_reddit_rss.py
        all_articles.extend(result["articles"])
        total = len(result["articles"])
        by_sub = result.get("by_subreddit", {})
        print(f"      [OK] Fetched {total} articles (ML: {by_sub.get('reddit_ml', 0)}, AI: {by_sub.get('reddit_ai', 0)}, Sing: {by_sub.get('reddit_singularity', 0)})")
    else:
        print(f"      [FAIL] Failed (success={success}, has_articles={isinstance(result, dict) and 'articles' in result})")
    
    print(f"\n[OK] Total fetched: {len(all_articles)} articles")
    return all_articles


def categorize_articles(articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Categorize articles using Groq LLM."""
    print("\n=== Phase 2: Categorizing Articles ===")
    
    if not articles:
        print("No articles to categorize")
        return []
    
    # Pass articles to categorize_groq.py via stdin
    input_json = json.dumps(articles)
    success, result = run_tool("categorize_groq.py", input_json)
    
    if success and isinstance(result, list):
        print(f"[OK] Categorized {len(result)} articles")
        
        # Show category breakdown
        categories = {}
        for article in result:
            cat = article.get("category", "Other")
            categories[cat] = categories.get(cat, 0) + 1
        
        print("\n  Category breakdown:")
        for cat, count in sorted(categories.items()):
            print(f"    - {cat}: {count}")
        
        return result
    else:
        print("[FAIL] Categorization failed")
        # Return articles with default category
        for article in articles:
            article["category"] = "Other"
        return articles


def store_articles(articles: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Store articles in Supabase with deduplication."""
    print("\n=== Phase 3: Storing Articles ===")
    
    if not articles:
        print("No articles to store")
        return {"stored": 0, "duplicates": 0, "errors": 0}
    
    # Pass articles to store_supabase.py via stdin
    input_json = json.dumps(articles)
    success, result = run_tool("store_supabase.py", input_json)
    
    if success and isinstance(result, dict):
        stored = result.get("stored", 0)
        duplicates = result.get("duplicates", 0)
        errors = result.get("errors", 0)
        
        print(f"[OK] Stored: {stored}")
        print(f"  Duplicates skipped: {duplicates}")
        print(f"  Errors: {errors}")
        
        return result
    else:
        print("[FAIL] Storage failed")
        return {"stored": 0, "duplicates": 0, "errors": len(articles)}


def send_digest_email(articles: List[Dict[str, Any]]) -> bool:
    """Send daily digest email."""
    print("\n=== Phase 4: Sending Email Digest ===")
    
    if len(articles) < 5:
        print(f"Only {len(articles)} articles, below threshold of 5. Skipping email.")
        return True
    
    # Sort by category priority, then by date
    priority = {"AI_ML": 0, "Research": 1, "Business": 2, "Robotics": 3, "Policy": 4, "Other": 5}
    sorted_articles = sorted(
        articles,
        key=lambda x: (priority.get(x.get("category", "Other"), 5), x.get("published_at", "")),
        reverse=False
    )[:10]  # Top 10
    
    print(f"Sending email with {len(sorted_articles)} articles...")
    
    # Pass articles to send_email.py via stdin
    input_json = json.dumps({"articles": sorted_articles})
    success, result = run_tool("send_email.py", input_json)
    
    if success:
        print("[OK] Email sent successfully")
        return True
    else:
        print("[FAIL] Email send failed")
        return False


def generate_report(start_time: datetime, results: Dict[str, Any]) -> None:
    """Generate and print execution report."""
    end_time = datetime.now(timezone.utc)
    duration = (end_time - start_time).total_seconds()
    
    print("\n" + "=" * 50)
    print("NewsPulse Daily Run - Complete")
    print("=" * 50)
    print(f"Started:  {start_time.strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print(f"Finished: {end_time.strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print(f"Duration: {duration:.1f}s")
    print("-" * 50)
    print("Summary:")
    print(f"  Articles fetched:    {results.get('fetched', 0)}")
    print(f"  Articles stored:     {results.get('stored', 0)}")
    print(f"  Duplicates skipped:  {results.get('duplicates', 0)}")
    print(f"  Email sent:          {'Yes' if results.get('email_sent') else 'No'}")
    print("=" * 50)


def main():
    """Main orchestration flow."""
    start_time = datetime.now(timezone.utc)
    
    print("=" * 50)
    print("NewsPulse - Daily Orchestration")
    print("=" * 50)
    print(f"Started at: {start_time.strftime('%Y-%m-%d %H:%M:%S UTC')}")
    
    results = {
        "fetched": 0,
        "stored": 0,
        "duplicates": 0,
        "email_sent": False
    }
    
    try:
        # Phase 1: Fetch
        articles = fetch_all_sources()
        results["fetched"] = len(articles)
        
        if not articles:
            print("\nNo articles fetched. Exiting.")
            generate_report(start_time, results)
            return 0
        
        # Phase 2: Categorize
        categorized = categorize_articles(articles)
        
        # Phase 3: Store
        storage_result = store_articles(categorized)
        results["stored"] = storage_result.get("stored", 0)
        results["duplicates"] = storage_result.get("duplicates", 0)
        
        # Phase 4: Email
        results["email_sent"] = send_digest_email(categorized)
        
        generate_report(start_time, results)
        return 0
        
    except KeyboardInterrupt:
        print("\n\nInterrupted by user", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"\n\nFATAL ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
