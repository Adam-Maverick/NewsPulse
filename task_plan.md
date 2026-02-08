# Task Plan: B.L.A.S.T. Protocol Execution

## Project: NewsPulse - AI News Aggregation Dashboard
**Created**: 2026-02-08  
**Last Updated**: 2026-02-08  
**Pilot**: System Pilot

---

## ✅ Phase 0: Initialization
- [x] Create `gemini.md` - Project Constitution
- [x] Create `task_plan.md` - This file
- [x] Create `findings.md` - Research & discoveries
- [x] Create `progress.md` - Execution log

---

## ✅ Phase 1: Blueprint (COMPLETE)

### Discovery Questions - Answered
- [x] **Q1 - North Star**: Build interactive dashboard displaying last 24h articles from Ben Bytes, TechCrunch AI, Reddit (r/MachineLearning, r/artificial, r/Singularity)
- [x] **Q2 - Integrations**: Supabase (DB), RSS feeds, Resend (email), Groq LLM, Vercel (hosting)
- [x] **Q3 - Source of Truth**: Ben's Bites RSS, TechCrunch AI RSS, Reddit RSS (3 subreddits)
- [x] **Q4 - Delivery Payload**: Email digest + Public Dashboard + Supabase persistence
- [x] **Q5 - Behavioral Rules**: 10 constraints defined

### Data Schema Definition
- [x] Input Schema (Raw): RSS XML (all 5 sources)
- [x] Output Schema (Payload): Supabase record, Email JSON, Dashboard API
- [x] Documented in `gemini.md`

---

## ✅ Phase 2: Link (COMPLETE)

### 2.1 Environment Setup
- [x] Created `.env.example` with all required keys
- [x] User created `.env` with all credentials

### 2.2 Verification Scripts (Handshake Tools) - ALL PASSED
| Script | Status | Result |
|--------|--------|--------|
| `tools/verify_env.py` | ✅ PASS | All 5 env vars present |
| `tools/verify_supabase.py` | ✅ PASS | Table created, REST API working |
| `tools/verify_bensbites.py` | ✅ PASS | 20 articles fetched |
| `tools/verify_techcrunch_ai.py` | ✅ PASS | 20 articles fetched |
| `tools/verify_reddit_rss.py` | ✅ PASS | All 3 subreddits working |
| `tools/verify_resend.py` | ✅ PASS | Test email delivered |
| `tools/verify_llm.py` | ✅ PASS | Groq Llama 3.3 working |

### 2.3 Gate Criteria - ALL MET ✅
- [x] All `.env` variables present and non-empty
- [x] All handshake scripts return success
- [x] Supabase table schema created and validated
- [x] Test articles fetched from each of 5 sources
- [x] Test email successfully delivered
- [x] LLM categorization working

---

## ✅ Phase 3: Architect (COMPLETE)

### Layer 1: SOPs (`architecture/`)
| SOP | Purpose | Status |
|-----|---------|--------|
| `sop_fetch_rss.md` | RSS fetching standards, User-Agent headers, rate limits | ✅ Complete |
| `sop_dedupe_process.md` | Deduplication and LLM categorization flow | ✅ Complete |
| `sop_email_digest.md` | Email template, threshold rules, masking | ✅ Complete |
| `sop_dashboard_api.md` | API structure, query patterns | ✅ Complete |

### Layer 2: Navigation (Decision Logic)
- [x] Orchestration script: `orchestrate_daily_run.py`
- [x] Routes data: Fetch → Categorize → Store → Email

### Layer 3: Tools (`tools/`)
| Tool | Purpose | Status |
|------|---------|--------|
| `fetch_bensbites.py` | RSS parser for Ben's Bites | ✅ Complete |
| `fetch_techcrunch_ai.py` | RSS parser for TechCrunch AI | ✅ Complete |
| `fetch_reddit_rss.py` | RSS parser for 3 subreddits (with 2s delays) | ✅ Complete |
| `categorize_groq.py` | Groq Llama 3.3 categorization | ✅ Complete |
| `store_supabase.py` | Upsert articles, dedup logic | ✅ Complete |
| `send_email.py` | Resend API wrapper with dark HTML template | ✅ Complete |
| `orchestrate_daily_run.py` | Master orchestrator | ✅ Complete |

### Phase 3 Test Results
- ✅ 49 articles fetched in single run (3 + 20 + 26)
- ✅ Groq categorization working (6 categories)
- ✅ Supabase storage with URL deduplication
- ✅ Email sending via Resend

---

## ✅ Phase 4: Stylize (COMPLETE)

### Deliverables
- [x] Email HTML template with dark mode (matching dashboard)
- [x] Dashboard UI: Next.js + Tailwind, dark mode default
- [x] Category badges with color coding
- [x] Filter by category (pills) and source (dropdown)
- [x] Search functionality in header
- [x] Mobile-responsive design
- [x] Static build export (`dashboard/dist/`)

### Dashboard Components
| Component | Status |
|-----------|--------|
| Header (logo, search, live indicator) | ✅ |
| StatCards (category breakdown) | ✅ |
| CategoryFilter (pills + dropdown) | ✅ |
| ArticleCard (with badges) | ✅ |
| ArticleList (with loading/empty states) | ✅ |
| Footer | ✅ |
| Main Page (client-side fetching) | ✅ |

### Build Status
- ✅ Compiled successfully
- ✅ Static export to `dashboard/dist/`
- ✅ Ready for Vercel deployment

---

## ✅ Phase 5: Trigger (INFRASTRUCTURE COMPLETE)

### Deployment Tasks - Created
- [x] Create GitHub Actions workflow (`.github/workflows/daily-run.yml`)
- [x] Create `requirements.txt` for CI dependencies
- [x] Create `vercel.json` configuration
- [x] Create `DEPLOYMENT.md` guide
- [ ] Push to GitHub repository
- [ ] Configure GitHub repository secrets (5 env vars)
- [ ] Deploy dashboard to Vercel
- [ ] Configure Vercel environment variables
- [ ] Test end-to-end pipeline in production

### User Actions Required

1. **Create GitHub repo** at https://github.com/new
2. **Push code**:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/newspulse.git
   git branch -M main
   git push -u origin main
   ```
3. **Add GitHub Secrets** (Settings > Secrets > Actions):
   - `SUPABASE_URL`, `SUPABASE_KEY`, `RESEND_API_KEY`, `EMAIL_RECIPIENT`, `GROQ_API_KEY`
4. **Deploy to Vercel**:
   ```bash
   npm i -g vercel
   vercel --prod
   ```
   Set env vars: `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_KEY`

See `DEPLOYMENT.md` for full instructions.

---

## 🚨 Current Status
**Phase 1: COMPLETE** ✅  
**Phase 2: COMPLETE** ✅  
**Phase 3: COMPLETE** ✅  
**Phase 4: COMPLETE** ✅  
**Phase 5: READY TO START** 🟢

**Next Action**: Deploy dashboard to Vercel and set up automation

---

## 📋 Quick Context for New Sessions

```
I am continuing the NewsPulse project from a previous session.

PHASE STATUS:
- Phase 0 (Init): ✅ Complete
- Phase 1 (Blueprint): ✅ Complete  
- Phase 2 (Link): ✅ Complete - ALL handshakes passed
- Phase 3 (Architect): ✅ Complete - All tools built
- Phase 4 (Stylize): ✅ Complete - Dashboard built
- Phase 5 (Trigger): 🟢 Ready to start

PROJECT LOCATION: c:\Adam\Scraperr

CURRENT STATE:
- All 5 RSS sources fetching (49 articles/run)
- Dashboard built and compiled (dashboard/dist/)
- Supabase connected and storing articles
- Email sending via Resend
- Groq categorization working

READY FOR: Vercel deployment and GitHub Actions cron setup
```

---

## 📂 Project Structure Reference

```
c:\Adam\Scraperr
├── gemini.md              # Project Constitution
├── .env                   # API Keys/Secrets (✅ Verified)
├── .env.example           # Template
├── .gitignore             # Protects .env
├── task_plan.md           # This file
├── findings.md            # Research & discoveries
├── progress.md            # Execution log
├── architecture/          # Layer 1: SOPs (✅ Complete)
│   ├── sop_fetch_rss.md
│   ├── sop_dedupe_process.md
│   ├── sop_email_digest.md
│   └── sop_dashboard_api.md
├── tools/                 # Layer 3: Python Scripts (✅ Complete)
│   ├── verify_*.py        # Handshake scripts
│   ├── fetch_bensbites.py
│   ├── fetch_techcrunch_ai.py
│   ├── fetch_reddit_rss.py
│   ├── categorize_groq.py
│   ├── store_supabase.py
│   ├── send_email.py
│   └── orchestrate_daily_run.py
└── dashboard/             # Phase 4: Dashboard UI (✅ Complete)
    ├── app/               # Next.js app router
    ├── components/        # React components
    ├── lib/               # Utilities, Supabase client
    ├── types/             # TypeScript definitions
    ├── dist/              # Static build output
    └── .env.local         # Dashboard env vars
```

---

## 🔑 Environment Variables

| Variable | Source | Status | Usage |
|----------|--------|--------|-------|
| SUPABASE_URL | Supabase Dashboard | ✅ | Python tools + Dashboard |
| SUPABASE_KEY | Supabase Dashboard | ✅ | Python tools + Dashboard |
| RESEND_API_KEY | Resend Dashboard | ✅ | Email sending |
| EMAIL_RECIPIENT | User provided | ✅ | Email recipient |
| GROQ_API_KEY | Groq Console | ✅ | LLM categorization |

**Dashboard-specific** (in `dashboard/.env.local`):
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_KEY`
