#!/usr/bin/env python3
"""
NewsPulse - Supabase Storage
Stores articles with deduplication (URL unique constraint).
"""

import os
import sys
import json
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional, Tuple


try:
    import requests
except ImportError:
    print("ERROR: requests package not installed. Run: pip install requests", file=sys.stderr)
    sys.exit(1)


def get_supabase_config() -> Tuple[Optional[str], Optional[str]]:
    """Get Supabase credentials from environment."""
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    return url, key


def normalize_url(url: str) -> str:
    """Normalize URL for comparison."""
    url = url.strip().lower()
    # Remove trailing slash
    url = url.rstrip('/')
    # Remove UTM parameters
    if '?' in url:
        base, params = url.split('?', 1)
        params = [p for p in params.split('&') if not p.startswith('utm_')]
        if params:
            url = base + '?' + '&'.join(params)
        else:
            url = base
    return url


def check_duplicate(url: str, supabase_url: str, supabase_key: str) -> bool:
    """Check if URL already exists in last 7 days."""
    try:
        headers = {
            "apikey": supabase_key,
            "Authorization": f"Bearer {supabase_key}",
            "Content-Type": "application/json"
        }
        
        # Calculate cutoff date (7 days ago)
        cutoff = datetime.now(timezone.utc) - timedelta(days=7)
        cutoff_str = cutoff.isoformat()
        
        # Query for existing URL within 7 days
        query_url = f"{supabase_url}/rest/v1/articles"
        params = {
            "select": "id",
            "url": f"eq.{url}",
            "published_at": f"gte.{cutoff_str}"
        }
        
        response = requests.get(query_url, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return len(data) > 0
        else:
            print(f"WARN: Duplicate check failed: {response.status_code}", file=sys.stderr)
            return False
            
    except Exception as e:
        print(f"WARN: Duplicate check error: {e}", file=sys.stderr)
        return False


def insert_article(article: Dict[str, Any], supabase_url: str, supabase_key: str) -> bool:
    """Insert a single article into Supabase."""
    try:
        headers = {
            "apikey": supabase_key,
            "Authorization": f"Bearer {supabase_key}",
            "Content-Type": "application/json",
            "Prefer": "return=minimal"
        }
        
        # Prepare payload
        payload = {
            "title": article["title"][:500],  # Max 500 chars
            "url": article["url"],
            "source": article.get("source", "unknown"),
            "published_at": article["published_at"],
            "summary": article.get("summary"),
            "category": article.get("category", "Other"),
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "is_emailed": False
        }
        
        response = requests.post(
            f"{supabase_url}/rest/v1/articles",
            headers=headers,
            json=payload,
            timeout=10
        )
        
        if response.status_code in [200, 201]:
            return True
        elif response.status_code == 409:
            # Unique constraint violation
            print(f"WARN: Duplicate URL (409): {article['url'][:80]}", file=sys.stderr)
            return False
        else:
            print(f"ERROR: Insert failed: {response.status_code} - {response.text}", file=sys.stderr)
            return False
            
    except Exception as e:
        print(f"ERROR: Insert exception: {e}", file=sys.stderr)
        return False


def store_articles(articles: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Store articles with deduplication."""
    supabase_url, supabase_key = get_supabase_config()
    
    if not supabase_url or not supabase_key:
        print("ERROR: SUPABASE_URL or SUPABASE_KEY not set", file=sys.stderr)
        return {"success": False, "stored": 0, "duplicates": 0, "errors": len(articles)}
    
    results = {
        "success": True,
        "stored": 0,
        "duplicates": 0,
        "errors": 0,
        "stored_ids": []
    }
    
    for article in articles:
        try:
            url = article.get("url", "")
            if not url:
                print("WARN: Article missing URL, skipping", file=sys.stderr)
                results["errors"] += 1
                continue
            
            # Check for duplicate
            if check_duplicate(url, supabase_url, supabase_key):
                print(f"INFO: Duplicate skipped: {url[:80]}...")
                results["duplicates"] += 1
                continue
            
            # Insert article
            if insert_article(article, supabase_url, supabase_key):
                results["stored"] += 1
                print(f"INFO: Stored: {article['title'][:60]}...")
            else:
                results["errors"] += 1
                
        except Exception as e:
            print(f"ERROR: Failed to store article: {e}", file=sys.stderr)
            results["errors"] += 1
    
    return results


def main():
    """Main entry point - accepts JSON from stdin."""
    try:
        # Read articles from stdin
        input_data = sys.stdin.read()
        if not input_data:
            print("ERROR: No input provided", file=sys.stderr)
            return 1
        
        data = json.loads(input_data)
        
        # Handle different input formats
        if isinstance(data, list):
            articles = data
        elif isinstance(data, dict) and "articles" in data:
            articles = data["articles"]
        else:
            print("ERROR: Expected list of articles or object with 'articles' key", file=sys.stderr)
            return 1
        
        if not articles:
            result = {"success": True, "stored": 0, "duplicates": 0, "errors": 0}
            print(json.dumps(result, indent=2))
            return 0
        
        # Store articles
        results = store_articles(articles)
        
        # Output result
        print(json.dumps(results, indent=2))
        return 0 if results["success"] else 1
        
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON input: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"ERROR: Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
