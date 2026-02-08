# Findings Log

**Project**: NewsPulse - AI News Aggregation Dashboard  
**Created**: 2026-02-08  
**Last Updated**: 2026-02-08

---

## 🔍 Research Findings

### 1. Supabase
**Status**: ✅ Working
**URL**: https://qbatnhzxmdsrojxndodf.supabase.co
**Table**: `articles` created successfully
**Connection**: REST API verified

---

### 2. Final RSS Sources (All Working)

| Source | RSS URL | Status | Posts |
|--------|---------|--------|-------|
| Ben's Bites | `https://bensbites.com/feed` | ✅ | 20 |
| TechCrunch AI | `https://techcrunch.com/category/artificial-intelligence/feed/` | ✅ | 20 |
| r/MachineLearning | `reddit.com/r/MachineLearning/top/.rss?limit=10&t=day` | ✅ | 10 |
| r/artificial | `reddit.com/r/artificial/top/.rss?limit=10&t=day` | ✅ | 6 |
| r/Singularity | `reddit.com/r/Singularity/top/.rss?limit=10&t=day` | ✅ | 10 |

---

### 3. Email Service (Resend)
**Status**: ✅ Working
**Test Email**: Delivered successfully

---

### 4. LLM API (Groq)
**Status**: ✅ Working
**Model**: `llama-3.3-70b-versatile`

**Note**: Llama 4 requested but not yet available on Groq. Using Llama 3.3 70B instead (excellent performance for categorization).

**Get Key**: https://console.groq.com/keys

---

## 💡 Key Discoveries

1. **r/artificial** (lowercase) is the correct subreddit name
2. **Reddit User-Agent** must be browser-like to avoid 403 errors
3. **Supabase REST API** works reliably on Windows (avoids Python client build issues)
4. **Groq Llama 3.3 70B** categorizes accurately (test: "AI_ML" for AI article)

---

## ⚠️ Constraints & Limitations

| Constraint | Impact | Mitigation |
|------------|--------|------------|
| Reddit RSS no upvotes | Can't rank by popularity | Sort by time, use LLM relevance |
| Reddit rate limiting | 403 after repeated requests | 2-second delays between calls |
| Llama 4 unavailable | Using Llama 3.3 70B instead | Same quality, faster/cheaper |

---

## 🔗 Verified Resource Links

| Source | URL | Status |
|--------|-----|--------|
| Ben's Bites RSS | https://bensbites.com/feed | ✅ |
| TechCrunch AI RSS | https://techcrunch.com/category/artificial-intelligence/feed/ | ✅ |
| Reddit RSS | All 3 subreddits | ✅ |
| Supabase Dashboard | https://supabase.com/dashboard/project/qbatnhzxmdsrojxndodf | ✅ |
| Groq Console | https://console.groq.com/keys | ✅ |

---

## 📝 Phase 2 Final Status: ALL TESTS PASSED ✅

| Test | Status |
|------|--------|
| Environment Variables | ✅ All present |
| All RSS Sources | ✅ Working |
| Resend Email | ✅ Working |
| Supabase | ✅ Working |
| Groq LLM | ✅ Working |

**Gate Status**: ✅ Phase 2 Complete - Ready for Phase 3

