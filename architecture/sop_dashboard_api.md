# SOP: Dashboard API Structure

**Purpose**: Define API structure and data queries for the NewsPulse dashboard  
**Applies To**: Dashboard data endpoints

---

## 1. API Overview

The dashboard displays AI news articles from the last 24 hours with filtering and categorization.

### 1.1 Data Source
- **Primary**: Supabase `articles` table
- **Cache**: None (query directly for now)

### 1.2 Time Range
- **Default**: Last 24 hours from `published_at`
- **Max**: Last 7 days

---

## 2. Database Schema Reference

```sql
CREATE TABLE articles (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  title TEXT NOT NULL,
  url TEXT UNIQUE NOT NULL,
  source TEXT NOT NULL,
  published_at TIMESTAMPTZ NOT NULL,
  summary TEXT,
  category TEXT NOT NULL,
  score INTEGER,
  fetched_at TIMESTAMPTZ DEFAULT NOW(),
  is_emailed BOOLEAN DEFAULT FALSE
);
```

---

## 3. API Endpoints

### 3.1 GET /api/articles

**Purpose**: Fetch articles for dashboard display

**Query Parameters**:
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `hours` | int | 24 | Time window (1-168) |
| `category` | string | all | Filter by category |
| `source` | string | all | Filter by source |
| `limit` | int | 50 | Max results (1-100) |

**Response**:
```json
{
  "date": "2026-02-08T10:00:00Z",
  "total_articles": 35,
  "by_category": {
    "AI_ML": 20,
    "Robotics": 3,
    "Policy": 2,
    "Research": 5,
    "Business": 4,
    "Other": 1
  },
  "by_source": {
    "bens_bites": 10,
    "techcrunch_ai": 8,
    "reddit_ml": 7,
    "reddit_ai": 5,
    "reddit_singularity": 5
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
      "score": null
    }
  ]
}
```

### 3.2 GET /api/stats

**Purpose**: Get summary statistics

**Response**:
```json
{
  "total_articles_24h": 35,
  "total_articles_7d": 210,
  "top_category": "AI_ML",
  "top_source": "bens_bites",
  "last_updated": "2026-02-08T10:00:00Z"
}
```

---

## 4. Query Patterns

### 4.1 Fetch Recent Articles
```python
supabase.table("articles") \
    .select("*") \
    .gte("published_at", now() - 24_hours) \
    .order("published_at", desc=True) \
    .limit(50) \
    .execute()
```

### 4.2 Category Breakdown
```python
# Fetch all recent, then aggregate in Python
categories = {}
for article in articles:
    cat = article["category"]
    categories[cat] = categories.get(cat, 0) + 1
```

### 4.3 Source Breakdown
Same pattern as category breakdown.

---

## 5. Caching Strategy

### 5.1 Current (No Cache)
- Direct Supabase queries
- Suitable for low traffic

### 5.2 Future (Recommended)
- Cache for 5 minutes
- Invalidate on new article insert

---

## 6. Performance Guidelines

| Query | Target |
|-------|--------|
| Article list | < 500ms |
| Stats | < 200ms |
| Filtered queries | < 500ms |

---

## 7. Security

| Rule | Implementation |
|------|----------------|
| Public endpoint | No auth required |
| Rate limiting | 100 req/min per IP |
| No PII | Exclude `is_emailed` field |

---

## 8. Change Log

| Date | Change | Author |
|------|--------|--------|
| 2026-02-08 | Initial version | System Pilot |
