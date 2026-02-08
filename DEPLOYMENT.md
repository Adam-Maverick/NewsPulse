# NewsPulse Deployment Guide

This guide walks you through deploying the NewsPulse dashboard and automation.

---

## 📋 Prerequisites

You should already have these from earlier phases:
- `SUPABASE_URL`
- `SUPABASE_KEY`
- `RESEND_API_KEY`
- `EMAIL_RECIPIENT`
- `GROQ_API_KEY`

---

## Step 1: Push to GitHub

### Create a new repository on GitHub:
1. Go to https://github.com/new
2. Name it `newspulse` (or any name you prefer)
3. Make it Public or Private
4. **Do NOT** initialize with README (we have one locally)

### Push your local code:
```bash
git add .
git commit -m "Initial commit: NewsPulse dashboard and automation"  
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

---

## Step 2: Configure GitHub Secrets

Go to your GitHub repo → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**

Add these 5 secrets (exact same values from your `.env`):

| Secret Name | Value |
|-------------|-------|
| `SUPABASE_URL` | Your Supabase URL |
| `SUPABASE_KEY` | Your Supabase anon/service key |
| `RESEND_API_KEY` | Your Resend API key |
| `EMAIL_RECIPIENT` | Your email address |
| `GROQ_API_KEY` | Your Groq API key |

---

## Step 3: Deploy to Vercel

### Option A: Vercel CLI (Recommended)

1. Install Vercel CLI:
   ```bash
   npm i -g vercel
   ```

2. Login:
   ```bash
   vercel login
   ```

3. Deploy:
   ```bash
   cd c:\Adam\Scraperr
   vercel --prod
   ```

4. When prompted, set environment variables:
   - `NEXT_PUBLIC_SUPABASE_URL`
   - `NEXT_PUBLIC_SUPABASE_KEY`

### Option B: Vercel Web UI

1. Go to https://vercel.com/new
2. Import your GitHub repository
3. Configure:
   - **Framework Preset**: Other (static)
   - **Root Directory**: `./` (leave as is)
   - **Output Directory**: `dashboard/dist`
4. Add Environment Variables:
   - `NEXT_PUBLIC_SUPABASE_URL` = your Supabase URL
   - `NEXT_PUBLIC_SUPABASE_KEY` = your Supabase anon key
5. Click **Deploy**

---

## Step 4: Verify Dashboard

After deployment:
1. Vercel will give you a URL (e.g., `https://newspulse-xyz.vercel.app`)
2. Visit the URL - you should see your dashboard
3. Articles should load from Supabase

---

## Step 5: Test GitHub Actions

1. Go to your GitHub repo → **Actions** tab
2. Click on **NewsPulse Daily Fetch** workflow
3. Click **Run workflow** → **Run workflow** (manual trigger)
4. Wait for the run to complete (2-3 minutes)
5. Check the logs to verify:
   - Articles fetched from all sources
   - Groq categorization worked
   - Articles stored in Supabase
   - Email was sent

---

## Step 6: Verify Everything Works

| Check | Expected Result |
|-------|-----------------|
| Dashboard loads | ✅ Dark theme, header, filters visible |
| Articles appear | ✅ Your categorized articles show up |
| Filters work | ✅ Click category pills to filter |
| Search works | ✅ Type in search bar to filter articles |
| GitHub Actions run | ✅ Workflow completes without errors |
| Email received | ✅ Daily digest in your inbox |

---

## 🔄 Daily Automation

The workflow runs automatically at **9:00 AM UTC** every day.

To change the time, edit `.github/workflows/daily-run.yml`:
```yaml
on:
  schedule:
    - cron: '0 9 * * *'  # Change 9 to your preferred hour (UTC)
```

---

## 🛠️ Troubleshooting

### Dashboard shows no articles
- Check browser console for errors
- Verify `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_KEY` in Vercel
- Check Supabase RLS policies allow public read

### GitHub Actions fails
- Check all 5 secrets are set correctly
- Check workflow logs for specific errors
- Ensure `requirements.txt` dependencies are correct

### Email not received
- Check spam folder
- Verify `EMAIL_RECIPIENT` secret
- Check Resend dashboard for delivery status

---

## 📁 Deployment Files Reference

| File | Purpose |
|------|---------|
| `.github/workflows/daily-run.yml` | GitHub Actions cron job |
| `vercel.json` | Vercel deployment configuration |
| `requirements.txt` | Python dependencies for CI |
| `dashboard/dist/` | Pre-built dashboard static files |

---

**Your NewsPulse is ready! 🚀**
