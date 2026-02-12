# Deployment Guide - Future Wallet

## Free Deployment Options

### Backend Options (Choose ONE)
1. **Render** (Recommended) - Free tier, easy setup
2. **Railway** - Free tier with $5 credit
3. **Fly.io** - Free tier available

### Frontend Options (Choose ONE)  
1. **Vercel** (Recommended) - Unlimited free deployments
2. **Netlify** - Free tier available
3. **GitHub Pages** - Free, but requires additional setup

---

## OPTION 1: Deploy on Render + Vercel (RECOMMENDED)

### Prerequisites
- GitHub account
- Git installed
- Your code pushed to a GitHub repository

---

## Step 1: Prepare Your Code for Deployment

### 1.1 Push to GitHub

```bash
# Initialize git (if not already done)
cd "D:\Semester 7\Prompt Engineering"
git init

# Create .gitignore (already exists)
# Add all files
git add .

# Commit
git commit -m "Initial commit - Future Wallet"

# Create GitHub repo at https://github.com/new
# Then push:
git remote add origin https://github.com/YOUR_USERNAME/future-wallet.git
git branch -M main
git push -u origin main
```

---

## Step 2: Deploy Backend to Render

### 2.1 Sign Up
1. Go to https://render.com
2. Sign up with GitHub account
3. Authorize Render to access your repositories

### 2.2 Create Web Service
1. Click **"New +"** → **"Web Service"**
2. Connect your `future-wallet` repository
3. Configure:
   - **Name**: `future-wallet-api`
   - **Region**: Choose closest to you
   - **Branch**: `main`
   - **Root Directory**: `backend`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt && pip install -e ..`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Instance Type**: `Free`

### 2.3 Environment Variables (Optional)
- Add any environment variables if needed (none required for now)

### 2.4 Deploy
1. Click **"Create Web Service"**
2. Wait 5-10 minutes for deployment
3. Your API will be live at: `https://future-wallet-api.onrender.com`

### 2.5 Test Deployment
```bash
# Test if backend is live
curl https://future-wallet-api.onrender.com/health
```

---

## Step 3: Deploy Frontend to Vercel

### 3.1 Update API URL
Before deploying, update the frontend to use your deployed backend URL.

The API URL is already configured in:
- `frontend/src/components/SimulationForm.jsx` (line 7)

You'll update this after getting your backend URL.

### 3.2 Sign Up for Vercel
1. Go to https://vercel.com
2. Sign up with GitHub account
3. Authorize Vercel

### 3.3 Deploy Frontend
1. Click **"Add New..."** → **"Project"**
2. Import your `future-wallet` repository
3. Configure:
   - **Framework Preset**: `Vite`
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
   - **Install Command**: `npm install`

4. **Environment Variables** (Important!):
   - Add: `VITE_API_URL` = `https://your-backend-url.onrender.com`

5. Click **"Deploy"**
6. Wait 2-3 minutes
7. Your app will be live at: `https://future-wallet-xyz.vercel.app`

---

## Step 4: Update CORS Settings

After deployment, update backend CORS to allow your Vercel domain:

1. Edit `backend/main.py`
2. Update CORS origins to include your Vercel URL
3. Push changes to GitHub
4. Render will auto-deploy

---

## OPTION 2: All-in-One Railway Deployment

### Railway Setup (Backend + Frontend)

1. Go to https://railway.app
2. Sign up with GitHub
3. Click **"New Project"** → **"Deploy from GitHub repo"**

#### For Backend:
- **Root Directory**: `backend`
- **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Railway will auto-detect Python and install dependencies

#### For Frontend:
- Create separate service
- **Root Directory**: `frontend`
- **Build Command**: `npm run build`
- **Start Command**: `npm run preview -- --host 0.0.0.0 --port $PORT`

---

## Step 5: Update Frontend API URL

After backend is deployed, update the frontend to use the production API:

### Option A: Environment Variable (Recommended)
1. In Vercel dashboard, add environment variable:
   - `VITE_API_URL` = `https://your-backend.onrender.com`
2. Redeploy frontend

### Option B: Direct Code Update
Update `frontend/src/components/SimulationForm.jsx`:
```javascript
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
```

---

## Quick Start Commands Summary

```bash
# 1. Commit and push to GitHub
git add .
git commit -m "Ready for deployment"
git push origin main

# 2. Deploy backend on Render (via dashboard)
# 3. Deploy frontend on Vercel (via dashboard)
# 4. Update CORS and environment variables
# 5. Test your live application!
```

---

## Post-Deployment Checklist

- [ ] Backend is accessible at deployed URL
- [ ] Health check endpoint works: `/health`
- [ ] API docs accessible: `/docs`
- [ ] Frontend loads without errors
- [ ] Can create a simulation successfully
- [ ] Dashboard displays data correctly
- [ ] CORS is properly configured

---

## Free Tier Limitations

### Render Free Tier:
- ✅ 750 hours/month (enough for 1 app)
- ⚠️ Spins down after 15 min inactivity (cold starts)
- ✅ Automatic HTTPS
- ✅ Custom domains

### Vercel Free Tier:
- ✅ Unlimited deployments
- ✅ 100GB bandwidth
- ✅ Automatic HTTPS
- ✅ Custom domains

---

## Troubleshooting

### Backend won't start
- Check build logs in Render dashboard
- Verify `requirements.txt` is correct
- Check Python version compatibility

### Frontend build fails
- Verify `package.json` is correct
- Check Node.js version
- Look at build logs in Vercel

### CORS errors
- Add deployed frontend URL to backend CORS settings
- Redeploy backend after changes

### API calls fail
- Verify API_URL is correct
- Check backend is running (not spun down)
- Test with `/health` endpoint

---

## Monitoring Your App

### Render:
- View logs in dashboard
- Set up alerts (paid feature)

### Vercel:
- View deployment logs
- Analytics available in dashboard

---

## Cost Optimization

Both services are **FREE** for your use case!

If you exceed free tier limits later:
- Render: $7/month for always-on service
- Vercel: Free tier is very generous

---

## Next Steps After Deployment

1. ✅ Test all functionality
2. 📊 Monitor performance
3. 🔒 Add authentication (future)
4. 💾 Add database persistence (future)
5. 📧 Set up error monitoring (Sentry.io - free tier)
6. 🚀 Share your app!

---

## Need Help?

- Render Docs: https://render.com/docs
- Vercel Docs: https://vercel.com/docs
- Railway Docs: https://docs.railway.app

Your app will be live and accessible worldwide for FREE! 🎉
