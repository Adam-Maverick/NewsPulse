"""
Handshake Script: Ben's Bites RSS Verification
Tests that the Ben's Bites RSS feed is accessible and returns valid articles.
"""

import sys
import requests
import feedparser

def verify_bensbites():
    """Test Ben's Bites RSS feed."""
    
    url = "https://bensbites.com/feed"
    
    headers = {
        'User-Agent': 'NewsPulseBot/1.0 (Research Project)'
    }
    
    print("Testing Ben's Bites RSS feed...")
    print("=" * 50)
    print(f"URL: {url}")
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            feed = feedparser.parse(response.content)
            
            if feed.entries:
                print(f"[OK] Feed parsed successfully")
                print(f"[OK] Found {len(feed.entries)} articles")
                
                # Show first article
                entry = feed.entries[0]
                print(f"\nSample article:")
                print(f"  Title: {entry.get('title', 'N/A')[:60]}...")
                print(f"  Link: {entry.get('link', 'N/A')[:50]}...")
                print(f"  Date: {entry.get('published', entry.get('updated', 'N/A'))}")
                
                print("\n" + "=" * 50)
                print("[OK] Ben's Bites RSS verified")
                return True
            else:
                print("[WARN] Feed accessible but no entries found")
                return False
        else:
            print(f"[FAIL] Unexpected status: {response.status_code}")
            return False
            
    except requests.exceptions.Timeout:
        print("[FAIL] Timeout")
        return False
    except requests.exceptions.RequestException as e:
        print(f"[FAIL] Request error: {e}")
        return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

if __name__ == "__main__":
    success = verify_bensbites()
    sys.exit(0 if success else 1)
