# 🚀 DriftGuardAI 2.0 - Backend Startup Commands

## Quick Start

### Terminal 1: Backend Server
```powershell
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
```

**Expected Output:**
```
INFO:     Will watch for changes in these directories: [...]
INFO:     Uvicorn running on http://0.0.0.0:5000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxx] using WatchFiles
INFO:     Application startup complete.
```

### Terminal 2: Frontend Server
```powershell
npm install
npm run dev
```

**Expected Output:**
```
VITE v5.x.x  ready in xxx ms

➜  Local:   http://localhost:5173/
➜  press h + enter to show help
```

---

## Full Setup Instructions

### Step 1: Install Python Dependencies
```powershell
cd backend
pip install -r requirements.txt
```

### Step 2: Start Backend
```powershell
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
```

### Step 3: Open New Terminal for Frontend
```powershell
# Navigate back to root
cd ..

# Install NPM dependencies
npm install

# Start frontend
npm run dev
```

### Step 4: Access Application
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:5000/api
- **API Docs**: http://localhost:5000/docs

### Step 5: Login
```
Email: demo@driftguardai.com
Password: password123
```

---

## Alternative Commands

### Without Auto-Reload (Production)
```powershell
python -m uvicorn app.main:app --host 0.0.0.0 --port 5000
```

### On Different Port
```powershell
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### With Debug Logging
```powershell
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 5000 --log-level debug
```

---

## Verification Commands

### Check Backend Health
```powershell
curl http://localhost:5000/health
```

Expected:
```json
{"status": "healthy"}
```

### Check API Documentation
```
Open: http://localhost:5000/docs
```

---

## Troubleshooting

### Port Already in Use
```powershell
# Use different port
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Virtual Environment Issues
```powershell
# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\Activate.ps1

# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Import Errors
```powershell
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

---

## Environment Variables

All settings are in `backend/.env`:

```
DATABASE_URL=sqlite:///./driftguardai.db
SECRET_KEY=your-secret-key-change-this-in-production-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DRIFT_WINDOW_SIZE=100
PSI_THRESHOLD=0.25
KS_THRESHOLD=0.2
FAIRNESS_THRESHOLD=0.1
```

---

## File Structure

```
backend/
├── app/
│   ├── api/                 # API endpoints
│   ├── models/              # Database models
│   ├── schemas/             # Request/response schemas
│   ├── services/            # Business logic
│   ├── database/            # Database configuration
│   └── main.py              # FastAPI application
├── requirements.txt         # Python dependencies
└── .env                     # Environment variables
```

---

## API Endpoints Summary

- **Auth**: `/api/auth/login`, `/api/auth/register`
- **Models**: `/api/models/`, `/api/models/{id}`, `/api/models/{id}/run-simulation`
- **Risk**: `/api/models/risk/{id}`
- **Drift**: `/api/models/drift/{id}`
- **Fairness**: `/api/models/fairness/{id}`
- **Governance**: `/api/governance/policies/`, `/api/governance/models/{id}/evaluate/`
- **Dashboard**: `/api/summary`, `/api/risk-trends`, etc.

See full docs at: http://localhost:5000/docs

---

## Demo Flow

1. Start backend and frontend
2. Login with demo@driftguardai.com / password123
3. Navigate to Models
4. Select a model
5. Click "Run Simulation"
6. Verify all data is displayed
7. Check risk trends and metrics

---

## Status Check

**Backend Running?**
```powershell
curl http://localhost:5000/health
```

**Frontend Running?**
```
Check: http://localhost:5173
```

**Database OK?**
```powershell
# Check if driftguardai.db exists
ls backend/driftguardai.db
```

---

**Note**: Keep both terminals open while developing. The backend will auto-reload when you make changes to the code.
