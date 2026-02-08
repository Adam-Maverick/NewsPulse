"""
Handshake Script: Supabase Connection Verification
Tests database connectivity using REST API (since Python client has build issues on Windows).
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import requests

# Load env
env_path = Path(__file__).parent.parent / '.env'
if env_path.exists():
    load_dotenv(env_path)

def verify_supabase():
    """Test Supabase connection using REST API."""
    
    url = os.getenv('SUPABASE_URL')
    key = os.getenv('SUPABASE_KEY')
    
    if not url or not key:
        print("[FAIL] SUPABASE_URL or SUPABASE_KEY not set")
        return False
    
    print(f"Testing Supabase connection...")
    print("=" * 50)
    print(f"URL: {url}")
    print(f"Key: {key[:15]}...")
    
    # Test 1: Health check
    print("\nTest 1: Health check...")
    try:
        health_url = f"{url}/rest/v1/"
        headers = {
            "apikey": key,
            "Authorization": f"Bearer {key}"
        }
        response = requests.get(health_url, headers=headers, timeout=10)
        print(f"  Status: {response.status_code}")
        
        if response.status_code == 200:
            print("  [OK] Supabase REST API is accessible")
        else:
            print(f"  [WARN] Unexpected status: {response.status_code}")
            print(f"  Response: {response.text[:100]}")
    except Exception as e:
        print(f"  [FAIL] Health check error: {e}")
    
    # Test 2: Check if articles table exists
    print("\nTest 2: Checking articles table...")
    try:
        table_url = f"{url}/rest/v1/articles"
        headers = {
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Accept": "application/json"
        }
        
        # Try to get count
        response = requests.get(
            f"{table_url}?select=id&limit=1",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            print("  [OK] Articles table exists and is accessible")
            data = response.json()
            print(f"  Records found: {len(data)}")
            return True
        elif response.status_code == 404:
            print("  [WARN] Articles table does not exist")
            print("\n  To create the table, run this SQL in Supabase SQL Editor:")
            print("  " + "-" * 50)
            print("""  CREATE TABLE IF NOT EXISTS articles (
      id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
      title TEXT NOT NULL,
      url TEXT NOT NULL UNIQUE,
      source TEXT NOT NULL,
      published_at TIMESTAMPTZ NOT NULL,
      summary TEXT,
      category TEXT,
      score INTEGER,
      fetched_at TIMESTAMPTZ DEFAULT NOW(),
      is_emailed BOOLEAN DEFAULT FALSE
  );
  CREATE INDEX idx_articles_source ON articles(source);
  CREATE INDEX idx_articles_published_at ON articles(published_at DESC);
  CREATE INDEX idx_articles_category ON articles(category);
  """)
            print("  " + "-" * 50)
            print("  SQL Editor: https://supabase.com/dashboard/project/_/sql/new")
            return False
        else:
            print(f"  [FAIL] Unexpected status: {response.status_code}")
            print(f"  Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"  [FAIL] Table check error: {e}")
        return False

if __name__ == "__main__":
    success = verify_supabase()
    sys.exit(0 if success else 1)
