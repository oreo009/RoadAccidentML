# Troubleshooting Guide - Backend & Frontend Issues

## Issue 1: Pandas Installation Failure on Python 3.14

### Problem
```
error C2198: 'int _PyLong_AsByteArray(PyLongObject *, ...' too few arguments for call
```

This is a known compatibility issue between pandas 2.1.3 and Python 3.14.

### Solution - Option A: Update Dependencies (Recommended)
Requirements.txt has been updated with Python 3.14-compatible versions. Simply reinstall:

```bash
cd backend

# Clear cache
python -m pip cache purge

# Reinstall with pre-built wheels (faster)
python -m pip install -r requirements.txt --prefer-binary

# Or use the fix script
python fix_installation.py
```

**Updated versions:**
- pandas==2.2.0 (was 2.1.3)
- numpy==1.26.4 (was 1.26.2)
- scikit-learn==1.4.1.post1 (was 1.3.2)

### Solution - Option B: Use Python 3.11 or 3.12 (Simpler)

If installation still fails, use an older Python version which is more stable:

**Windows:**
1. Download Python 3.11 from python.org
2. Delete current virtual environment: `rmdir /s venv`
3. Create new one with Python 3.11:
   ```bash
   python3.11 -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

**macOS/Linux:**
```bash
brew install python@3.11
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Solution - Option C: Use Conda (Most Reliable)
Conda often has better binary packages:

```bash
# Install Miniconda from https://docs.conda.io/projects/miniconda/

# Create environment
conda create -n accident-api python=3.11

# Activate
conda activate accident-api

# Install from requirements
conda install --file requirements.txt

# Or manually install key packages
conda install fastapi uvicorn sqlalchemy pandas numpy scikit-learn
```

---

## Issue 2: Backend Server Won't Start

### Problem
```
uvicorn : The term 'uvicorn' is not recognized
```

### Cause
Dependencies didn't install due to pandas failure.

### Solution
Follow **Issue 1** to fix the pandas installation first, then:

```bash
# Verify packages are installed
pip list | grep -i uvicorn

# If still missing, try:
pip install --upgrade uvicorn

# Then start server
python -m uvicorn app.main:app --reload
```

### Verify Installation
Run the verification script:
```bash
python verify_setup.py
```

All checks should show ✓ (green).

---

## Issue 3: Frontend Title Cutoff

### Problem
"Risk Prediction Dashboard" title appears cut off on the screen

### Solution (Already Applied)
Updated `DashboardPage.jsx` with:
- Better responsive sizing: `text-3xl sm:text-4xl md:text-5xl`
- Added line-height: `leading-tight`
- Added word-break handling: `break-words`

**No action needed** - The fix has been applied automatically.

### If Still Seeing Issues
Clear your browser cache:
1. Hard refresh: `Ctrl+Shift+R` (Windows) or `Cmd+Shift+R` (Mac)
2. Open DevTools: `F12`
3. Clear Cache → Clear browsing data
4. Restart dev server: `npm run dev` in `frontend/vite-project/`

---

## Complete Setup Procedure (From Scratch)

### Backend Setup

```bash
# 1. Navigate to backend
cd backend

# 2. Check Python version (must be 3.9+, ideally 3.11 or 3.12)
python --version

# 3. Create virtual environment
python -m venv venv

# 4. Activate
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 5. Upgrade pip (important for Python 3.14)
python -m pip install --upgrade pip

# 6. Clear any old packages
python -m pip cache purge

# 7. Install dependencies
python -m pip install -r requirements.txt --prefer-binary

# 8. Verify installation
python verify_setup.py

# 9. Start server
python -m uvicorn app.main:app --reload
```

**Expected output:**
```
INFO:     Started server process [12345]
INFO:     Uvicorn running on http://0.0.0.0:5000 (Press CTRL+C to quit)
```

### Frontend Setup

```bash
# 1. Navigate to frontend
cd frontend/vite-project

# 2. Install dependencies
npm install

# 3. Start dev server
npm run dev
```

**Expected output:**
```
  ➜  Local:   http://localhost:5173/
```

---

## Verify Everything Works

### 1. Backend Health Check
```bash
curl http://localhost:5000/api/v1/health
```

**Expected response:**
```json
{
  "status": "OK",
  "model_loaded": true,
  "database_connected": true
}
```

### 2. Frontend Loading
Open browser: `http://localhost:5173/`

Should see:
- ✓ Navbar with SafeRoad logo
- ✓ Hero section (if not already started)
- ✓ Or Dashboard with "Risk Prediction Dashboard" title
- ✓ Input form and metrics cards

### 3. Make a Prediction
In Dashboard:
1. Set traffic_density to 65
2. Select "rain" for weather
3. Select "evening" for time
4. Select "highway" for road type
5. Set speed to 85
6. Click "Get Prediction"

Should see risk score around 60-70 with "High Risk" level.

---

## Common Commands

### Start Both Servers (2 terminals)

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python -m uvicorn app.main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend/vite-project
npm run dev
```

### Stop Servers
- Backend: `Ctrl+C` in backend terminal
- Frontend: `Ctrl+C` in frontend terminal

### Restart Virtual Environment
```bash
# Deactivate current
deactivate

# Reactivate
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux
```

---

## If Installation Still Fails

### Option 1: Check Python Version
```bash
python --version
```

If Python 3.14 and issues persist:
```bash
# Try Python 3.11 or 3.12
python3.11 --version
python3.12 --version

# Use that version
python3.11 -m venv venv
```

### Option 2: Skip Problematic Package
```bash
# Install everything except pandas first
pip install fastapi uvicorn sqlalchemy numpy scikit-learn pydantic joblib

# Then try pandas separately
pip install pandas==2.2.0 --no-cache-dir --prefer-binary
```

### Option 3: Use Offline Wheels
Download wheels from https://www.lfd.uci.edu/~gohlke/pythonlibs/ and install locally:
```bash
pip install pandas-2.2.0-cp314-cp314-win_amd64.whl
```

### Option 4: Contact Support
If still stuck, check:
1. Python version compatibility
2. C++ build tools installed (MSVC on Windows)
3. Sufficient disk space (>1GB for compilation)
4. Internet connection (for downloading packages)

---

## Performance Tips

### Faster Installation
```bash
# Use binary packages only (skip compilation)
pip install -r requirements.txt --prefer-binary --no-build-isolation
```

### Use Offline Cache
```bash
# First time (download all)
pip download -r requirements.txt -d ./pip-cache

# Later (use cache)
pip install -r requirements.txt --find-links ./pip-cache --no-index
```

### Parallel Download
```bash
# Use pip-deptree to see dependencies
pip install pip-tools

# Or use parallel installation
pip install -r requirements.txt --prefer-binary --use-deprecated=legacy-resolver
```

---

## File Checklist

Before starting, ensure these files exist:

**Backend:**
- [ ] `backend/requirements.txt` (updated with Python 3.14-compatible versions)
- [ ] `backend/.env.example`
- [ ] `backend/app/main.py`
- [ ] `backend/verify_setup.py`
- [ ] `backend/fix_installation.py`

**Frontend:**
- [ ] `frontend/vite-project/package.json`
- [ ] `frontend/vite-project/src/App.jsx`
- [ ] `frontend/vite-project/src/pages/DashboardPage.jsx` (updated)

---

## Next Steps After Success

1. ✅ Backend running at `http://localhost:5000`
2. ✅ Frontend running at `http://localhost:5173`
3. 📊 Open frontend in browser
4. 🎯 Test predictions
5. 📝 Read API docs at `http://localhost:5000/api/docs`
6. 🚀 Deploy to production (see DEPLOYMENT.md)

---

**Updated**: April 6, 2026  
**Status**: Ready to troubleshoot  
**Support**: Check logs with `tail -f logs/app.log`
