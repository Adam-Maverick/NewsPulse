"""
Handshake Script: Ben Bytes RSS Verification
Tests that the Ben Bytes RSS feed is accessible and returns valid articles.
"""

import sys
import time
import feedparser
import requests

def verify_benbytes():
    """Test Ben Bytes RSS feed."""
    
    # Ben Bytes RSS URL (to be confirmed - using common newsletter pattern)
    # Common patterns for Substack newsletters:
    urls_to_try = [
        "https://benbytes.beehiiv.com/feed",
        "https://www.benbytes.com/feed",
        "https://benbytes.substack.com/feed",
        "https://bensbytes.beehiiv.com/feed.xml",
    ]
    
    headers = {
        'User-Agent': 'NewsPulseBot/1.0 (Research Project)'
    }
    
    print("Testing Ben Bytes RSS feed...")
    print("=" * 50)
    
    working_url = None
    
    for url in urls_to_try:
        print(f"\nTrying: {url}")
        try:
            # Use requests first to check status
            response = requests.get(url, headers=headers, timeout=10)
            print(f"  Status: {response.status_code}")
            
            if response.status_code == 200:
                # Parse with feedparser
                feed = feedparser.parse(response.content)
                
                if feed.entries:
                    print(f"  [OK] Feed parsed successfully")
                    print(f"  [OK] Found {len(feed.entries)} articles")
                    
                    # Show first article
                    if feed.entries:
                        entry = feed.entries[0]
                        print(f"\n  Sample article:")
                        print(f"    Title: {entry.get('title', 'N/A')[:60]}...")
                        print(f"    Link: {entry.get('link', 'N/A')[:50]}...")
                        print(f"    Date: {entry.get('published', entry.get('updated', 'N/A'))}")
                    
                    working_url = url
                    break
                else:
                    print(f"  [WARN] Feed accessible but no entries found")
                    
            elif response.status_code == 404:
                print(f"  [FAIL] Not found (404)")
            else:
                print(f"  [FAIL] Unexpected status: {response.status_code}")
                
        except requests.exceptions.Timeout:
            print(f"  [FAIL] Timeout")
        except requests.exceptions.RequestException as e:
            print(f"  [FAIL] Request error: {e}")
        except Exception as e:
            print(f"  [FAIL] Error: {e}")
        
        time.sleep(0.5)  # Be polite
    
    print("\n" + "=" * 50)
    
    if working_url:
        print(f"[OK] Ben Bytes RSS verified: {working_url}")
        print(f"\nAdd this to your environment or config:")
        print(f'BENBYTES_RSS_URL="{working_url}"')
        return True
    else:
        print("[FAIL] Could not find working Ben Bytes RSS feed")
        print("\nPossible issues:")
        print("- RSS URL may be different from common patterns")
        print("- Site may require different User-Agent")
        print("- Feed may be behind authentication")
        print("\nPlease provide the correct RSS URL from the Ben Bytes website")
        return False

if __name__ == "__main__":
    success = verify_benbytes()
    sys.exit(0 if success else 1)
