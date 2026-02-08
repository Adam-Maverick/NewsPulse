# Project Constitution: Gemini.md

## Project Metadata
- **Name**: NewsPulse - AI News Aggregation Dashboard
- **Created**: 2026-02-08
- **Status**: 🟡 Phase 1 Complete - Reddit RSS Confirmed
- **Pilot**: System Pilot (Antigravity)

---

## 🎯 North Star
Build an interactive dashboard that aggregates, categorizes, and displays the top 10 most relevant AI/tech articles from the last 24 hours across Ben Bytes, The Rundown AI, and Reddit (r/MachineLearning, r/AI, r/Singularity). Deliver via public web dashboard + daily email digest.

---

## 📊 Data Schemas

### Input Schema (Raw Sources)

#### Ben Bytes RSS
```json
{
  "source": "ben_bytes",
  "articles": [
    {
      "title": "string",
      "url": "string",
      "published_at": "ISO8601",
      "summary": "string (optional)"
    }
  ]
}
```

#### The Rundown AI RSS
```json
{
  "source": "rundown_ai",
  "articles": [
    {
      "title": "string",
      "url": "string",
      "published_at": "ISO8601",
      "summary": "string"
    }
  ]
}
```

#### Reddit RSS (CHANGED - No API Required)
```json
{
  "source": "reddit",
  "subreddit": "MachineLearning|AI|Singularity",
  "posts": [
    {
      "title": "string",
      "url": "string",
      "permalink": "string (reddit.com/r/...)",
      "published_at": "RFC2822 date",
      "author": "u/username"
    }
  ]
}
```

**RSS URLs**:
- `https://www.reddit.com/r/MachineLearning/top/.rss?limit=10&t=day`
- `https://www.reddit.com/r/AI/top/.rss?limit=10&t=day`
- `https://www.reddit.com/r/Singularity/top/.rss?limit=10&t=day`

### Output Schema (Payload)

#### Supabase Record (Database)
```json
{
  "id": "uuid",
  "title": "string (max 500 chars)",
  "url": "string (unique index)",
  "source": "enum: ben_bytes | rundown_ai | reddit_ml | reddit_ai | reddit_singularity",
  "published_at": "timestamp with time zone",
  "summary": "text (LLM-generated or original)",
  "category": "enum: AI_ML | Robotics | Policy | Research | Business | Other",
  "score": "integer (optional, not available for Reddit RSS)",
  "fetched_at": "timestamp with time zone",
  "is_emailed": "boolean (default false)"
}
```

#### Email Payload
```json
{
  "recipient": "user@email.com (from env)",
  "subject": "NewsPulse Daily Digest - {date}",
  "articles_count": "integer",
  "articles": [
    {
      "title": "string",
      "url": "string",
      "source": "string",
      "category": "string",
      "summary": "string (150 chars max)"
    }
  ]
}
```

#### Dashboard API Response
```json
{
  "date": "ISO8601",
  "total_articles": "integer",
  "by_category": {
    "AI_ML": 5,
    "Robotics": 2,
    "Policy": 1,
    "Research": 3,
    "Business": 4,
    "Other": 2
  },
  "articles": [
    {
      "id": "uuid",
      "title": "string",
      "url": "string",
      "source": "string",
      "category": "string",
      "summary": "string",
      "published_at": "ISO8601",
      "score": "integer | null"
    }
  ]
}
```

---

## 🔗 Integration Inventory

| Service | Purpose | Auth Required | Status |
|---------|---------|---------------|--------|
| Supabase | PostgreSQL DB, deduplication, persistence | DB_URL, DB_KEY | 🔴 Unverified |
| Ben Bytes RSS | Source feed (XML) | None (public) | 🔴 Unverified |
| The Rundown AI RSS | Source feed (XML) | None (public) | 🔴 Unverified |
| Reddit RSS | Subreddit feeds (XML) | **NONE** ✅ | 🔴 Unverified |
| Resend | Email delivery | RESEND_API_KEY | 🔴 Unverified |
| OpenRouter | LLM categorization | GROQ_API_KEY | 🔴 Unverified |
| Vercel | Dashboard hosting | Optional | 🔴 Unverified |

---

## 📐 Architectural Invariants

1. **Deterministic Logic**: All business logic in `tools/` must be deterministic and testable
2. **LLM Probabilism Only**: Navigation layer handles LLM calls; tools remain deterministic
3. **Data-First**: No code without confirmed schema
4. **Self-Healing**: Errors update SOPs in `architecture/`
5. **.tmp/ Only**: All intermediates stay local; only payload goes to cloud
6. **Deduping**: URL is unique constraint; never duplicate within 7 days
7. **Freshness Filter**: Only articles from last 24 hours (Reddit: `t=day` param)

---

## 🚫 Behavioral Constraints (Do Not Rules)

| # | Rule | Enforcement |
|---|------|-------------|
| 1 | **NO Duplicates**: Never display same article URL twice within 7 days | DB unique constraint on URL |
| 2 | **Freshness Only**: Only collect articles published in last 24 hours | Timestamp filter on fetch |
| 3 | **Rate Limits**: 2-second delay between Reddit RSS requests | Time.sleep(2) between calls |
| 4 | **User-Agent**: Must use custom User-Agent for Reddit RSS | Header: `NewsPulseBot/1.0` |
| 5 | **Content Filter**: Skip articles with <100 chars or non-English | Validation layer in fetch tool |
| 6 | **Top 10 Cap**: Max 10 articles per source per run | Limit parameter in RSS URLs |
| 7 | **Graceful Degradation**: If source fails, log error, continue others | Try/catch per source |
| 8 | **Email Threshold**: Skip email send if <5 new articles | Conditional in email tool |
| 9 | **No Personal Data in Logs**: Email address masked in logs | Log sanitization |
| 10 | **Public Dashboard**: No auth required; no PII exposed | UI design constraint |

---

## 🔄 Change Log

| Date | Change | Trigger |
|------|--------|---------|
| 2026-02-08 | Initialized gemini.md | Protocol 0 |
| 2026-02-08 | Defined Data Schemas, Integrations, Behavioral Rules | Phase 1 |
| 2026-02-08 | **CHANGED**: Reddit API → Reddit RSS (no auth required) | User request |

---

## 📝 Maintenance Log

*Record long-term learnings, API quirks, and stability notes here*

