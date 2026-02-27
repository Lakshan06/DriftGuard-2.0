# DriftGuardAI - Model Registration Flow & Guide

## Overview

Model registration in DriftGuardAI is a crucial first step in the ML model governance lifecycle. This document provides a complete guide on how to register a production model and the entire flow it follows.

---

## 📋 Table of Contents

1. [Registration Flow Overview](#registration-flow-overview)
2. [Prerequisites](#prerequisites)
3. [Step-by-Step Registration Guide](#step-by-step-registration-guide)
4. [API Details](#api-details)
5. [Database Schema](#database-schema)
6. [Post-Registration Actions](#post-registration-actions)
7. [Production Deployment](#production-deployment)
8. [Use Cases & Examples](#use-cases--examples)

---

## Registration Flow Overview

### High-Level Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                   USER INITIATES REGISTRATION                   │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
        ┌────────────────────────────────────┐
        │  1. Dashboard - Click "Register"   │
        │     - Opens Modal Form             │
        └────────────┬───────────────────────┘
                     │
                     ▼
    ┌─────────────────────────────────────────┐
    │  2. Fill Registration Form             │
    │  - Model Name (required)               │
    │  - Version (required)                  │
    │  - Description                         │
    │  - Training Accuracy                   │
    │  - Fairness Baseline                   │
    │  - Schema Definition (JSON)            │
    │  - Deployment Status                   │
    └──────────────┬──────────────────────────┘
                   │
                   ▼
  ┌────────────────────────────────────────────┐
  │  3. Form Validation (Frontend)            │
  │  - Check required fields                  │
  │  - Validate JSON schema                   │
  │  - Validate numeric values                │
  └─────────────┬──────────────────────────────┘
                │
                ▼
    ┌──────────────────────────────────────┐
    │  4. Submit to Backend                │
    │  POST /api/models                    │
    │  + Bearer Token                      │
    │  + Model Data (JSON)                 │
    └─────────┬──────────────────────────────┘
              │
              ▼
  ┌────────────────────────────────────────────┐
  │  5. Backend Processing                    │
  │  - Validate Authorization (ML Engineer)   │
  │  - Create ModelRegistry record            │
  │  - Save to Database                       │
  │  - Return Model with ID                   │
  └────────────┬───────────────────────────────┘
               │
               ▼
      ┌──────────────────────────────────┐
      │  6. Frontend Updates             │
      │  - Close Modal                   │
      │  - Refresh Models List           │
      │  - Display New Model on Dashboard│
      └──────────────┬─────────────────────┘
                     │
                     ▼
           ┌──────────────────────────────┐
           │  ✅ REGISTRATION COMPLETE    │
           │  Model ready for simulation  │
           └──────────────────────────────┘
                     │
                     ▼
      ┌──────────────────────────────────────┐
      │  7. Next Steps Available             │
      │  - Run Simulation                    │
      │  - Check Drift                       │
      │  - Governance Review                │
      │  - Deploy to Production              │
      └──────────────────────────────────────┘
```

---

## Prerequisites

Before registering a production model, ensure you have:

1. **✅ User Account** with ML Engineer or Admin role
2. **✅ Logged into DriftGuardAI** dashboard
3. **✅ Model Information** (see "Required Information" below)
4. **✅ Backend Running** (API must be accessible)

### Required Information

| Field | Type | Required | Example | Notes |
|-------|------|----------|---------|-------|
| **Model Name** | String | ✅ Yes | `fraud_detection_prod_v1` | Unique identifier for model |
| **Version** | String | ✅ Yes | `v1.0.0` | Semantic versioning recommended |
| **Description** | String | ❌ No | `Production fraud detection model...` | Brief description |
| **Training Accuracy** | Float (0-1) | ❌ No | `0.92` | Model training performance |
| **Fairness Baseline** | Float (0-1) | ❌ No | `0.85` | Expected fairness metric |
| **Schema Definition** | JSON | ❌ No | `{"feature_name": "type"}` | Input feature definitions |
| **Deployment Status** | Enum | ✅ Yes | `production`, `staging`, `draft` | Current deployment state |

---

## Step-by-Step Registration Guide

### Step 1: Access Dashboard

```
1. Navigate to DriftGuardAI Dashboard
   URL: http://localhost:3000/dashboard
   
2. Ensure you're logged in as ML Engineer or Admin
```

### Step 2: Open Registration Modal

```
Click the "📋 Register Model" button on the Dashboard
Location: Top-right corner of dashboard
```

### Step 3: Choose Registration Method

**Option A: Manual Registration**
- Fill in all fields manually
- Provide your own model specifications

**Option B: Demo Template (For Testing)**
- Click "🎭 Use Simulated Demo Template"
- Pre-fills fraud detection demo model
- Useful for testing workflows

### Step 4: Fill Registration Form

#### Example 1: Fraud Detection Model

```json
{
  "model_name": "fraud_detection_prod_v1",
  "version": "v1.0.0",
  "description": "Production fraud detection model for e-commerce transactions",
  "training_accuracy": 0.92,
  "fairness_baseline": 0.85,
  "schema_definition": {
    "transaction_amount": "float",
    "customer_age": "int",
    "gender": "string",
    "country": "string",
    "device_type": "string",
    "transaction_type": "string",
    "time_of_day": "int",
    "customer_lifetime_value": "float"
  },
  "deployment_status": "production"
}
```

#### Example 2: Credit Scoring Model

```json
{
  "model_name": "credit_scoring_prod_v2",
  "version": "v2.1.0",
  "description": "Production credit scoring model for loan applications",
  "training_accuracy": 0.88,
  "fairness_baseline": 0.87,
  "schema_definition": {
    "credit_history_months": "int",
    "income": "float",
    "employment_years": "int",
    "existing_debt": "float",
    "age": "int",
    "education_level": "string",
    "marital_status": "string"
  },
  "deployment_status": "staging"
}
```

#### Example 3: Customer Churn Model

```json
{
  "model_name": "churn_prediction_prod_v1",
  "version": "v1.3.2",
  "description": "Production customer churn prediction model",
  "training_accuracy": 0.85,
  "fairness_baseline": 0.90,
  "schema_definition": {
    "customer_age": "int",
    "subscription_months": "int",
    "monthly_charges": "float",
    "total_charges": "float",
    "contract_type": "string",
    "internet_service": "string",
    "payment_method": "string",
    "tech_support": "boolean"
  },
  "deployment_status": "production"
}
```

### Step 5: Validate Form

Frontend automatically validates:
- ✅ Required fields are filled
- ✅ Schema JSON is valid
- ✅ Numeric values are in correct range (0-1 for scores)
- ✅ Version format is acceptable

### Step 6: Submit Registration

```
Click "Register Model" button
- Form is submitted to backend
- Loading state shown during submission
- Modal closes on success
```

---

## API Details

### Registration Endpoint

**POST** `/api/models`

#### Request Headers
```http
Content-Type: application/json
Authorization: Bearer {token}
```

#### Request Body
```json
{
  "model_name": "string (required)",
  "version": "string (required)",
  "description": "string (optional)",
  "training_accuracy": "float (optional, 0-1)",
  "fairness_baseline": "float (optional, 0-1)",
  "schema_definition": "JSON object (optional)",
  "deployment_status": "string (required: draft|staging|production)"
}
```

#### Response (201 Created)
```json
{
  "id": 1,
  "model_name": "fraud_detection_prod_v1",
  "version": "v1.0.0",
  "description": "Production fraud detection model...",
  "training_accuracy": 0.92,
  "fairness_baseline": 0.85,
  "schema_definition": {
    "transaction_amount": "float",
    "customer_age": "int"
  },
  "deployment_status": "production",
  "status": "draft",
  "created_by": 5,
  "created_at": "2024-02-27T10:30:00.000Z"
}
```

#### Error Response (400 Bad Request)
```json
{
  "detail": "Model name is required"
}
```

#### Error Response (401 Unauthorized)
```json
{
  "detail": "Not authenticated"
}
```

#### Error Response (403 Forbidden)
```json
{
  "detail": "User does not have permission to register models"
}
```

### Backend Implementation

**File**: `backend/app/api/model_registry.py`

```python
@router.post("/", response_model=ModelRegistryResponse, status_code=status.HTTP_201_CREATED)
def create_model(
    model: ModelRegistryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "ml_engineer"]))
):
    """
    Register a new ML model in the system.
    
    Role Requirements: admin, ml_engineer
    
    Returns: Registered model with ID
    """
    return model_registry_service.create_model(
        db=db, 
        model=model, 
        user_id=current_user.id
    )
```

---

## Database Schema

### model_registry Table

```sql
CREATE TABLE model_registry (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    model_name VARCHAR(255) NOT NULL UNIQUE,
    version VARCHAR(50) NOT NULL,
    description TEXT,
    training_accuracy FLOAT,
    fairness_baseline FLOAT,
    schema_definition JSON,
    deployment_status VARCHAR(50) NOT NULL DEFAULT 'draft',
    status VARCHAR(50) NOT NULL DEFAULT 'draft',
    created_by INTEGER NOT NULL REFERENCES users(id),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_model_name (model_name),
    INDEX idx_created_by (created_by)
);
```

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Unique model identifier (auto-increment) |
| `model_name` | String | Model name (unique) |
| `version` | String | Semantic version (e.g., v1.0.0) |
| `description` | Text | Model description |
| `training_accuracy` | Float | Training set accuracy (0-1) |
| `fairness_baseline` | Float | Expected fairness metric (0-1) |
| `schema_definition` | JSON | Input feature schema |
| `deployment_status` | String | Deployment state: draft, staging, production |
| `status` | String | Governance status: draft, approved, deployed, at_risk, blocked |
| `created_by` | Integer | User ID who registered the model |
| `created_at` | DateTime | Registration timestamp |

---

## Post-Registration Actions

### Immediately Available Operations

Once a model is registered, you can:

#### 1. **View Model Details**
```
Navigate to: Dashboard → Model Card → Click Model Name
Shows:
- Model metadata
- Registration timestamp
- Training metrics
- Current status
```

#### 2. **Run Simulation**
```
Click: "Run Simulation" button on model card
Generates:
- Prediction logs
- Drift metrics
- Fairness metrics
- Risk scores
```

#### 3. **Check Simulation Status**
```
GET /api/models/{model_id}/simulation-status
Returns:
- has_simulation: Whether simulation has run
- has_prediction_logs: Prediction data exists
- has_risk_history: Risk scores available
- has_drift_metrics: Drift detection data exists
```

#### 4. **View Model Drift**
```
GET /api/models/{model_id}/drift
Returns:
- Feature-level drift metrics
- PSI (Population Stability Index)
- KS (Kolmogorov-Smirnov) statistics
- Drift detection flags
```

### Recommended Next Steps

```
1. Run Simulation
   └─ Generate baseline predictions and metrics
   
2. Monitor Drift Detection
   └─ Check for data distribution changes
   
3. Review Fairness Metrics
   └─ Ensure model fairness across protected attributes
   
4. Governance Review
   └─ Submit for policy checks
   
5. Approval & Deployment
   └─ Change status to "approved" or "deployed"
```

---

## Production Deployment

### Pre-Deployment Checklist

Before deploying to production, ensure:

- ✅ Model is registered with `deployment_status: "production"`
- ✅ Simulation has been run successfully
- ✅ Drift metrics are within acceptable thresholds
- ✅ Fairness metrics meet organizational standards
- ✅ Governance policies have been reviewed
- ✅ Risk score is below critical threshold
- ✅ Model has passed all compliance checks

### Deployment Status States

```
draft (Initial state)
    ↓
staging (Ready for testing)
    ↓
production (Live in production)
    ↓
at_risk (Issues detected)
    ↓
blocked (Failed governance checks)
```

### Update Deployment Status

**ENDPOINT**: `PUT /api/models/{model_id}`

```bash
curl -X PUT http://localhost:5000/api/models/1 \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "deployment_status": "production"
  }'
```

---

## Use Cases & Examples

### Use Case 1: Register Fraud Detection Model

**Scenario**: Financial institution registers new fraud detection model

```json
{
  "model_name": "fraud_detector_2024_prod",
  "version": "v2.1.0",
  "description": "Advanced fraud detection with ensemble methods",
  "training_accuracy": 0.94,
  "fairness_baseline": 0.92,
  "schema_definition": {
    "transaction_amount": "float",
    "merchant_category": "string",
    "card_present": "boolean",
    "days_since_card_issue": "int",
    "customer_age": "int",
    "country_code": "string",
    "transaction_time": "datetime"
  },
  "deployment_status": "staging"
}
```

**Workflow**:
1. Register model in staging environment
2. Run simulation with production data sample
3. Monitor drift detection for 1 week
4. If acceptable, promote to production
5. Set up continuous monitoring

---

### Use Case 2: Register Credit Risk Model

**Scenario**: Bank registers credit risk assessment model

```json
{
  "model_name": "credit_risk_assessment_v3",
  "version": "v3.0.1",
  "description": "Credit risk scoring for personal loans",
  "training_accuracy": 0.89,
  "fairness_baseline": 0.88,
  "schema_definition": {
    "annual_income": "float",
    "credit_score": "int",
    "employment_months": "int",
    "debt_to_income_ratio": "float",
    "loan_amount": "float",
    "age": "int",
    "gender": "string",
    "education": "string"
  },
  "deployment_status": "production"
}
```

**Workflow**:
1. Direct production deployment with monitoring
2. Set up governance policies
3. Configure fairness thresholds
4. Enable real-time drift detection
5. Schedule weekly compliance reviews

---

### Use Case 3: Register Recommendation Engine

**Scenario**: E-commerce registers product recommendation model

```json
{
  "model_name": "product_recommender_v1",
  "version": "v1.5.0",
  "description": "Personalized product recommendation engine",
  "training_accuracy": 0.76,
  "fairness_baseline": 0.85,
  "schema_definition": {
    "user_id": "string",
    "browsing_history": "array",
    "purchase_history": "array",
    "user_age_group": "string",
    "device_type": "string",
    "session_duration": "int",
    "category_preferences": "object"
  },
  "deployment_status": "draft"
}
```

**Workflow**:
1. Register in draft mode
2. Run A/B testing simulation
3. Compare with baseline model
4. Collect user feedback metrics
5. Gradually roll out to production (canary deployment)

---

## Common Issues & Troubleshooting

### Issue: "Not authenticated"
**Cause**: Bearer token missing or invalid
**Solution**: 
- Ensure you're logged in
- Check token in localStorage
- Re-login if needed

### Issue: "User does not have permission"
**Cause**: User role is not admin or ml_engineer
**Solution**:
- Contact system admin to grant appropriate role
- Verify user permissions

### Issue: "Schema definition must be valid JSON"
**Cause**: JSON format is incorrect
**Solution**:
- Use JSON validator tool
- Ensure proper quotes and braces
- Check for trailing commas

### Issue: Model appears but simulation fails
**Cause**: Schema definition doesn't match data
**Solution**:
- Verify schema matches actual features
- Update schema_definition
- Re-run simulation

---

## Monitoring Post-Registration

### Monitoring Dashboard

Access model monitoring at:
```
Dashboard → Model Card → View Details → Monitoring Tab
```

### Key Metrics to Monitor

1. **Drift Detection**
   - PSI (Population Stability Index) > 0.25 = Alert
   - Feature-level changes

2. **Fairness Metrics**
   - Demographic parity violations
   - Equal opportunity differences

3. **Risk Score**
   - Baseline vs current risk
   - Risk trend (improving/degrading/stable)

4. **Prediction Volume**
   - Daily prediction count
   - Prediction latency

---

## Summary

### Registration Workflow

```
┌─────────────────────────────────────────┐
│ 1. Login to Dashboard                   │
└────────────┬────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────┐
│ 2. Click "Register Model"               │
└────────────┬────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────┐
│ 3. Fill Form / Use Demo Template        │
└────────────┬────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────┐
│ 4. Click "Register Model"               │
└────────────┬────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────┐
│ 5. Receive Model ID                     │
└────────────┬────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────┐
│ 6. Run Simulation                       │
└────────────┬────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────┐
│ 7. Monitor & Govern                     │
└─────────────────────────────────────────┘
```

---

**For more information**, please refer to:
- Dashboard UI Guide
- Governance Policy Documentation
- Simulation & Monitoring Guide
- API Reference Documentation

