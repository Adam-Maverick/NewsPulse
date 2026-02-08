"""
Handshake Script: Resend Email Verification
Tests that Resend API key is valid and can send emails.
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
    import resend
except ImportError:
    print("Installing resend...")
    os.system(f"{sys.executable} -m pip install resend -q")
    import resend

def verify_resend():
    """Test Resend API and send a test email."""
    
    api_key = os.getenv('RESEND_API_KEY')
    recipient = os.getenv('EMAIL_RECIPIENT')
    
    print("Testing Resend Email API...")
    print("=" * 50)
    
    # Check env vars
    if not api_key:
        print("[FAIL] RESEND_API_KEY not set")
        return False
    
    if not recipient:
        print("[FAIL] EMAIL_RECIPIENT not set")
        return False
    
    print(f"API Key: {api_key[:10]}...{api_key[-4:]}")
    print(f"Recipient: {recipient}")
    print()
    
    # Validate API key format
    if not api_key.startswith('re_'):
        print("[FAIL] Invalid API key format - Resend keys start with 're_'")
        return False
    
    # Set API key
    resend.api_key = api_key
    
    try:
        # Test API key by sending a test email
        print("Sending test email...")
        
        params = {
            "from": "NewsPulse <onboarding@resend.dev>",
            "to": [recipient],
            "subject": "NewsPulse - Test Email",
            "html": """
            <html>
            <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #333;">NewsPulse Test Email</h2>
                <p>This is a test email from NewsPulse.</p>
                <p>If you're receiving this, your Resend integration is working correctly!</p>
                <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
                <p style="color: #666; font-size: 12px;">
                    This is an automated test from the NewsPulse setup process.
                </p>
            </body>
            </html>
            """
        }
        
        email = resend.Emails.send(params)
        
        print(f"[OK] Test email sent successfully!")
        print(f"  Email ID: {email['id']}")
        print(f"  Recipient: {recipient}")
        print(f"\n[WARN] Check your inbox (and spam folder) for the test email")
        print(f"  From: onboarding@resend.dev")
        print(f"  Subject: NewsPulse - Test Email")
        
        return True
        
    except Exception as e:
        error_str = str(e)
        
        if '401' in error_str or 'unauthorized' in error_str.lower():
            print(f"[FAIL] Authentication failed - Invalid API key")
            print(f"  Check your RESEND_API_KEY in .env")
            
        elif '403' in error_str or 'forbidden' in error_str.lower():
            print(f"[FAIL] Forbidden - Your API key may not have email sending permissions")
            
        elif '400' in error_str:
            print(f"[FAIL] Bad request - Check recipient email format")
            print(f"  Recipient: {recipient}")
            
        elif '429' in error_str:
            print(f"[FAIL] Rate limited - Too many requests")
            
        else:
            print(f"[FAIL] Error sending email: {e}")
        
        return False

if __name__ == "__main__":
    success = verify_resend()
    sys.exit(0 if success else 1)
