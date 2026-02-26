# DriftGuardAI - AI Model Governance & Risk Management Platform

A comprehensive platform for managing ML model governance, drift detection, fairness metrics, and risk assessment with an executive command centre dashboard.

## 🎯 Overview

DriftGuardAI is a full-stack application that provides:

- **Real-time Model Monitoring**: Track model performance, drift, and fairness metrics
- **Governance Management**: Define policies, evaluate compliance, and manage deployments
- **Risk Assessment**: Continuous risk scoring and historical analysis
- **Audit Trail**: Complete deployment and governance decision history
- **Executive Dashboard**: High-level system overview with trends and compliance distribution
- **AI-Powered Insights**: Leverages RunAnywhere SDK for AI explanations and recommendations

### Key Features

| Feature | Description |
|---------|-------------|
| **Model Registry** | Centralized model management with status tracking |
| **Drift Detection** | Automated detection of data drift across features |
| **Fairness Metrics** | Monitor demographic parity and equalized odds |
| **Risk Scoring** | Weighted risk calculation (60% drift, 30% fairness, 10% override) |
| **Policy Engine** | Define and enforce governance policies |
| **Deployment Control** | Safe deployment with governance approval workflow |
| **Audit Logging** | Complete history of all governance decisions |
| **Executive Dashboard** | Real-time trends, compliance distribution, risk overview |
| **Simulation Mode** | Test governance policies before deployment |

## 📋 Tech Stack

### Frontend
- **React 19** - UI framework
- **TypeScript 5** - Type safety
- **Vite 6** - Build tool
- **React Router v6** - Navigation
- **Recharts 2** - Data visualization
- **Axios** - HTTP client

### Backend
- **Python 3.11+**
- **FastAPI** - API framework
- **SQLAlchemy** - ORM
- **SQLite** - Database
- **Pydantic** - Data validation
- **JWT** - Authentication
- **RunAnywhere SDK** - AI explanations (optional, Phase 6)

## 🚀 Quick Start

### Prerequisites

- **Node.js 16+** (Frontend)
- **Python 3.11+** (Backend)
- **Git** (optional)

### Frontend Setup (5 minutes)

```bash
# 1. Navigate to frontend
cd /path/to/DriftGuardAi-2.0

# 2. Install dependencies
npm install

# 3. Create environment file
cp .env.example .env

# 4. Start development server
npm run dev
```

Open [http://localhost:5173](http://localhost:5173)

### Backend Setup (5 minutes)

```bash
# 1. Navigate to backend
cd /path/to/DriftGuardAi-2.0/backend

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Initialize database
python -m app.main

# 6. Server starts at http://localhost:5000
```

### One-Command Start

**Windows:**
```bash
start.bat
```

**macOS/Linux:**
```bash
./start.sh
```

## 📁 Project Structure

```
DriftGuardAi-2.0/
├── src/                          # Frontend React app
│   ├── pages/
│   │   ├── LoginPage.tsx
│   │   ├── DashboardPage.tsx
│   │   ├── ModelDetailPage.tsx
│   │   ├── GovernancePage.tsx
│   │   ├── AuditPage.tsx
│   │   └── CommandCenterPage.tsx    # Phase 7 Executive Dashboard
│   ├── components/
│   │   ├── CommandCenter.tsx        # Dashboard cards (Risk, Deployment, Compliance)
│   │   ├── ModelRegistry.tsx
│   │   ├── RiskHistoryChart.tsx
│   │   ├── DriftMetrics.tsx
│   │   ├── FairnessMetrics.tsx
│   │   └── AuthenticationUI.tsx
│   ├── services/
│   │   ├── api.ts                # Axios configuration & base API
│   │   ├── dashboardAPI.ts       # Dashboard endpoints
│   │   ├── modelAPI.ts           # Model management
│   │   ├── governanceAPI.ts      # Policy & governance
│   │   └── auditAPI.ts           # Audit trail
│   └── styles/
│       ├── command-center.css    # Dashboard styling
│       └── index.css             # Global styles
│
├── backend/                      # FastAPI backend
│   └── app/
│       ├── main.py              # Entry point
│       ├── api/
│       │   ├── auth.py          # Authentication routes
│       │   ├── dashboard.py     # Executive dashboard (Phase 7)
│       │   ├── model_registry.py
│       │   ├── drift.py
│       │   ├── fairness.py
│       │   ├── governance.py
│       │   ├── simulation.py
│       │   └── risk.py
│       ├── services/
│       │   ├── dashboard_service.py   # Dashboard business logic
│       │   ├── drift_service.py
│       │   ├── fairness_service.py
│       │   ├── governance_service.py
│       │   └── phase6.py         # RunAnywhere SDK integration
│       ├── models/
│       │   ├── model_registry.py
│       │   ├── risk_history.py
│       │   ├── fairness_metric.py
│       │   ├── governance_policy.py
│       │   └── prediction_log.py
│       ├── database/
│       │   └── session.py        # Database connection
│       └── core/
│           ├── config.py
│           ├── security.py       # JWT authentication
│           └── cache.py          # Caching layer
│
├── tests/                        # Test suite
├── package.json                 # Frontend dependencies
├── vite.config.ts               # Vite configuration
├── tsconfig.json                # TypeScript configuration
├── start.sh / start.bat          # Quick start scripts
└── README.md                     # This file
```

## 🔐 Authentication

The platform uses JWT-based authentication:

### Login
```bash
POST /api/auth/login
{
  "email": "user@example.com",
  "password": "password"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "John Doe"
  }
}
```

### Default Credentials

```
Email: demo@driftguardai.com
Password: [provided by your team]
```

## 📊 API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout

### Dashboard (Phase 7)
- `GET /api/dashboard/summary` - System overview metrics
- `GET /api/dashboard/risk-trends?days=30` - Risk trends over time
- `GET /api/dashboard/deployment-trends?days=30` - Deployment trends
- `GET /api/dashboard/compliance-distribution` - Compliance score distribution
- `GET /api/dashboard/executive-summary` - Complete executive summary

### Models
- `GET /api/models` - List all models
- `GET /api/models/:id` - Model details
- `POST /api/models` - Register new model
- `GET /api/models/:id/drift` - Drift metrics for model
- `GET /api/models/:id/fairness` - Fairness metrics for model
- `GET /api/models/:id/risk-history` - Risk score history

### Governance
- `GET /api/governance/policies` - List policies
- `POST /api/governance/policies` - Create policy
- `PUT /api/governance/policies/:id` - Update policy
- `POST /api/governance/models/:id/evaluate` - Evaluate model compliance
- `POST /api/governance/models/:id/deploy` - Deploy with override

### Audit
- `GET /api/audit/deployments` - Deployment history
- `GET /api/audit/trail` - Complete audit trail

### Simulation
- `POST /api/simulation/governance-check` - Simulate governance decision
- `POST /api/simulation/batch-governance-check` - Batch simulation

## 🎨 UI Pages

### 1. Login Page (`/login`)
- Email/password authentication
- Secure JWT token generation
- Session management

### 2. Dashboard (`/dashboard`)
- Grid view of all registered models
- Real-time status indicators
- Risk score visualization
- Quick navigation to model details

### 3. Model Detail (`/model/:modelId`)
- Risk history chart
- Drift detection metrics
- Fairness evaluation results
- Governance status
- Deployment controls

### 4. Governance (`/governance`)
- Policy management interface
- Model evaluation workflow
- Compliance verification
- Override request system

### 5. Audit (`/audit`)
- Deployment history with timestamps
- Complete governance decision trail
- User action logging
- Audit report generation

### 6. Executive Command Centre (`/command-centre`) - **Phase 7**
- Executive narrative (AI-generated with RunAnywhere SDK)
- System overview summary cards
- Risk trends visualization (last 7/30/90 days)
- Deployment trends
- Compliance distribution
- Governance simulation mode

## 🔄 Data Flow

### Model Registration & Monitoring
```
New Model Registration
  ↓
Risk Score Calculation (Drift + Fairness + Override)
  ↓
Governance Policy Evaluation
  ↓
Compliance Check
  ↓
Deployment Decision
  ↓
Audit Trail Logging
```

### Risk Calculation Formula
```
Compliance Score = 100 - (
  60% × Risk Score +
  30% × Fairness Component +
  10% × Override Frequency
)
```

### Dashboard Data Pipeline
```
Database Models
  ↓
Dashboard Service (Aggregation)
  ↓
Caching Layer (60 second TTL)
  ↓
API Response
  ↓
Frontend Visualization (with Demo Data Fallback)
```

## 🛠️ Configuration

### Environment Variables

**Frontend (.env):**
```env
VITE_API_BASE_URL=http://localhost:5000/api
VITE_APP_NAME=DriftGuardAI
VITE_ENVIRONMENT=development
```

**Backend (.env):**
```env
DATABASE_URL=sqlite:///./driftguardai.db
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
DEBUG=True
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

## 📈 Performance & Caching

- **Dashboard Cache TTL**: 60 seconds
- **Model Data TTL**: 300 seconds
- **Demo Data Fallback**: Automatic when real data unavailable
- **Frontend Bundle**: ~200KB gzipped
- **Build Time**: ~7 seconds

## 🧪 Testing

### Frontend
```bash
# Start development with hot reload
npm run dev

# Type check
npx tsc --noEmit

# Build for production
npm run build

# Preview production build
npm run preview
```

### Backend
```bash
# Run tests (if available)
pytest

# Run specific test
pytest tests/test_auth.py -v

# Coverage report
pytest --cov=app
```

## 🚀 Deployment

### Frontend Deployment

**Vercel (Recommended):**
```bash
npm run build
npx vercel --prod
```

**Netlify:**
```bash
npm run build
netlify deploy --prod --dir=dist
```

**Traditional Server:**
```bash
npm run build
# Copy dist/ to your web server
scp -r dist/* user@server:/var/www/html/
```

### Backend Deployment

**Docker (Recommended):**
```bash
docker build -t driftguardai-backend .
docker run -p 5000:5000 driftguardai-backend
```

**Traditional Server:**
```bash
# Setup virtual environment
python -m venv venv
source venv/bin/activate

# Install & run
pip install -r requirements.txt
gunicorn -w 4 -b 0.0.0.0:5000 app.main:app
```

## 🐛 Troubleshooting

### Frontend Issues

**"Cannot connect to API"**
```
1. Verify backend is running: curl http://localhost:5000/api/health
2. Check VITE_API_BASE_URL in .env
3. Verify CORS settings in backend
```

**"Port 5173 already in use"**
```bash
npm run dev -- --port 3000
```

**"Module not found"**
```bash
rm -rf node_modules package-lock.json
npm install
```

### Backend Issues

**"Database locked"**
```bash
# Delete old database and restart
rm backend/driftguardai.db
cd backend && python -m app.main
```

**"Port 5000 already in use"**
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9  # macOS/Linux
netstat -ano | findstr :5000   # Windows
```

**"Import error"**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## 📚 Documentation

- **[QUICK_START.md](./QUICK_START.md)** - 30-second setup guide
- **[FRONTEND.md](./FRONTEND.md)** - Frontend feature documentation
- **[IMPLEMENTATION.md](./IMPLEMENTATION.md)** - Technical implementation details
- **[BACKEND_SETUP.md](./backend/README.md)** - Backend setup guide
- **[PHASE7_IMPLEMENTATION_SUMMARY.md](./PHASE7_IMPLEMENTATION_SUMMARY.md)** - Executive dashboard details

## 🔗 Key Phases

| Phase | Feature | Status |
|-------|---------|--------|
| Phase 1 | Core Model Registry | ✅ Complete |
| Phase 2 | Drift Detection | ✅ Complete |
| Phase 3 | Fairness Metrics | ✅ Complete |
| Phase 4 | Risk Management | ✅ Complete |
| Phase 5 | Governance Policies | ✅ Complete |
| Phase 6 | AI Explanations (RunAnywhere SDK) | ✅ Complete |
| Phase 7 | Executive Command Centre | ✅ Complete |

## 🤝 Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make changes and test thoroughly
3. Commit with clear messages: `git commit -m "Add feature description"`
4. Push to branch: `git push origin feature/your-feature`
5. Create Pull Request with detailed description

## 📝 Code Style

- **Frontend**: ESLint + Prettier (configured in vite.config.ts)
- **Backend**: Black + isort (run: `black . && isort .`)
- **Type Safety**: Full TypeScript for frontend, Pydantic for backend

## ⚖️ License

MIT License - See LICENSE file for details

## 🎓 Learning Resources

- [React Documentation](https://react.dev)
- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org)
- [JWT Authentication](https://tools.ietf.org/html/rfc7519)
- [RunAnywhere SDK](https://docs.runanywhere.ai)

## 🆘 Support & Issues

### Getting Help
1. Check documentation files in root directory
2. Review existing GitHub issues
3. Check browser console (F12) for errors
4. Check backend logs for API issues
5. Run diagnostic script: `./diagnose.sh` (macOS/Linux) or `diagnose.bat` (Windows)

### Reporting Bugs
Please provide:
- Steps to reproduce
- Expected vs actual behavior
- Screenshots/logs
- Environment (Node version, Python version, OS)
- Browser/API client version

## 🎯 Roadmap

- [ ] Multi-user team collaboration
- [ ] Advanced ML model explanability
- [ ] Integration with popular ML frameworks
- [ ] Real-time alerts and notifications
- [ ] Advanced analytics and reporting
- [ ] Mobile app version
- [ ] API rate limiting and quotas

## ✅ Quick Checklist

- [ ] Node.js 16+ installed
- [ ] Python 3.11+ installed
- [ ] Backend running on port 5000
- [ ] Frontend `.env` configured
- [ ] Backend `.env` configured
- [ ] Dependencies installed
- [ ] Development servers started
- [ ] Can access http://localhost:5173
- [ ] Can login with default credentials
- [ ] Dashboard loads models

## 🎉 Ready to Go!

You're all set! Start exploring DriftGuardAI:

```bash
# Terminal 1: Backend
cd backend && python -m app.main

# Terminal 2: Frontend
npm run dev

# Open browser
http://localhost:5173
```

For detailed setup, see [QUICK_START.md](./QUICK_START.md)

---

**Built with ❤️ for responsible AI governance**

Last Updated: February 2025
