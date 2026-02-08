#!/usr/bin/env python3
"""
NewsPulse - Email Digest Sender
Sends daily digest emails via Resend API.
"""

import os
import sys
import json
import re
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional


try:
    import requests
except ImportError:
    print("ERROR: requests package not installed. Run: pip install requests", file=sys.stderr)
    sys.exit(1)


def get_resend_config() -> Tuple[Optional[str], Optional[str]]:
    """Get Resend configuration from environment."""
    api_key = os.environ.get("RESEND_API_KEY")
    recipient = os.environ.get("EMAIL_RECIPIENT")
    return api_key, recipient


def mask_email(email: str) -> str:
    """Mask email for logging: a***@example.com"""
    if not email or '@' not in email:
        return "***"
    
    local, domain = email.rsplit('@', 1)
    if len(local) <= 1:
        masked_local = local
    else:
        masked_local = local[0] + '*' * (len(local) - 1)
    
    return f"{masked_local}@{domain}"


def format_article_summary(summary: Optional[str], max_len: int = 150) -> str:
    """Format summary for email display."""
    if not summary:
        return ""
    
    # Strip HTML tags
    text = re.sub(r'<[^>]+>', '', summary)
    text = text.strip()
    
    if len(text) > max_len:
        text = text[:max_len-3] + "..."
    
    return text


def build_html_email(articles: List[Dict[str, Any]], date_str: str) -> str:
    """Build HTML email content with dark theme matching dashboard."""
    article_html = ""
    
    # Category color mapping (matching dashboard)
    CATEGORY_COLORS = {
        "AI_ML": ("#ef4444", "rgba(239, 68, 68, 0.2)"),      # red
        "Robotics": ("#3b82f6", "rgba(59, 130, 246, 0.2)"),   # blue
        "Policy": ("#f59e0b", "rgba(245, 158, 11, 0.2)"),     # amber
        "Research": ("#8b5cf6", "rgba(139, 92, 246, 0.2)"),   # violet
        "Business": ("#10b981", "rgba(16, 185, 129, 0.2)"),   # emerald
        "Other": ("#64748b", "rgba(100, 116, 139, 0.2)"),     # slate
    }
    
    for article in articles:
        title = article.get("title", "Untitled")
        url = article.get("url", "#")
        category = article.get("category", "Other")
        source = article.get("source", "unknown")
        summary = format_article_summary(article.get("summary"))
        
        text_color, bg_color = CATEGORY_COLORS.get(category, CATEGORY_COLORS["Other"])
        
        article_html += f"""
    <div style="margin: 16px 0; padding: 20px; border-radius: 12px; border: 1px solid #1e293b; background: #0f172a;">
      <div style="margin-bottom: 12px;">
        <span style="display: inline-block; background: {bg_color}; color: {text_color}; padding: 4px 12px; border-radius: 20px; font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px;">{category.replace('_', '/')}</span>
        <span style="margin-left: 12px; color: #64748b; font-size: 12px;">{source}</span>
      </div>
      <h3 style="margin: 0 0 12px 0; font-size: 16px; line-height: 1.4;">
        <a href="{url}" style="color: #f8fafc; text-decoration: none; font-weight: 600;">{title}</a>
      </h3>
      <p style="margin: 0; color: #94a3b8; font-size: 14px; line-height: 1.5;">{summary}</p>
      <div style="margin-top: 12px;">
        <a href="{url}" style="display: inline-flex; align-items: center; color: #6366f1; text-decoration: none; font-size: 13px; font-weight: 500;">
          Read article →
        </a>
      </div>
    </div>
"""
    
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>NewsPulse Daily Digest</title>
</head>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; background: #020617; color: #f8fafc;">
  <!-- Header -->
  <div style="text-align: center; margin-bottom: 32px; padding: 24px; border-radius: 16px; background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);">
    <h1 style="margin: 0; font-size: 28px; font-weight: 700; color: #ffffff;">NewsPulse</h1>
    <p style="margin: 8px 0 0 0; font-size: 14px; color: rgba(255,255,255,0.8);">Daily AI News Digest</p>
  </div>
  
  <!-- Stats -->
  <div style="text-align: center; margin-bottom: 24px; padding: 16px; border-radius: 12px; background: #0f172a; border: 1px solid #1e293b;">
    <p style="margin: 0; font-size: 14px; color: #94a3b8;">{date_str} — <strong style="color: #f8fafc;">{len(articles)} articles</strong></p>
  </div>
  
  <!-- Articles -->
  {article_html}
  
  <!-- Footer -->
  <div style="margin-top: 32px; padding-top: 24px; border-top: 1px solid #1e293b; text-align: center;">
    <p style="margin: 0 0 8px 0; font-size: 13px; color: #64748b;">
      Powered by <strong style="color: #94a3b8;">NewsPulse</strong>
    </p>
    <p style="margin: 0; font-size: 12px; color: #475569;">
      Aggregating AI news from Ben's Bites, TechCrunch AI, and Reddit
    </p>
  </div>
</body>
</html>"""
    
    return html


def build_text_email(articles: List[Dict[str, Any]], date_str: str) -> str:
    """Build plain text email content."""
    lines = [
        "NewsPulse Daily Digest",
        "=" * 40,
        f"Date: {date_str}",
        f"Articles: {len(articles)}",
        ""
    ]
    
    for article in articles:
        title = article.get("title", "Untitled")
        url = article.get("url", "")
        category = article.get("category", "Other")
        source = article.get("source", "unknown")
        summary = format_article_summary(article.get("summary"), 100)
        
        lines.extend([
            title,
            f"Category: {category} | Source: {source}",
            url,
            summary if summary else "",
            "-" * 40,
            ""
        ])
    
    lines.extend([
        "Powered by NewsPulse",
        "View dashboard: https://newspulse.ai"
    ])
    
    return "\n".join(lines)


def send_email(articles: List[Dict[str, Any]]) -> bool:
    """Send email digest via Resend API."""
    api_key, recipient = get_resend_config()
    
    if not api_key:
        print("ERROR: RESEND_API_KEY not set", file=sys.stderr)
        return False
    
    if not recipient:
        print("ERROR: EMAIL_RECIPIENT not set", file=sys.stderr)
        return False
    
    # Check minimum threshold
    if len(articles) < 5:
        print(f"INFO: Only {len(articles)} articles, below threshold of 5. Skipping email.")
        return True
    
    # Prepare date
    date_str = datetime.now(timezone.utc).strftime("%B %d, %Y")
    subject = f"NewsPulse Daily Digest - {date_str}"
    
    # Build content
    html_content = build_html_email(articles, date_str)
    text_content = build_text_email(articles, date_str)
    
    # Send via Resend
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Use Resend's default testing domain (onboarding@resend.dev)
        # Change to your verified domain when ready for production
        payload = {
            "from": "NewsPulse <onboarding@resend.dev>",
            "to": [recipient],
            "subject": subject,
            "html": html_content,
            "text": text_content
        }
        
        response = requests.post(
            "https://api.resend.com/emails",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code in [200, 201]:
            data = response.json()
            print(f"INFO: Email sent to {mask_email(recipient)} with {len(articles)} articles")
            print(f"INFO: Email ID: {data.get('id', 'unknown')}")
            return True
        else:
            print(f"ERROR: Email send failed: {response.status_code} - {response.text}", file=sys.stderr)
            return False
            
    except Exception as e:
        print(f"ERROR: Email send exception: {e}", file=sys.stderr)
        return False


def mark_as_emailed(article_ids: List[str]) -> bool:
    """Mark articles as emailed in Supabase."""
    # This is a placeholder - actual implementation would update Supabase
    # For now, we'll just log it
    print(f"INFO: Marked {len(article_ids)} articles as emailed")
    return True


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
            print("INFO: No articles to send")
            return 0
        
        # Send email
        success = send_email(articles)
        return 0 if success else 1
        
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON input: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"ERROR: Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
