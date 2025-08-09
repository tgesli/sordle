# 🚀 Web Sordle Deployment Guide

Deploy your Wordle solver web application to the cloud for easy access anywhere!

## 🌟 Quick Deploy Options

### Option 1: Render (Recommended - Free Tier Available)

1. **Fork/Upload to GitHub**
   - Create a new GitHub repository
   - Upload all your project files

2. **Deploy on Render**
   - Go to [render.com](https://render.com) and sign up
   - Click "New" → "Web Service"
   - Connect your GitHub repository
   - Render will automatically detect the `render.yaml` file
   - Click "Deploy"
   - Your app will be live at `https://your-app-name.onrender.com`

### Option 2: Railway (Simple & Fast)

1. **Push to GitHub** (same as above)

2. **Deploy on Railway**
   - Go to [railway.app](https://railway.app) and sign up
   - Click "Deploy from GitHub repo"
   - Select your repository
   - Railway will use the `railway.toml` configuration
   - Your app goes live automatically!

### Option 3: Heroku (Classic Option)

1. **Install Heroku CLI** and login:
   ```bash
   # macOS
   brew install heroku/brew/heroku
   heroku login
   ```

2. **Deploy**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   heroku create your-app-name
   git push heroku main
   ```

### Option 4: Docker (Any Cloud Provider)

Build and run with Docker:
```bash
docker build -t web-sordle .
docker run -p 5000:5000 -e SECRET_KEY=your-secret-key web-sordle
```

## 📁 Files Created for Deployment

- `Dockerfile` - Container configuration
- `requirements.txt` - Updated with gunicorn
- `Procfile` - Heroku process file
- `render.yaml` - Render service configuration
- `railway.toml` - Railway configuration
- `.dockerignore` - Exclude unnecessary files

## 🔧 Environment Variables

Set these in your deployment platform:

- `SECRET_KEY` - Flask secret key (auto-generated on most platforms)
- `FLASK_ENV` - Set to "production"
- `PORT` - Automatically set by most platforms

## 🎯 Recommended: Render Free Tier

**Why Render?**
- ✅ Free tier available (750 hours/month)
- ✅ Automatic HTTPS
- ✅ Auto-deploys from GitHub
- ✅ No credit card required
- ✅ Easy custom domains

**Steps:**
1. Push code to GitHub
2. Connect to Render
3. Deploy with one click
4. Share your live URL!

## 📱 After Deployment

Your Web Sordle will be accessible at your deployment URL:
- All dictionary files included
- Same features as local version
- Mobile-friendly interface
- Fast AI suggestions
- Auto-play mode

## 🔗 Sample Live URLs

After deployment, you'll get URLs like:
- Render: `https://web-sordle.onrender.com`
- Railway: `https://web-sordle.up.railway.app`
- Heroku: `https://web-sordle.herokuapp.com`

Share these URLs with friends to let them use your Wordle solver!

## 🛠️ Troubleshooting

**Common Issues:**
- Port conflicts → Set PORT environment variable
- Missing dependencies → Check requirements.txt
- Secret key warnings → Set SECRET_KEY env var

**Logs:**
- Render: Check "Logs" tab in dashboard
- Railway: Use `railway logs` command
- Heroku: Use `heroku logs --tail`

## 🎉 You're Live!

Once deployed, your Web Sordle will be accessible worldwide. Share the URL and let others enjoy your intelligent Wordle solving assistant!