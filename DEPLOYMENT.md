# 🚀 Deployment Guide - Render + Gunicorn

This guide walks you through deploying the RPS application to Render with Gunicorn as the WSGI server.

---

## What You'll Need

- **GitHub Account** - To host your code
- **Render Account** - To host your app
- **Gunicorn** - WSGI server for production (included in requirements.txt)

---

## Step 1: Prepare Your Local Repository

### 1.1 Initialize Git

```bash
cd /home/hazey/Documents/rps
git init
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

### 1.2 Add Files to Git

```bash
git add .
git commit -m "Initial commit: RPS - Result Processing System"
```

### 1.3 Create GitHub Repository

1. Go to **https://github.com/new**
2. Create a new repository named `rps`
3. DO NOT initialize with README (you already have one)
4. Click **Create repository**

### 1.4 Connect Local to GitHub

Replace `YOUR_USERNAME` with your actual GitHub username:

```bash
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/rps.git
git push -u origin main
```

You'll be prompted for your GitHub token:
- Go to **https://github.com/settings/tokens**
- Click **Generate new token (classic)**
- Grant `repo` permission
- Copy the token and paste when prompted

---

## Step 2: Verify Deployment Files

Check these files exist in your project:

### ✅ `Procfile` (no extension)
```
web: gunicorn app:app
```

### ✅ `render.yaml`
```yaml
services:
  - type: web
    name: rps
    env: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app
    healthCheckPath: /health
    envVars:
      - key: PYTHON_VERSION
        value: 3.11
```

### ✅ `requirements.txt`
```
flask
gunicorn
```

### ✅ `app.py` (updated for production)
- Uses `os.environ.get("PORT", 5000)` for port
- Uses `os.environ.get("SECRET_KEY", ...)` for secret key
- Has `host="0.0.0.0"` to accept external connections
- Debug mode is OFF in production
- **Health check endpoint** at `/health` for Render monitoring

### ✅ Health Check Endpoint

The app includes a `/health` endpoint that Render uses to monitor your app:

```python
@app.route("/health")
def health_check():
    """Health check endpoint for Render uptime monitoring."""
    return jsonify({"status": "ok", "service": "RPS"}), 200
```

Visit `https://rps-xxxxx.onrender.com/health` to see it working:
```json
{"status": "ok", "service": "RPS"}
```

**Why?** Render periodically checks this endpoint to ensure your app is running. If it fails, Render can restart the app automatically.

---

## Step 3: Deploy to Render

### 3.1 Sign Up / Log In to Render

Go to **https://render.com**
- Click **Sign Up**
- Choose **GitHub** option
- Authorize Render to access your GitHub repositories

### 3.2 Create a New Web Service

1. Click **"New +"** button (top right)
2. Select **"Web Service"**
3. Select your GitHub account
4. Find and connect `rps` repository

### 3.3 Configure Deployment Settings

Fill in the form:

| Field | Value |
|-------|-------|
| **Name** | `rps` or any unique name |
| **Environment** | Python 3 |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app` |
| **Plan** | Free (you can upgrade later) |

Leave other options as default.

### 3.4 Add Environment Variables (Optional)

If you want to use a custom secret key for production:

1. Scroll down to **Environment**
2. Click **Add Environment Variable**
3. Add:
   - **Key**: `SECRET_KEY`
   - **Value**: Generate a random string (e.g., `your-super-secret-key-12345`)
4. Click **Save**

### 3.5 Deploy

Click the blue **"Create Web Service"** button at the bottom.

Render will:
1. Pull your code from GitHub
2. Install dependencies from requirements.txt
3. Start the app with Gunicorn
4. Assign you a public URL

---

## Step 4: Monitor Your Deployment

### 4.1 Watch the Logs

The page will show **Deploying...** status with live logs. You should see:

```
=== Building ===
Running build command...
Collecting flask
Collecting gunicorn
Installing collected packages: flask, gunicorn
Successfully installed flask-X.X.X gunicorn-X.X.X

=== Starting server ===
[TIMESTAMP] [INFO] Starting gunicorn X.X.X
[TIMESTAMP] [INFO] Listening at: http://0.0.0.0:PORT
```

### 4.2 Your Live URL

Once deployment is complete, you'll see a live URL like:

```
https://rps-xxxxx.onrender.com
```

Visit this URL to test your app!

---

## Step 5: Test Your Deployed App

1. **Visit your Render URL**
2. **Add a student** - Test create functionality
3. **View students** - Test read functionality
4. **Edit a student** - Test update functionality
5. **Delete a student** - Test delete functionality
6. **Enter grades and view results** - Test GPA/CGPA calculations

Everything working? 🎉 Your app is live!

---

## Troubleshooting Deployment Issues

### ❌ Error: "Build failed"

**Check logs** for the specific error message.

Common causes:
- Missing `requirements.txt` - Fix: `pip freeze > requirements.txt`
- Invalid Python syntax - Fix: Test locally first
- Missing imports - Fix: Make sure all files are committed to Git

**Solution**:
1. Fix the error locally
2. Commit: `git add . && git commit -m "Fix deployment"`
3. Push: `git push origin main`
4. Render auto-rebuilds

### ❌ Error: "Address already in use" or "Port already in use"

**Cause**: Hard-coded port in code conflicts with Render's port assignment.

**Solution**: 
Make sure `app.py` has:
```python
port = int(os.environ.get("PORT", 5000))
app.run(debug=False, host="0.0.0.0", port=port)
```

### ❌ Error: "ModuleNotFoundError: No module named 'flask'"

**Cause**: Gunicorn can't find Flask.

**Solution**:
1. Update `requirements.txt` to have Flask
2. Rebuild on Render (Settings → Trigger Deploy)

### ❌ App works locally but not on Render

**Common issues:**
- Database permissions - SQLite may have issues on Render
- Environment variables not set
- Missing static files

**Quick test:**
```bash
gunicorn app:app
```

This should start your app locally using Gunicorn, exactly like Render does.

### ❌ CSS/Images not showing (broken styling)

**Cause**: Static files not properly configured.

**Solution** in `app.py`:
```python
app = Flask(__name__, static_folder='static', static_url_path='/static')
```

### ❌ Database losses on restart

**Cause**: Render's free tier may reset the file system.

**Solution:**
- For learning: This is acceptable
- For long-term: Upgrade to paid tier or migrate to PostgreSQL database

---

## How to Update Your App (After Deployment)

### Make a change locally:

```bash
# Edit your files in VS Code
# Test locally: ~/venv/bin/python3 app.py

git add .
git commit -m "Description of changes"
git push origin main
```

Render sees the push and **auto-redeploys** automatically! ✨

No manual redeployment needed.

---

## Understanding Gunicorn

### What is WSGI?

**WSGI** = Web Server Gateway Interface - a standard for Python web servers.

- **Flask's built-in server** = Development only (slow, unsafe)
- **Gunicorn** = Production WSGI server (fast, reliable)

### Gunicorn Command

```
gunicorn app:app
         ↑   ↑
      module instance name
```

Tells Gunicorn:
- Look in `app.py` (the module)
- Start the Flask app instance named `app`

### Multiple Workers (Advanced)

For more traffic, you can increase workers:

```
gunicorn app:app --workers 4
```

On Render, the free tier works fine with default settings.

---

## Next Steps

1. **Add a custom domain** - Render settings → Custom Domain
2. **Use PostgreSQL** - For persistent data (paid tier)
3. **Set up CI/CD** - GitHub Actions for automated testing
4. **Add authentication** - User login system
5. **Monitor performance** - Use Render analytics dashboard

---

## Support & Resources

- **Render Docs**: https://render.com/docs
- **Gunicorn Docs**: https://docs.gunicorn.org/
- **Flask Deployment**: https://flask.palletsprojects.com/deployment/wsgi-standalone/
- **GitHub Help**: https://docs.github.com/

---

**Congratulations! Your RPS app is now live on the internet! 🌍**
