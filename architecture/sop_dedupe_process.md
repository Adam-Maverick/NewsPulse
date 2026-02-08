# SOP: Deduplication and Categorization Process

**Purpose**: Define how articles are deduplicated and categorized before storage  
**Applies To**: All articles from fetch layer

---

## 1. Deduplication Flow

### 1.1 Unique Constraint
- **Field**: `url` (exact match)
- **Scope**: 7-day sliding window
- **Method**: Check Supabase before insert

### 1.2 Deduplication Check
```python
# Query existing articles by URL
existing = supabase.table("articles") \
    .select("id") \
    .eq("url", article["url"]) \
    .gte("published_at", now() - 7_days) \
    .execute()

# Skip if exists
if existing.data:
    log.info(f"Duplicate skipped: {article['url']}")
    continue
```

### 1.3 Normalized URL Matching
- Strip trailing slashes
- Remove UTM parameters (`?utm_source=...`)
- Convert to lowercase for comparison

---

## 2. LLM Categorization

### 2.1 Categories
| Category | Description |
|----------|-------------|
| `AI_ML` | Artificial Intelligence, Machine Learning, Deep Learning |
| `Robotics` | Robots, automation, physical systems |
| `Policy` | Regulation, government, ethics, legal |
| `Research` | Academic papers, breakthroughs, science |
| `Business` | Startups, funding, product launches, markets |
| `Other` | None of the above |

### 2.2 Prompt Template
```
Categorize this AI/tech news article into EXACTLY ONE category.

Title: {title}
Summary: {summary or "N/A"}

Categories: AI_ML, Robotics, Policy, Research, Business, Other

Respond with ONLY the category name, nothing else.
```

### 2.3 LLM Configuration
- **Provider**: Groq
- **Model**: `llama-3.3-70b-versatile`
- **Temperature**: 0.1 (deterministic)
- **Max Tokens**: 10

### 2.4 Response Validation
- If response not in valid categories → default to `Other`
- Strip whitespace and normalize case
- Log unexpected responses for review

---

## 3. Processing Pipeline

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐     ┌─────────────┐
│   Fetched   │────▶│   Deduplicate │────▶│  Categorize │────▶│   Store     │
│   Articles  │     │   (URL check) │     │  (LLM)      │     │  (Supabase) │
└─────────────┘     └──────────────┘     └─────────────┘     └─────────────┘
```

### 3.1 Batch Processing
- Process articles in batches of 5
- Log progress: "Processing batch 1/5..."

### 3.2 Error Resilience
- One categorization failure → default to `Other`, continue
- One storage failure → log error, continue with next

---

## 4. Output Schema

```json
{
  "processed_at": "2026-02-08T10:00:00Z",
  "total_fetched": 50,
  "new_articles": 35,
  "duplicates_skipped": 15,
  "categorized": {
    "AI_ML": 20,
    "Robotics": 3,
    "Policy": 2,
    "Research": 5,
    "Business": 4,
    "Other": 1
  }
}
```

---

## 5. Performance Guidelines

| Metric | Target |
|--------|--------|
| Deduplication query | < 100ms |
| LLM categorization | < 500ms per article |
| Total process time | < 5 minutes for 50 articles |

---

## 6. Change Log

| Date | Change | Author |
|------|--------|--------|
| 2026-02-08 | Initial version | System Pilot |
