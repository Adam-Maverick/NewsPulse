#!/usr/bin/env python3
"""
NewsPulse - Reddit RSS Fetcher
Fetches top posts from r/MachineLearning, r/artificial, r/Singularity.
Respects 2-second delay between requests.
"""

import os
import sys
import json
import xml.etree.ElementTree as ET
import time
from datetime import datetime, timezone, timedelta
from urllib import request
from urllib.error import HTTPError, URLError
from typing import List, Dict, Any


SUBREDDITS = [
    ("MachineLearning", "reddit_ml"),
    ("artificial", "reddit_ai"),
    ("Singularity", "reddit_singularity")
]

HEADERS = {"User-Agent": "NewsPulseBot/1.0 (News Aggregation Service)"}
REQUEST_DELAY = 2  # seconds between Reddit requests


def parse_iso_date(date_str: str) -> datetime:
    """Parse ISO 8601 date format used in Reddit RSS."""
    try:
        # Handle +00:00 format
        date_str = date_str.strip()
        if date_str.endswith('Z'):
            date_str = date_str[:-1] + '+00:00'
        return datetime.fromisoformat(date_str)
    except ValueError:
        return datetime.now(timezone.utc)


def fetch_subreddit(subreddit: str, source_name: str) -> List[Dict[str, Any]]:
    """Fetch top posts from a single subreddit."""
    articles = []
    rss_url = f"https://www.reddit.com/r/{subreddit}/top/.rss?limit=10&t=day"
    
    try:
        req = request.Request(rss_url, headers=HEADERS)
        
        with request.urlopen(req, timeout=30) as response:
            xml_data = response.read()
        
        # Register namespaces
        ns = {
            "atom": "http://www.w3.org/2005/Atom",
            "": "http://www.w3.org/2005/Atom"  # default namespace
        }
        
        root = ET.fromstring(xml_data)
        
        # Reddit uses Atom format: <feed><entry>...</entry></feed>
        entries = root.findall("atom:entry", ns)
        if not entries:
            entries = root.findall("entry")
        
        now = datetime.now(timezone.utc)
        cutoff = now - timedelta(hours=24)
        
        for entry in entries:
            try:
                title_elem = entry.find("atom:title", ns)
                if title_elem is None:
                    title_elem = entry.find("title")
                link_elem = entry.find("atom:link", ns)
                if link_elem is None:
                    link_elem = entry.find("link")
                published_elem = entry.find("atom:published", ns)
                if published_elem is None:
                    published_elem = entry.find("published")
                author_elem = entry.find("atom:author/atom:name", ns)
                if author_elem is None:
                    author_elem = entry.find("author/name")
                
                if title_elem is None or link_elem is None:
                    continue
                
                title = (title_elem.text or "").strip()
                
                # Get URL from link href attribute (Atom format)
                url = link_elem.get("href", "").strip()
                if not url:
                    url = (link_elem.text or "").strip()
                
                # Skip if title too short
                if len(title) < 10:
                    continue
                
                # Parse published date
                pub_date = now
                if published_elem is not None and published_elem.text:
                    pub_date = parse_iso_date(published_elem.text)
                
                # Skip if older than 24 hours
                if pub_date < cutoff:
                    continue
                
                # Get author name
                author = None
                if author_elem is not None and author_elem.text:
                    author = author_elem.text.strip()
                    if author.startswith("u/"):
                        author = author[2:]
                
                article = {
                    "title": title,
                    "url": url,
                    "published_at": pub_date.isoformat(),
                    "summary": None,  # Reddit RSS doesn't provide summaries
                    "author": author
                }
                articles.append(article)
                
            except Exception as e:
                print(f"WARN: Failed to parse Reddit entry: {e}", file=sys.stderr)
                continue
        
        print(f"INFO: Fetched {len(articles)} posts from r/{subreddit}", file=sys.stderr)
        
    except HTTPError as e:
        print(f"ERROR: HTTP {e.code} fetching r/{subreddit}: {e.reason}", file=sys.stderr)
    except URLError as e:
        print(f"ERROR: URL error fetching r/{subreddit}: {e.reason}", file=sys.stderr)
    except ET.ParseError as e:
        print(f"ERROR: XML parse error for r/{subreddit}: {e}", file=sys.stderr)
    except Exception as e:
        print(f"ERROR: Unexpected error fetching r/{subreddit}: {e}", file=sys.stderr)
    
    return articles


def fetch_all_reddit() -> Dict[str, Any]:
    """Fetch all subreddits with delays between requests."""
    all_articles = []
    results_by_sub = {}
    
    for i, (subreddit, source_name) in enumerate(SUBREDDITS):
        # Delay between requests (but not before first)
        if i > 0:
            time.sleep(REQUEST_DELAY)
        
        articles = fetch_subreddit(subreddit, source_name)
        
        # Tag with source
        for article in articles:
            article["source"] = source_name
        
        all_articles.extend(articles)
        results_by_sub[source_name] = len(articles)
    
    result = {
        "source": "reddit_all",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "by_subreddit": results_by_sub,
        "articles": all_articles
    }
    
    print(f"INFO: Total Reddit articles: {len(all_articles)}", file=sys.stderr)
    return result


def main():
    """Main entry point."""
    result = fetch_all_reddit()
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
