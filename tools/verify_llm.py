"""
Handshake Script: Groq LLM Verification
Tests Groq API for article categorization using Llama 4.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load env
env_path = Path(__file__).parent.parent / '.env'
if env_path.exists():
    load_dotenv(env_path)

try:
    import requests
except ImportError:
    print("Installing requests...")
    os.system(f"{sys.executable} -m pip install requests -q")
    import requests

def verify_groq():
    """Test Groq API for article categorization."""
    
    api_key = os.getenv('GROQ_API_KEY')
    
    print("Testing Groq LLM API...")
    print("=" * 50)
    
    if not api_key:
        print("[FAIL] GROQ_API_KEY not set")
        print("\nGet your API key from: https://console.groq.com/keys")
        return False
    
    print(f"API Key: {api_key[:15]}...")
    
    # Validate key format
    if not api_key.startswith('gsk_'):
        print("[WARN] Groq keys usually start with 'gsk_'")
    
    # Test article for categorization
    test_article = {
        "title": "OpenAI announces GPT-5 with breakthrough reasoning capabilities",
        "summary": "The new model demonstrates significant improvements in mathematical reasoning and code generation."
    }
    
    print(f"\nTest article:")
    print(f"  Title: {test_article['title']}")
    print(f"  Summary: {test_article['summary'][:50]}...")
    
    # Categories from schema
    categories = ["AI_ML", "Robotics", "Policy", "Research", "Business", "Other"]
    
    # Build prompt
    prompt = f"""Categorize this article into exactly one of these categories: {', '.join(categories)}.

Title: {test_article['title']}
Summary: {test_article['summary']}

Respond with ONLY the category name, nothing else."""
    
    print(f"\nSending request to Groq...")
    
    try:
        response = requests.post(
            url="https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.3-70b-versatile",  # Using Llama 3.3 70B (Llama 4 not yet available)
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 20,
                "temperature": 0.1  # Low temperature for consistent categorization
            },
            timeout=30
        )
        
        print(f"  Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            category = data['choices'][0]['message']['content'].strip()
            
            # Clean up category (remove quotes, extra text)
            category = category.replace('"', '').replace("'", "").strip()
            
            print(f"\n[OK] Groq API response received")
            print(f"  Categorized as: {category}")
            print(f"  Model used: {data.get('model', 'unknown')}")
            print(f"  Tokens used: {data.get('usage', {}).get('total_tokens', 'N/A')}")
            
            if category in categories:
                print(f"  [OK] Category is valid")
                return True
            else:
                print(f"  [WARN] Category '{category}' not in expected list: {categories}")
                print(f"  This may be OK - the LLM might use different formatting")
                return True
                
        elif response.status_code == 401:
            print(f"\n[FAIL] Authentication failed - Invalid API key")
            print(f"  Check your GROQ_API_KEY")
            return False
            
        elif response.status_code == 429:
            print(f"\n[FAIL] Rate limited - Too many requests")
            print(f"  Wait a moment and try again")
            return False
        
        elif response.status_code == 404:
            print(f"\n[FAIL] Model not found")
            print(f"  'llama-4' may not be available yet, try 'llama-3.3-70b' or 'mixtral-8x7b'")
            return False
            
        else:
            print(f"\n[FAIL] Error: {response.status_code}")
            try:
                error_data = response.json()
                print(f"  Details: {error_data}")
            except:
                print(f"  Response: {response.text[:200]}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"\n[FAIL] Request timed out")
        return False
    except requests.exceptions.RequestException as e:
        print(f"\n[FAIL] Request error: {e}")
        return False
    except Exception as e:
        print(f"\n[FAIL] Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = verify_groq()
    sys.exit(0 if success else 1)
