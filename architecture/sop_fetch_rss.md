# SOP: Fetch RSS Sources

**Purpose**: Standardize RSS fetching from all NewsPulse sources  
**Applies To**: Ben's Bites, TechCrunch AI, Reddit (r/MachineLearning, r/artificial, r/Singularity)

---

## 1. RSS Source Configuration

| Source | URL | Limit | Auth |
|--------|-----|-------|------|
| Ben's Bites | `https://bensbites.com/feed` | 20 | None |
| TechCrunch AI | `https://techcrunch.com/category/artificial-intelligence/feed/` | 20 | None |
| Reddit r/MachineLearning | `https://www.reddit.com/r/MachineLearning/top/.rss?limit=10&t=day` | 10 | None |
| Reddit r/artificial | `https://www.reddit.com/r/artificial/top/.rss?limit=10&t=day` | 10 | None |
| Reddit r/Singularity | `https://www.reddit.com/r/Singularity/top/.rss?limit=10&t=day` | 10 | None |

---

## 2. Request Standards

### 2.1 Headers (All Sources)
```python
headers = {
    "User-Agent": "NewsPulseBot/1.0 (News Aggregation Service)"
}
```

### 2.2 Reddit-Specific Requirements
- **Mandatory Delay**: 2 seconds between each Reddit request
- **Sequence**: r/MachineLearning → (wait 2s) → r/artificial → (wait 2s) → r/Singularity

---

## 3. Parsing Rules

### 3.1 Ben's Bites & TechCrunch (Standard RSS)
```xml
<item>
  <title>Article Title</title>
  <link>https://example.com/article</link>
  <pubDate>Mon, 08 Feb 2026 10:00:00 GMT</pubDate>
  <description>Summary or full content</description>
</item>
```

**Extract**:
- `title` → text content
- `url` → text content of `<link>`
- `published_at` → parse RFC2822 date
- `summary` → text content of `<description>` (optional)

### 3.2 Reddit RSS
```xml
<entry>
  <title>Post Title</title>
  <link href="https://reddit.com/r/.../comments/..."/>
  <published>2026-02-08T10:00:00+00:00</published>
  <author><name>u/username</name></author>
</entry>
```

**Extract**:
- `title` → text content
- `url` → `href` attribute of `<link>`
- `published_at` → parse ISO8601 date
- `author` → text content (strip "u/" prefix)

---

## 4. Filtering Rules

### 4.1 Freshness Filter
- **Keep Only**: Articles published within last 24 hours
- **Comparison**: `published_at >= now() - 24 hours`

### 4.2 Content Filter
- **Skip if**: Title < 10 characters
- **Skip if**: Non-English characters detected (optional)

---

## 5. Error Handling

| Error | Action | Log |
|-------|--------|-----|
| HTTP 403 | Log warning, skip source | "403 Forbidden: {source}" |
| HTTP 404 | Log error, skip source | "404 Not Found: {source}" |
| Parse Error | Log error, skip article | "Parse failed: {url}" |
| Timeout | Retry once, then skip | "Timeout: {source}" |

**Rule**: One source failing must NOT block other sources.

---

## 6. Output Schema

```json
{
  "source": "bens_bites|techcrunch_ai|reddit_ml|reddit_ai|reddit_singularity",
  "fetched_at": "2026-02-08T10:00:00Z",
  "articles": [
    {
      "title": "string",
      "url": "string",
      "published_at": "ISO8601",
      "summary": "string|None",
      "author": "string|None"
    }
  ]
}
```

---

## 7. Rate Limiting Summary

| Source | Delay | Reason |
|--------|-------|--------|
| Ben's Bites | None | No rate limit observed |
| TechCrunch | None | No rate limit observed |
| Reddit | 2s between calls | Avoid 403 blocks |

---

## 8. Change Log

| Date | Change | Author |
|------|--------|--------|
| 2026-02-08 | Initial version | System Pilot |
