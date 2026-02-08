# SOP: Email Digest Sending

**Purpose**: Define daily email digest generation and sending  
**Applies To**: Resend email service

---

## 1. Email Trigger Conditions

### 1.1 Send Criteria
| Condition | Rule |
|-----------|------|
| Minimum Articles | ≥ 5 new articles in last 24h |
| Time Window | Daily at scheduled time |
| Duplicate Prevention | Mark articles as `is_emailed=true` after sending |

### 1.2 Skip Rules
- If `< 5` new articles → Skip send, log: "Below threshold, skipping email"
- If no new articles → Skip send, log: "No new articles"

---

## 2. Email Content

### 2.1 Subject Line
```
NewsPulse Daily Digest - February 8, 2026
```

### 2.2 Article Selection
- **Limit**: Top 10 most relevant articles
- **Sort**: By category priority (AI_ML → Research → Business → Robotics → Policy → Other), then by published_at desc
- **Summary Length**: Max 150 characters

### 2.3 Email Template (HTML)

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>NewsPulse Daily Digest</title>
</head>
<body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
  <h1 style="color: #333;">NewsPulse Daily Digest</h1>
  <p style="color: #666;">{date} — {count} articles</p>
  
  <hr style="border: none; border-top: 1px solid #eee;">
  
  <!-- Articles -->
  <div style="margin: 20px 0;">
    <h3 style="color: #2c3e50;">
      <a href="{url}" style="color: #3498db; text-decoration: none;">{title}</a>
    </h3>
    <p style="color: #666; font-size: 14px;">
      <span style="background: #e74c3c; color: white; padding: 2px 6px; border-radius: 3px; font-size: 12px;">{category}</span>
      <span style="margin-left: 10px;">{source}</span>
    </p>
    <p style="color: #333;">{summary}</p>
  </div>
  
  <hr style="border: none; border-top: 1px solid #eee;">
  
  <p style="color: #999; font-size: 12px;">
    Powered by NewsPulse | <a href="{dashboard_url}">View Dashboard</a>
  </p>
</body>
</html>
```

### 2.4 Plain Text Fallback
```
NewsPulse Daily Digest - {date}
{count} articles

---

{title}
Category: {category} | Source: {source}
{url}

{summary}

---

View full dashboard: {dashboard_url}
```

---

## 3. Resend API Configuration

### 3.1 API Endpoint
```
POST https://api.resend.com/emails
```

### 3.2 Payload
```json
{
  "from": "NewsPulse <digest@newspulse.ai>",
  "to": ["{EMAIL_RECIPIENT}"],
  "subject": "NewsPulse Daily Digest - {date}",
  "html": "{html_content}",
  "text": "{text_content}"
}
```

### 3.3 Authentication
```
Authorization: Bearer {RESEND_API_KEY}
```

---

## 4. Post-Send Actions

### 4.1 Mark as Emailed
```python
supabase.table("articles") \
    .update({"is_emailed": True}) \
    .in_("id", [article["id"] for article in sent_articles]) \
    .execute()
```

### 4.2 Logging
- Log: "Email sent to {recipient} with {count} articles"
- Mask recipient email: "a***@example.com"

---

## 5. Privacy & Security

| Rule | Implementation |
|------|----------------|
| Email masking | Show only first char and domain in logs |
| No PII storage | Only store email hash if needed |
| HTTPS only | All API calls over TLS |

---

## 6. Error Handling

| Error | Action | Retry |
|-------|--------|-------|
| 4xx | Log error, do not retry | No |
| 5xx | Retry once after 5s | Yes (1x) |
| Timeout | Retry once after 5s | Yes (1x) |
| Rate limit | Wait 60s, retry | Yes (1x) |

---

## 7. Change Log

| Date | Change | Author |
|------|--------|--------|
| 2026-02-08 | Initial version | System Pilot |
