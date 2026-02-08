"""
Handshake Script: Environment Variable Verification
Tests that all required .env variables are present and non-empty.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

def check_env():
    """Verify all required environment variables are set."""
    
    # Load .env file
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        print(f"[OK] Loaded .env from {env_path}")
    else:
        print(f"[FAIL] .env file not found at {env_path}")
        print("  Please copy .env.example to .env and fill in your credentials")
        return False
    
    # Required variables
    required_vars = [
        'SUPABASE_URL',
        'SUPABASE_KEY',
        'RESEND_API_KEY',
        'EMAIL_RECIPIENT',
        'OPENROUTER_API_KEY'
    ]
    
    print("\nChecking environment variables...")
    print("=" * 50)
    
    all_present = True
    for var in required_vars:
        value = os.getenv(var)
        if value and value.strip():
            # Mask sensitive values
            if 'KEY' in var or 'SECRET' in var:
                masked = value[:10] + "..." + value[-4:] if len(value) > 15 else "***"
                print(f"[OK] {var}: {masked}")
            else:
                print(f"[OK] {var}: {value}")
        else:
            print(f"[FAIL] {var}: MISSING or EMPTY")
            all_present = False
    
    print("=" * 50)
    
    if all_present:
        print("[OK] All environment variables present")
        return True
    else:
        print("[FAIL] Some environment variables are missing")
        print("\nTo fix:")
        print("1. Copy .env.example to .env")
        print("2. Fill in your credentials")
        print("3. Re-run this script")
        return False

if __name__ == "__main__":
    success = check_env()
    sys.exit(0 if success else 1)
