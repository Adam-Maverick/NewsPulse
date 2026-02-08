#!/usr/bin/env python3
"""
NewsPulse - Groq LLM Categorizer
Categorizes articles using Groq Llama 3.3 70B.
"""

import os
import sys
import json
import time
from typing import List, Dict, Any, Optional


try:
    from groq import Groq
except ImportError:
    print("ERROR: groq package not installed. Run: pip install groq", file=sys.stderr)
    sys.exit(1)


# Valid categories per gemini.md
CATEGORIES = ["AI_ML", "Robotics", "Policy", "Research", "Business", "Other"]

PROMPT_TEMPLATE = """Categorize this AI/tech news article into EXACTLY ONE category.

Title: {title}
Summary: {summary}

Categories: AI_ML, Robotics, Policy, Research, Business, Other

AI_ML: Artificial Intelligence, Machine Learning, Deep Learning, Neural Networks
Robotics: Robots, automation, physical systems, hardware
Policy: Regulation, government, ethics, legal, policy debates
Research: Academic papers, scientific breakthroughs, research announcements
Business: Startups, funding, product launches, markets, business strategy
Other: None of the above

Respond with ONLY the category name, nothing else."""


def get_groq_client() -> Optional[Groq]:
    """Initialize Groq client from environment."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("ERROR: GROQ_API_KEY not set in environment", file=sys.stderr)
        return None
    return Groq(api_key=api_key)


def categorize_article(client: Groq, title: str, summary: Optional[str] = None) -> str:
    """Categorize a single article using Groq LLM."""
    try:
        # Clean input to avoid encoding issues
        title = title.encode('utf-8', errors='ignore').decode('utf-8') if title else ""
        summary = (summary.encode('utf-8', errors='ignore').decode('utf-8')[:300] if summary else "N/A")
        
        prompt = PROMPT_TEMPLATE.format(
            title=title,
            summary=summary
        )
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a news categorizer. Respond with exactly one category name."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=10
        )
        
        category = response.choices[0].message.content.strip()
        
        # Normalize and validate
        category = category.upper().replace(" ", "_")
        if category not in CATEGORIES:
            # Try common variations
            if category in ["AI", "ML", "AI/ML", "ARTIFICIAL_INTELLIGENCE"]:
                category = "AI_ML"
            elif category == "ROBOTICS":
                category = "Robotics"
            elif category == "POLICY":
                category = "Policy"
            elif category == "RESEARCH":
                category = "Research"
            elif category == "BUSINESS":
                category = "Business"
            else:
                print(f"WARN: Unexpected category '{category}', defaulting to Other", file=sys.stderr)
                category = "Other"
        
        return category
        
    except Exception as e:
        print(f"ERROR: Groq categorization failed: {e}", file=sys.stderr)
        return "Other"


def categorize_articles(articles: List[Dict[str, Any]], delay: float = 0.5) -> List[Dict[str, Any]]:
    """Categorize a list of articles with rate limiting."""
    client = get_groq_client()
    if not client:
        # Return articles with default category
        for article in articles:
            article["category"] = "Other"
        return articles
    
    categorized = []
    
    for i, article in enumerate(articles):
        try:
            # Rate limiting
            if i > 0:
                time.sleep(delay)
            
            title = article.get("title", "")
            summary = article.get("summary")
            
            category = categorize_article(client, title, summary)
            article["category"] = category
            categorized.append(article)
            
            # Safe print for Windows console
            safe_title = title[:50].encode('ascii', errors='ignore').decode('ascii') if title else "No title"
            print(f"INFO: [{i+1}/{len(articles)}] '{safe_title}...' -> {category}", file=sys.stderr)
            
        except Exception as e:
            print(f"WARN: Failed to categorize article {i+1}: {e}", file=sys.stderr)
            article["category"] = "Other"
            categorized.append(article)
    
    return categorized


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
            print(json.dumps([]))
            return 0
        
        # Categorize
        categorized = categorize_articles(articles)
        
        # Output result
        print(json.dumps(categorized, indent=2))
        return 0
        
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON input: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"ERROR: Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
