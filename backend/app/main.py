from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, model_registry, logs, drift, risk, fairness, governance, phase6, dashboard, simulation, ai_explanations, synthetic, websocket
from app.database.base import Base
from app.database.session import engine, get_db
from app.services import health_service, auth_service
from app.models.governance_policy import GovernancePolicy
from app.core.logging_config import logger
from datetime import datetime
from fastapi import Depends
from sqlalchemy.orm import Session
from app.schemas.user import UserCreate
from app.core.event_bus import initialize_event_bus
from app.services.realtime_stream_service import initialize_realtime_service
from app.services.system_health_service import initialize_health_service
from app.services.alert_service import initialize_alert_service

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="DriftGuardAI 2.0",
    description="AI Governance and Model Lifecycle Intelligence Platform - Phase 7",
    version="7.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Phase 1 routers
app.include_router(auth.router, prefix="/api")
app.include_router(model_registry.router, prefix="/api")

# Phase 2 routers
app.include_router(logs.router, prefix="/api")
app.include_router(drift.router, prefix="/api")
app.include_router(risk.router, prefix="/api")

# Phase 3 routers
app.include_router(fairness.router, prefix="/api")

# Phase 5 routers
app.include_router(governance.router, prefix="/api")
app.include_router(governance.policy_router, prefix="/api")

# Phase 6 routers (RunAnywhere SDK Intelligence Layer)
app.include_router(phase6.router, prefix="/api")

# Phase 7 routers (Executive Command Center + Simulation)
app.include_router(dashboard.router, prefix="/api")
app.include_router(simulation.router, prefix="/api")

# Enhanced AI Explanations (Real LLM integration)
app.include_router(ai_explanations.router, prefix="/api")

# Real-Time Monitoring & Synthetic Models
app.include_router(synthetic.router, prefix="/api")

# WebSocket Real-Time Endpoints
app.include_router(websocket.router, prefix="/api")

# Track app startup time for uptime calculation
_app_startup_time = None


@app.on_event("startup")
async def startup_event():
    global _app_startup_time
    _app_startup_time = datetime.utcnow()
    
    # Initialize Event Bus for real-time monitoring
    try:
        await initialize_event_bus()
        logger.info("✓ Event Bus initialized")
    except Exception as e:
        logger.warning(f"Could not initialize Event Bus: {e}")
    
    # Initialize Real-Time Stream Service
    try:
        await initialize_realtime_service()
        logger.info("✓ Real-Time Stream Service initialized")
    except Exception as e:
        logger.warning(f"Could not initialize Real-Time Stream Service: {e}")
    
    # Initialize System Health Monitoring Service
    try:
        await initialize_health_service()
        logger.info("✓ System Health Monitoring Service initialized")
    except Exception as e:
        logger.warning(f"Could not initialize System Health Service: {e}")
    
    # Initialize Alert Service
    try:
        await initialize_alert_service()
        logger.info("✓ Alert Service initialized")
    except Exception as e:
        logger.warning(f"Could not initialize Alert Service: {e}")
    
    # Initialize demo users if they don't exist
    try:
        db = next(get_db())
        
        # Demo user 1
        demo_user_email = "demo@driftguardai.com"
        existing_user = auth_service.get_user_by_email(db, demo_user_email)
        if not existing_user:
            demo_user = UserCreate(
                email=demo_user_email,
                password="password123",
                role="admin"
            )
            auth_service.create_user(db, demo_user)
            logger.info(f"✓ Created demo user: {demo_user_email}")
        
        # Demo user 2
        test_user_email = "testuser@example.com"
        existing_test_user = auth_service.get_user_by_email(db, test_user_email)
        if not existing_test_user:
            test_user = UserCreate(
                email=test_user_email,
                password="password123",
                role="ml_engineer"
            )
            auth_service.create_user(db, test_user)
            logger.info(f"✓ Created test user: {test_user_email}")
        
        # Seed default governance policy if none exists
        existing_policy = db.query(GovernancePolicy).filter(GovernancePolicy.active == True).first()
        if not existing_policy:
            default_policy = GovernancePolicy(
                name="Default Production Policy",
                max_allowed_mri=80.0,              # Block models with MRI > 80
                max_allowed_disparity=0.15,        # Flag models with disparity > 15%
                approval_required_above_mri=60.0,  # Require approval for MRI > 60
                active=True
            )
            db.add(default_policy)
            db.commit()
            logger.info(f"✓ Created default governance policy: '{default_policy.name}'")
        else:
            logger.info(f"✓ Active governance policy already exists: '{existing_policy.name}'")
        
        db.close()
    except Exception as e:
        logger.warning(f"Could not initialize demo users or policies: {e}")


@app.get("/")
def root():
    return {
        "message": "DriftGuardAI 2.0 API - Phase 7",
        "version": "7.0.0",
        "status": "operational",
        "features": [
            "JWT Authentication",
            "Model Registry",
            "Prediction Logging",
            "Drift Detection (PSI + KS)",
            "Risk Scoring (MRI)",
            "Fairness Monitoring",
            "Governance Policy Enforcement",
            "Deployment Control",
            "RunAnywhere SDK Intelligence Layer",
            "Executive Command Center",
            "Governance Simulation Mode",
            "Real AI Explanations (Claude/GPT-4)"
        ]
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/system/health")
def get_system_health(db: Session = Depends(get_db)):
    """
    Get system health status.
    No authentication required.
    
    Returns:
    - database: "ok" | "error"
    - active_policy: boolean
    - sdk_status: "available" | "unavailable"
    - uptime: uptime in seconds
    - version: API version
    
    Safe endpoint - no sensitive data exposure.
    """
    global _app_startup_time
    uptime_seconds = 0
    if _app_startup_time:
        uptime_seconds = int((datetime.utcnow() - _app_startup_time).total_seconds())
    
    return health_service.get_system_health(db, uptime_seconds)
