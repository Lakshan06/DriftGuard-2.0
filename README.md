# DriftGuardAI - AI Model Governance & Risk Management Platform

A comprehensive platform for managing ML model governance, drift detection, fairness metrics, and risk assessment.

## 🚀 Quick Start (30 seconds)

### macOS/Linux
```bash
./start.sh
```

### Windows
```bash
start.bat
```

**Frontend:** http://localhost:5173  
**Backend:** http://localhost:5000

## 📖 Documentation

- **[README_COMPREHENSIVE.md](./README_COMPREHENSIVE.md)** - Complete project documentation ⭐ **START HERE**
- **[QUICK_START.md](./QUICK_START.md)** - Setup and configuration guide
- **[FRONTEND.md](./FRONTEND.md)** - Frontend features and components
- **[IMPLEMENTATION.md](./IMPLEMENTATION.md)** - Technical implementation details

## 🎯 Key Features

- ✅ Real-time model monitoring and drift detection
- ✅ Fairness metrics and bias assessment
- ✅ Governance policy management and enforcement
- ✅ Risk scoring and historical analysis
- ✅ Executive command centre dashboard (Phase 7)
- ✅ AI-powered insights via RunAnywhere SDK
- ✅ Complete audit trail and compliance logging
- ✅ Secure JWT authentication
- ✅ Multi-model registry and lifecycle management

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Frontend** | React 19 + TypeScript 5 + Vite 6 |
| **Backend** | FastAPI + SQLAlchemy + SQLite |
| **UI Components** | Recharts + React Router v6 |
| **Authentication** | JWT + Pydantic |
| **AI Integration** | RunAnywhere SDK (optional) |

## 📊 System Architecture

```
Frontend (React + TypeScript)
    ↓
API Gateway (FastAPI)
    ↓
Services Layer
    ├── Dashboard Service (Trends, Compliance)
    ├── Governance Service (Policy Engine)
    ├── Risk Service (Scoring & Analysis)
    ├── Drift Service (Data Drift Detection)
    └── Fairness Service (Bias Detection)
    ↓
Database (SQLite)
    ├── Models Registry
    ├── Risk History
    ├── Fairness Metrics
    ├── Governance Policies
    └── Audit Trail
```

## 🔐 Default Credentials

```
Email: demo@driftguardai.com
Password: [check with your team]
```

## 📁 Project Structure

```
DriftGuardAi-2.0/
├── src/                    # Frontend (React + TypeScript)
│   ├── pages/             # Page components
│   ├── components/        # Reusable UI components
│   ├── services/          # API integration
│   └── styles/            # CSS styling
├── backend/               # Backend (FastAPI)
│   └── app/
│       ├── api/          # API endpoints
│       ├── services/     # Business logic
│       ├── models/       # Database models
│       └── core/         # Core utilities
├── tests/                # Test suite
└── [Start scripts]        # start.sh / start.bat
```

## 🎯 Main Pages

| Page | Route | Purpose |
|------|-------|---------|
| **Login** | `/login` | JWT authentication |
| **Dashboard** | `/dashboard` | Model grid overview |
| **Model Detail** | `/model/:id` | Risk, drift, fairness metrics |
| **Governance** | `/governance` | Policy management |
| **Audit** | `/audit` | Deployment history |
| **Command Centre** | `/command-centre` | Executive dashboard |

## 🔄 API Overview

### Core Endpoints

**Authentication:**
- `POST /api/auth/login` - User login

**Dashboard (Phase 7):**
- `GET /api/dashboard/summary` - System metrics
- `GET /api/dashboard/risk-trends` - Risk trends
- `GET /api/dashboard/deployment-trends` - Deployment metrics
- `GET /api/dashboard/compliance-distribution` - Compliance stats
- `GET /api/dashboard/executive-summary` - Complete summary

**Models:**
- `GET /api/models` - List models
- `GET /api/models/:id` - Model details
- `GET /api/models/:id/drift` - Drift metrics
- `GET /api/models/:id/fairness` - Fairness metrics

**Governance:**
- `GET /api/governance/policies` - List policies
- `POST /api/governance/models/:id/evaluate` - Evaluate compliance

**Simulation:**
- `POST /api/simulation/governance-check` - Test policy

See [README_COMPREHENSIVE.md](./README_COMPREHENSIVE.md) for complete API reference.

## 🛠️ Development Commands

```bash
# Frontend
npm install          # Install dependencies
npm run dev         # Start dev server (http://localhost:5173)
npm run build       # Production build
npm run preview     # Preview production build

# Backend
pip install -r requirements.txt  # Install dependencies
python -m app.main              # Start server (http://localhost:5000)
pytest                          # Run tests
```

## 🚀 Deployment

**Frontend:**
```bash
npm run build && vercel --prod  # Deploy to Vercel
```

**Backend:**
```bash
docker build -t driftguardai .
docker run -p 5000:5000 driftguardai
```

## 📊 Performance Metrics

- Build time: ~7 seconds
- Frontend bundle: ~200KB gzipped
- Dashboard cache TTL: 60 seconds
- API response time: <500ms (avg)

## 🐛 Troubleshooting

**API Connection Issues:**
```bash
# Check backend is running
curl http://localhost:5000/api/health

# Verify frontend .env
cat .env

# Check CORS settings
# See BACKEND_SETUP.md for details
```

**Port Already in Use:**
```bash
# Use different port
npm run dev -- --port 3000
```

**Database Errors:**
```bash
# Reset database
rm backend/driftguardai.db
cd backend && python -m app.main
```

See [README_COMPREHENSIVE.md](./README_COMPREHENSIVE.md#-troubleshooting) for detailed troubleshooting.

## 📚 Complete Documentation

For comprehensive documentation including:
- Detailed setup instructions
- Configuration options
- API reference
- Architecture diagrams
- Development guidelines
- Deployment strategies

👉 **See [README_COMPREHENSIVE.md](./README_COMPREHENSIVE.md)**

## 🎓 Learning Path

1. Start with [QUICK_START.md](./QUICK_START.md) for 30-second setup
2. Explore [README_COMPREHENSIVE.md](./README_COMPREHENSIVE.md) for full details
3. Check [FRONTEND.md](./FRONTEND.md) for UI component docs
4. Review [IMPLEMENTATION.md](./IMPLEMENTATION.md) for technical details
5. Examine Phase documentation (PHASE1_*.md through PHASE7_*.md)

## 🔗 Key Documentation Files

- **Phase 1-5**: Core model monitoring features
- **Phase 6**: RunAnywhere SDK AI explanations integration
- **Phase 7**: Executive Command Centre dashboard
- **QA_AUDIT_REPORT.md**: Quality assurance findings
- **TECHNICAL_DOCUMENTATION_HACKATHON.txt**: Complete technical reference

## 🤝 Contributing

1. Create feature branch: `git checkout -b feature/description`
2. Make changes and test
3. Commit: `git commit -m "Clear description"`
4. Push: `git push origin feature/description`
5. Create Pull Request

## ⚖️ License

MIT License - See LICENSE file

## 🆘 Support

- 📖 Check documentation first (links above)
- 🐛 Review existing issues on GitHub
- 💬 Check browser console for errors (F12)
- 🔍 Run diagnostic: `./diagnose.sh` or `diagnose.bat`

---

**For complete information, see [README_COMPREHENSIVE.md](./README_COMPREHENSIVE.md) →**

Built with ❤️ for responsible AI governance | Last Updated: February 2025
