#!/usr/bin/env python3
"""
NewsPulse - Ben's Bites RSS Fetcher
Fetches articles from Ben's Bites RSS feed.
"""

import os
import sys
import json
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from urllib import request
from urllib.error import HTTPError, URLError
from typing import List, Dict, Any


RSS_URL = "https://bensbites.com/feed"
HEADERS = {"User-Agent": "NewsPulseBot/1.0 (News Aggregation Service)"}


def parse_rfc2822_date(date_str: str) -> datetime:
    """Parse RFC 2822 date format used in RSS feeds."""
    try:
        # Remove day name if present
        date_str = date_str.strip()
        if ',' in date_str:
            date_str = date_str.split(',', 1)[1].strip()
        
        # Parse format: 08 Feb 2026 10:00:00 GMT
        return datetime.strptime(date_str, "%d %b %Y %H:%M:%S %Z").replace(tzinfo=timezone.utc)
    except ValueError:
        try:
            return datetime.strptime(date_str, "%d %b %Y %H:%M:%S %z")
        except ValueError:
            return datetime.now(timezone.utc)


def fetch_bensbites() -> List[Dict[str, Any]]:
    """Fetch and parse Ben's Bites RSS feed."""
    articles = []
    
    try:
        req = request.Request(RSS_URL, headers=HEADERS)
        
        with request.urlopen(req, timeout=30) as response:
            xml_data = response.read()
        
        root = ET.fromstring(xml_data)
        
        # RSS 2.0 format: <rss><channel><item>...</item></channel></rss>
        channel = root.find("channel")
        if channel is None:
            print("ERROR: No channel element found", file=sys.stderr)
            return articles
        
        items = channel.findall("item")
        now = datetime.now(timezone.utc)
        cutoff = now - __import__('datetime').timedelta(hours=168)  # 7 days
        
        for item in items[:20]:  # Max 20 articles
            try:
                title_elem = item.find("title")
                link_elem = item.find("link")
                pubdate_elem = item.find("pubDate")
                desc_elem = item.find("description")
                
                if title_elem is None or link_elem is None:
                    continue
                
                title = (title_elem.text or "").strip()
                url = (link_elem.text or "").strip()
                
                # Skip if title too short
                if len(title) < 10:
                    continue
                
                # Parse published date
                pub_date = now
                if pubdate_elem is not None and pubdate_elem.text:
                    pub_date = parse_rfc2822_date(pubdate_elem.text)
                
                # Skip if older than 24 hours
                if pub_date < cutoff:
                    continue
                
                article = {
                    "title": title,
                    "url": url,
                    "published_at": pub_date.isoformat(),
                    "summary": (desc_elem.text or "")[:500] if desc_elem is not None else None,
                    "author": None
                }
                articles.append(article)
                
            except Exception as e:
                print(f"WARN: Failed to parse article: {e}", file=sys.stderr)
                continue
        
        print(f"INFO: Fetched {len(articles)} articles from Ben's Bites", file=sys.stderr)
        
    except HTTPError as e:
        print(f"ERROR: HTTP {e.code} fetching Ben's Bites: {e.reason}", file=sys.stderr)
    except URLError as e:
        print(f"ERROR: URL error fetching Ben's Bites: {e.reason}", file=sys.stderr)
    except ET.ParseError as e:
        print(f"ERROR: XML parse error: {e}", file=sys.stderr)
    except Exception as e:
        print(f"ERROR: Unexpected error: {e}", file=sys.stderr)
    
    return articles


def main():
    """Main entry point."""
    articles = fetch_bensbites()
    
    result = {
        "source": "bens_bites",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "articles": articles
    }
    
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
