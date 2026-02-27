# DriftGuardAI - Model Registration & Lifecycle Flowchart

## 🔄 Complete Model Lifecycle Flow

```
╔════════════════════════════════════════════════════════════════════════════╗
║                    DRIFTGUARDAI MODEL LIFECYCLE                            ║
╚════════════════════════════════════════════════════════════════════════════╝

                              ┌─────────────────┐
                              │  ML ENGINEER    │
                              │  LOGS IN        │
                              └────────┬────────┘
                                       │
                       ┌───────────────▼──────────────┐
                       │   DASHBOARD - MODEL MGMT     │
                       │   Available Actions:         │
                       │   • Register Model           │
                       │   • View Models              │
                       │   • Run Simulations          │
                       └───────────────┬──────────────┘
                                       │
              ┌────────────────────────┴─────────────────────────┐
              │                                                  │
              ▼                                                  ▼
    ┌────────────────────┐                          ┌─────────────────────┐
    │ NEW MODEL WIZARD   │                          │ VIEW EXISTING MODEL │
    │ (Registration)     │                          │ (Management)        │
    └────────┬───────────┘                          └─────────┬───────────┘
             │                                               │
             │ Opens Modal Form                              │
             │                                               │
             ▼                                               ▼
    ┌─────────────────────────────────────────────────────────────┐
    │              REGISTRATION FORM                            │
    │  ┌─────────────────────────────────────────────────────┐  │
    │  │ * Model Name:          fraud_detection_prod_v1     │  │
    │  │ * Version:             v1.0.0                      │  │
    │  │ * Deployment Status:   [ draft / staging / prod ]  │  │
    │  │   Description:         (optional)                  │  │
    │  │   Training Accuracy:   0.92                        │  │
    │  │   Fairness Baseline:   0.85                        │  │
    │  │   Schema (JSON):       {features}                  │  │
    │  │  ┌────────────────────────────────────────────┐   │  │
    │  │  │ [🎭 Use Demo Template] [Register] [Cancel]│   │  │
    │  │  └────────────────────────────────────────────┘   │  │
    │  └─────────────────────────────────────────────────────┘  │
    └────────────┬──────────────────────────────────────────────┘
                 │
         Validation Check
         ├─ Required fields?
         ├─ Valid JSON?
         ├─ Numeric ranges?
         └─ User permissions?
                 │
        ┌────────┴────────┐
        │                 │
      ✅ Valid          ❌ Invalid
        │                 │
        ▼                 ▼
    ┌────────────┐  ┌──────────────┐
    │ SUBMIT TO  │  │ ERROR: Show  │
    │ BACKEND    │  │ Error Message│
    │            │  │ Retry        │
    └────┬───────┘  └──────────────┘
         │
         │ POST /api/models
         │ {model_data}
         │
         ▼
    ╔════════════════════════════════════════╗
    ║     BACKEND PROCESSING                 ║
    ║  1. Verify token (Bearer)              ║
    ║  2. Check permissions (ML Engineer)    ║
    ║  3. Validate data schema               ║
    ║  4. Create ModelRegistry entry         ║
    ║  5. Save to Database                   ║
    ║  6. Generate Model ID                  ║
    ║  7. Return Response                    ║
    ╚════════════────┬═════════════════════╝
                     │
        ┌────────────┴─────────────┐
        │                          │
      ✅ Success (201)          ❌ Error
        │                          │
        ▼                          ▼
    ┌────────────────────┐    ┌──────────────┐
    │ Return Model w/ ID │    │ 400 Bad Req  │
    │ {                  │    │ 401 Unauth   │
    │   id: 1,           │    │ 403 Forbidden│
    │   model_name: ..., │    │ 500 Error    │
    │   ...              │    └──────────────┘
    │ }                  │
    └────────┬───────────┘
             │
             ▼
    ┌─────────────────────────────┐
    │ FRONTEND UPDATES            │
    │ • Close Modal               │
    │ • Refresh Models List       │
    │ • Show Success Message      │
    │ • Model appears on Dashboard│
    └────────┬────────────────────┘
             │
             ▼
    ╔═════════════════════════════════════════════════════════════╗
    ║              ✅ MODEL REGISTERED SUCCESSFULLY              ║
    ║  Status: DRAFT                                             ║
    ║  Ready for: Simulation, Monitoring, Governance            ║
    ╚════════════┬═══════════════════════════════════════════════╝
                 │
    ┌────────────┼────────────┐
    │            │            │
    ▼            ▼            ▼
SIMULATION    MONITORING   GOVERNANCE
    │            │            │
    │ Run         │ View       │ Submit for
    │ Simulation  │ Drift      │ Review
    │ & Collect   │ & Fairness │
    │ Metrics     │ Metrics    │
    │            │            │
    └────────────┼────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │  ANALYSIS & MONITORING          │
    │  • Health Score                 │
    │  • Risk Classification          │
    │  • Drift Detection              │
    │  • Fairness Assessment          │
    │  • Governance Review            │
    └────────────┬────────────────────┘
                 │
        ┌────────┴─────────┐
        │                  │
        ▼                  ▼
    ✅ APPROVED        ❌ ISSUES
        │                  │
        │                  ▼
        │            ┌──────────────┐
        │            │ FLAG AS:     │
        │            │ • At Risk    │
        │            │ • Blocked    │
        │            └──────────────┘
        │                  │
        │                  ▼
        │            ┌──────────────────┐
        │            │ ALERT & NOTIFY   │
        │            │ Governance Team  │
        │            └──────────────────┘
        │
        ▼
    ┌────────────────────────┐
    │ UPDATE STATUS          │
    │ • staging → production │
    │ • draft → staging      │
    └────────────┬───────────┘
                 │
                 ▼
    ╔════════════════════════════════════════════════════════╗
    ║          🚀 READY FOR PRODUCTION                      ║
    ║  • Status: PRODUCTION                                ║
    ║  • Active Monitoring: ON                             ║
    ║  • Continuous Drift Detection: ON                    ║
    ║  • Real-time Alerts: ENABLED                         ║
    ╚════════════════┬═════════════════════════════════════╝
                     │
                     ▼
    ┌─────────────────────────────────────┐
    │  CONTINUOUS OPERATIONS              │
    │  • 24/7 Monitoring                  │
    │  • Daily Reports                    │
    │  • Weekly Compliance Checks         │
    │  • Monthly Reviews                  │
    │  • Quarterly Retraining             │
    └─────────────────────────────────────┘
```

---

## 📊 Registration Decision Tree

```
                    START
                      │
        ┌─────────────▼─────────────┐
        │   Do you have model?      │
        └──────────┬────────┬───────┘
                   │ YES    │ NO
                   │        └──→ Build/Train Model First
                   │
        ┌──────────▼──────────────┐
        │ Is it production ready? │
        └──────────┬────────┬─────┘
                   │ YES    │ NO
                   │        │
                   │        └──→ Set Status: "draft"
                   │
        ┌──────────▼──────────────┐
        │ Have you tested it?     │
        └──────────┬────────┬─────┘
                   │ YES    │ NO
                   │        │
                   │        └──→ Set Status: "staging"
                   │
        ┌──────────▼──────────────┐
        │ Have metrics baseline?  │
        └──────────┬────────┬─────┘
                   │ YES    │ NO
                   │        │
                   │        └──→ Estimate & Use Demo
                   │
        ┌──────────▼──────────────────┐
        │ Click "Register Model" ✅   │
        └──────────────┬───────────────┘
                       │
        ┌──────────────▼─────────────┐
        │ Review Registration Form   │
        │ • All fields filled?       │
        │ • Valid JSON schema?       │
        │ • Correct data types?      │
        └──────────────┬─────────────┘
                       │
        ┌──────────────▼──────────────────┐
        │ Click "Register Model" (Submit) │
        └──────────────┬──────────────────┘
                       │
        ┌──────────────▼────────────────┐
        │ ✅ Model Registered!         │
        │ Next: Run Simulation          │
        └──────────────────────────────┘
```

---

## 🎯 Model State Machine

```
    ┌──────────┐
    │  DRAFT   │  Initial state after registration
    └────┬─────┘
         │
         │ (After testing & approval)
         ▼
    ┌──────────────┐
    │   STAGING    │  Pre-production testing
    └────┬─────────┘
         │
         │ (Governance approved)
         ▼
    ┌──────────────┐
    │  PRODUCTION  │  Live in production
    └────┬───┬─────┘
         │   │
         │   │ (If issues detected)
         │   └────────────┐
         │                ▼
         │          ┌──────────────┐
         │          │   AT_RISK    │  Issues detected
         │          └──────┬───────┘
         │                 │
         │   ┌─────────────┘
         │   │
         │   ├──→ (Issue fixed)
         │   │    │
         │   │    ▼
         │   │  PRODUCTION (back to normal)
         │   │
         │   └──→ (Issue not fixed)
         │        │
         │        ▼
         │      BLOCKED (Failed checks)
         │
         └────→ (Retire model)
                 │
                 ▼
              ARCHIVED
```

---

## 📈 Registration Metrics Flow

```
┌─────────────────────────────────────────┐
│     USER REGISTERS MODEL                │
└─────────────┬───────────────────────────┘
              │
              ▼
    ┌──────────────────────┐
    │ Collect Metrics:     │
    │ • Training Accuracy  │
    │ • Fairness Baseline  │
    │ • Feature Schema     │
    │ • Model Version      │
    └─────────┬────────────┘
              │
              ▼
    ┌──────────────────────┐
    │ Store in Database    │
    │ model_registry table │
    └─────────┬────────────┘
              │
              ▼
    ┌──────────────────────────────────────┐
    │ Enable Monitoring Dashboards:        │
    │ • Health Score Tracking              │
    │ • Drift Detection                    │
    │ • Fairness Monitoring                │
    │ • Risk Assessment                    │
    │ • Compliance Reports                 │
    └─────────┬──────────────────────────┘
              │
              ▼
    ┌──────────────────────────┐
    │ Generate Real-Time Report│
    │ POST /generate-report    │
    │ • Uses actual metrics    │
    │ • Real risk scores       │
    │ • Actual health data     │
    └──────────────────────────┘
```

---

## 🔐 Authorization Flow

```
┌─────────────────────────┐
│  USER SENDS REQUEST     │
│  POST /api/models       │
└────────────┬────────────┘
             │
             ▼
    ┌─────────────────────┐
    │ Extract Bearer Token│
    │ From Authorization  │
    │ Header              │
    └────────────┬────────┘
                 │
                 ▼
    ┌──────────────────────────┐
    │ Verify Token Signature   │
    │ & Expiration             │
    └────────┬─────────────────┘
             │
    ┌────────┴─────────┐
    │                  │
  ✅ Valid          ❌ Invalid
    │                  │
    ▼                  ▼
┌────────────┐   ┌──────────────┐
│ Get User   │   │ Return 401   │
│ from Token │   │ Unauthorized │
└────┬───────┘   └──────────────┘
     │
     ▼
┌────────────────────────┐
│ Check User Permissions │
│ Roles:                 │
│ • admin ✓              │
│ • ml_engineer ✓        │
│ • analyst ✗            │
│ • viewer ✗             │
└────┬───────────────────┘
     │
  ┌──┴──┐
  │     │
✅ OK  ❌ Denied
  │     │
  ▼     ▼
┌─────┐ ┌──────────────┐
│ OK  │ │ Return 403   │
├─────┤ │ Forbidden    │
│Proc │ └──────────────┘
│eed  │
└─────┘
```

---

## 🗄️ Database Integration

```
┌──────────────────────┐
│  Frontend (React)    │
│  Registration Modal  │
└──────────┬───────────┘
           │
           │ POST /models
           │ (JSON with model data)
           │
           ▼
┌──────────────────────────────┐
│  Backend (FastAPI)           │
│  /api/models endpoint        │
└──────────┬───────────────────┘
           │
           │ Validation
           │ Authorization
           │
           ▼
┌──────────────────────────────┐
│  model_registry_service      │
│  • create_model()            │
│  • validate_schema()         │
│  • check_duplicates()        │
└──────────┬───────────────────┘
           │
           │ ORM Query
           │
           ▼
┌──────────────────────────────┐
│  SQLAlchemy ORM              │
│  ModelRegistry Class         │
│  Map to DB Schema            │
└──────────┬───────────────────┘
           │
           │ SQL Insert
           │
           ▼
┌──────────────────────────────┐
│  PostgreSQL Database         │
│  model_registry Table        │
│  INSERT INTO ...             │
└──────────┬───────────────────┘
           │
           │ Commit
           │
           ▼
┌──────────────────────────────┐
│  Response                    │
│  {                           │
│    id: 1,                    │
│    model_name: ...,          │
│    created_at: ...           │
│  }                           │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│  Frontend (React)            │
│  Update UI                   │
│  Show in Models List         │
└──────────────────────────────┘
```

---

## ⏰ Timeline Example

```
10:00 AM
├─ User logs in
│
10:02 AM
├─ Clicks "Register Model"
├─ Modal opens
│
10:05 AM
├─ Fills in form
├─ Model Name: fraud_v1
├─ Version: v1.0.0
├─ Status: production
│
10:06 AM
├─ Clicks "Register"
├─ Form submits
│
10:07 AM
├─ Backend processes
├─ Database INSERT
├─ Returns Model ID: 42
│
10:08 AM
├─ Frontend updates
├─ Modal closes
├─ Model appears in list
│
10:10 AM
├─ User sees new model
├─ Clicks "Run Simulation"
│
10:15 AM
├─ Simulation completes
├─ Metrics calculated
│
10:20 AM
├─ Reports generated
├─ Real data displayed
│
10:25 AM
├─ Governance review
├─ Status → Production
│
✅ COMPLETE
```

---

**Legend:**
- ✅ = Success/Approved
- ❌ = Error/Rejected
- → = Process Flow
- ┌─┐ = Decision Point

