"""
Handshake Script: Reddit RSS Verification
Tests Reddit RSS feeds for all 3 subreddits.
"""

import sys
import time
import requests
import feedparser

def verify_reddit_rss():
    """Test Reddit RSS feeds for all subreddits."""
    
    subreddits = [
        ('MachineLearning', 'reddit_ml'),
        ('artificial', 'reddit_ai'),  # Changed from 'AI' (lowercase works)
        ('Singularity', 'reddit_singularity')
    ]
    
    # Using top/.rss with daily filter
    base_url = "https://www.reddit.com/r/{}/top/.rss?limit=10&t=day"
    
    headers = {
        'User-Agent': 'NewsPulseBot/1.0 (Personal Research Project - Contact: user@example.com)'
    }
    
    print("Testing Reddit RSS feeds...")
    print("=" * 50)
    
    all_success = True
    working_urls = {}
    
    for subreddit, source_key in subreddits:
        url = base_url.format(subreddit)
        print(f"\nTesting r/{subreddit}...")
        print(f"  URL: {url}")
        
        try:
            response = requests.get(url, headers=headers, timeout=15)
            print(f"  Status: {response.status_code}")
            
            if response.status_code == 200:
                feed = feedparser.parse(response.content)
                
                if feed.entries:
                    print(f"  [OK] Feed parsed successfully")
                    print(f"  [OK] Found {len(feed.entries)} posts")
                    
                    if feed.entries:
                        entry = feed.entries[0]
                        print(f"\n  Sample post:")
                        title = entry.get('title', 'N/A')
                        print(f"    Title: {title[:70]}...")
                        print(f"    Link: {entry.get('link', 'N/A')[:50]}...")
                        print(f"    Date: {entry.get('updated', entry.get('published', 'N/A'))}")
                    
                    working_urls[source_key] = url
                else:
                    print(f"  [WARN] Feed accessible but no entries found")
                    all_success = False
                    
            elif response.status_code == 429:
                print(f"  [FAIL] Rate limited (429) - Reddit is throttling requests")
                print(f"    Wait a few minutes and try again")
                all_success = False
                
            elif response.status_code == 403:
                print(f"  [FAIL] Forbidden (403) - Reddit may be blocking this User-Agent")
                print(f"    Try modifying the User-Agent header")
                all_success = False
                
            elif response.status_code == 404:
                print(f"  [FAIL] Subreddit not found (404)")
                all_success = False
                
            else:
                print(f"  [FAIL] Unexpected status: {response.status_code}")
                all_success = False
                
        except requests.exceptions.Timeout:
            print(f"  [FAIL] Timeout - Reddit may be slow")
            all_success = False
        except requests.exceptions.RequestException as e:
            print(f"  [FAIL] Request error: {e}")
            all_success = False
        except Exception as e:
            print(f"  [FAIL] Error: {e}")
            all_success = False
        
        # Be polite - wait between requests
        time.sleep(2)
    
    print("\n" + "=" * 50)
    
    if working_urls:
        print(f"[OK] Reddit RSS verified for {len(working_urls)}/3 subreddits:")
        for source, url in working_urls.items():
            print(f"  - {source}: {url}")
        
        if len(working_urls) == 3:
            print("\n[OK] All Reddit RSS feeds working")
            return True
        else:
            print(f"\n[WARN] Only {len(working_urls)}/3 feeds working - check errors above")
            return False
    else:
        print("[FAIL] No Reddit RSS feeds accessible")
        print("\nTroubleshooting:")
        print("- Reddit may be rate limiting - wait 5 minutes")
        print("- Try accessing URLs in browser to verify they work")
        print("- Check if subreddits are public (not private/quarantined)")
        return False

if __name__ == "__main__":
    success = verify_reddit_rss()
    sys.exit(0 if success else 1)
