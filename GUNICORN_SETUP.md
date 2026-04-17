# 🚀 Render + Gunicorn Quick Reference

## What Was Set Up

Your RPS app is now **production-ready** with Gunicorn for Render hosting.

### Files Created

| File | Purpose |
|------|---------|
| `Procfile` | Tells Render to run: `gunicorn app:app` |
| `render.yaml` | Render deployment configuration |
| `DEPLOYMENT.md` | Complete deployment guide (read this!) |
| `DEPLOYMENT_SETUP.md` | Setup checklist and overview |
| `.env.example` | Example environment variables |

### Files Updated

| File | Changes |
|------|---------|
| `app.py` | Made production-ready (PORT env vars, host 0.0.0.0, debug OFF) |
| `requirements.txt` | Added `gunicorn` |
| `README.md` | Added Render deployment section |
| `.gitignore` | Added database, env, and IDE files |

---

## 3-Step Deployment

### Step 1: Push to GitHub
```bash
git add .
git commit -m "Production setup with Gunicorn"
git push origin main
```

### Step 2: Connect to Render
1. Go to render.com
2. Click "New Web Service"
3. Select your GitHub repo
4. Leave settings as-is (they read from Procfile)
5. Click "Create Web Service"

### Step 3: Wait & Test
- Render builds automatically (2-3 minutes)
- Get live URL like `https://rps-xxxxx.onrender.com`
- Test your app!

---

## Gunicorn vs Flask Server

| Feature | Flask Dev | Gunicorn |
|---------|-----------|----------|
| Purpose | Testing only | Production |
| Workers | 1 | 4+ configurable |
| Speed | Slow ⚠️ | Fast ✅ |
| Reliability | Crashes ⚠️ | Stable ✅ |
| Auto-reload | Yes ✅ | No (manual) |

---

## Key Differences: Local vs Render

**Local Development:**
```bash
~/venv/bin/python3 app.py
# Single-threaded, debug on, file-based DB
# Only you can access (http://localhost:5000)
```

**Render Production:**
```bash
gunicorn app:app
# Multi-worker, debug off, same file-based DB
# Anyone can access (https://rps-xxxxx.onrender.com)
```

**Code changes needed:**
- Use `os.environ.get("PORT", 5000)` ✅ (already done)
- Use `host="0.0.0.0"` ✅ (already done)
- Set `debug=False` ✅ (already done)

---

## What Works on Render

✅ Students CRUD  
✅ Courses CRUD  
✅ Score entry  
✅ GPA calculation  
✅ CGPA calculation  
✅ Results generation  
✅ All templates & styling  

⚠️ SQLite database (works, but data resets on restart)  
❌ Real-time features (not needed for RPS)  

---

## Updating Your App

```bash
# Make changes locally
vim students.py  # or edit in VS Code

# Test locally
~/venv/bin/python3 app.py

# Commit and push
git add .
git commit -m "Add new feature"
git push origin main

# Render auto-redeploys! (no manual action needed)
```

---

## Troubleshooting

**"Build Failed"**
- Check DEPLOYMENT.md troubleshooting section
- Common: typo in Python code, missing import

**"App crashes after deploying"**
- View logs on Render dashboard
- Usually: hard-coded paths, port 5000 issues, missing dependencies

**"Database errors"**
- SQLite works on Render but data resets on restart
- For keeping data: upgrade to paid tier or use PostgreSQL

**"CSS not showing"**
- Already fixed in app.py with `static_folder='static'`
- If still broken: check browser cache (Ctrl+Shift+Delete)

---

## Environment Variables on Render

Set on Render Dashboard → Environment:

```
SECRET_KEY = <generate-a-long-random-string>
```

In code:
```python
app.secret_key = os.environ.get("SECRET_KEY", "fallback")
```

PORT is automatic (don't add manually).

---

## Cost & Limits

**Render Free Tier:**
- ✅ Unlimited instances
- ✅ 750 hours/month
- ✅ Auto-sleep after 15 min inactivity (resumes on access)
- ✅ PostgreSQL not included (SQLite only)
- ❌ No background jobs
- ❌ Limited RAM (512MB)

**Perfect for learning!**

---

## Next Learning Steps

1. ✅ Complete deployment now
2. 📖 Read DEPLOYMENT.md for details
3. 🌍 Share your Render URL with others
4. 🔐 Add login/authentication
5. 💾 Migrate to PostgreSQL for production use

---

## File Summary

```
rps/
├── Procfile                    ← Render start command
├── render.yaml                 ← Render config
├── .env.example                ← Env var template
├── app.py                      ← UPDATED: prod-ready
├── requirements.txt            ← UPDATED: +gunicorn
├── README.md                   ← UPDATED: +Render section
├── .gitignore                  ← UPDATED: +fuller ignore
├── DEPLOYMENT.md               ← NEW: Full guide
├── DEPLOYMENT_SETUP.md         ← NEW: Checklist
└── [other files unchanged]
```

---

## One Command to Test Locally Like Render

```bash
gunicorn app:app
```

This runs your app exactly like Render will. Useful for testing before deployment!

(You may need to: `~/venv/bin/pip install gunicorn` first)

---

**Ready to deploy? Start with DEPLOYMENT.md!**
