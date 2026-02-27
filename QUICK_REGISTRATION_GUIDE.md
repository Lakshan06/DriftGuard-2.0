# DriftGuardAI - Quick Registration Reference

## ⚡ Quick Start (30 seconds)

### In 3 Steps:

```
1. Click "📋 Register Model" on Dashboard
   ↓
2. Fill form (or use demo template)
   - Model Name: fraud_detection_prod_v1
   - Version: v1.0.0
   - Status: production
   ↓
3. Click "Register Model" → Done! ✅
```

---

## 📝 Required Fields Only

```
┌─────────────────────────────────┐
│ Model Name*    : my_model_v1    │
│ Version*       : v1.0.0         │
│ Deployment*    : production     │
│ Description    : (optional)     │
│ Training Acc   : (optional)     │
│ Fairness       : (optional)     │
│ Schema (JSON)  : (optional)     │
└─────────────────────────────────┘
         * = Required
```

---

## 🔄 Complete Lifecycle

```
REGISTRATION
    ↓
RUN SIMULATION
    ↓
MONITOR DRIFT & FAIRNESS
    ↓
GOVERNANCE REVIEW
    ↓
APPROVAL
    ↓
PRODUCTION DEPLOYMENT
    ↓
CONTINUOUS MONITORING
```

---

## 📊 Key Data Points to Provide

### For Production Models:

| Info | Example | Why? |
|------|---------|------|
| **Model Name** | `fraud_detection_v2` | Identify model uniquely |
| **Version** | `v2.1.0` | Track changes over time |
| **Accuracy** | `0.92` | Track performance |
| **Fairness** | `0.87` | Ensure no bias |
| **Features** | `{...}` JSON | Track what model uses |
| **Status** | `production` | Track deployment state |

---

## 🎯 Deployment Stages

### Stage 1: DRAFT
- Model registered but not tested
- No simulation run yet
- Safe for development

### Stage 2: STAGING
- Simulation completed
- Testing in progress
- Before production

### Stage 3: PRODUCTION
- Model live in production
- Active monitoring
- Real predictions

---

## ✅ Post-Registration Checklist

- [ ] Model registered ✓
- [ ] Simulation run complete
- [ ] Drift metrics reviewed
- [ ] Fairness metrics OK
- [ ] Risk score acceptable
- [ ] Governance policies passed
- [ ] Ready for production

---

## 🚀 Next Steps After Registration

```
1. IMMEDIATE
   └─ Run Simulation on model card

2. WITHIN 24 HOURS
   └─ Monitor drift detection results
   └─ Review fairness metrics

3. BEFORE PRODUCTION
   └─ Governance team review
   └─ Policy compliance check
   └─ Risk assessment

4. ONGOING
   └─ Daily monitoring dashboard
   └─ Weekly compliance report
   └─ Monthly performance review
```

---

## 📱 Quick API Reference

### Register Model

```bash
POST /api/models
Content-Type: application/json
Authorization: Bearer {token}

{
  "model_name": "my_model",
  "version": "v1.0.0",
  "deployment_status": "production",
  "training_accuracy": 0.92,
  "fairness_baseline": 0.87,
  "schema_definition": {"feature": "type"}
}
```

### Get Models

```bash
GET /api/models
Authorization: Bearer {token}
```

### Get Model Details

```bash
GET /api/models/{id}
Authorization: Bearer {token}
```

### Run Simulation

```bash
POST /api/models/{id}/run-simulation
Authorization: Bearer {token}
```

---

## 🛠️ Schema Definition Template

```json
{
  "feature_name_1": "float",
  "feature_name_2": "int",
  "feature_name_3": "string",
  "feature_name_4": "boolean",
  "feature_name_5": "datetime"
}
```

### Data Types Supported:
- `float` - Decimal numbers
- `int` - Integers
- `string` - Text
- `boolean` - True/False
- `datetime` - Timestamps
- `array` - List of values
- `object` - Nested JSON

---

## ⚠️ Common Mistakes to Avoid

```
❌ Don't: Use spaces in model names
✅ Do:   Use underscores: my_model_v1

❌ Don't: Skip schema definition
✅ Do:   Include feature list

❌ Don't: Use version like "final" or "new"
✅ Do:   Use semantic: v1.0.0

❌ Don't: Register with 0 accuracy
✅ Do:   Provide realistic baseline

❌ Don't: Forget deployment status
✅ Do:   Set to draft/staging/production
```

---

## 🔍 Demo Template (Use for Testing)

Click "🎭 Use Simulated Demo Template" to auto-fill:

```json
{
  "model_name": "fraud_detection_prod_v1",
  "version": "v1.0.0",
  "description": "Simulated fraud detection for demo",
  "training_accuracy": 0.92,
  "fairness_baseline": 0.85,
  "schema_definition": {
    "transaction_amount": "float",
    "customer_age": "int",
    "gender": "string",
    "country": "string",
    "device_type": "string"
  },
  "deployment_status": "draft"
}
```

---

## 🎓 Model Registration Best Practices

### 1. **Naming Convention**
```
{use_case}_{environment}_{version}

Examples:
- fraud_detection_prod_v1
- credit_scoring_staging_v2
- churn_prediction_prod_v1
```

### 2. **Version Format**
```
MAJOR.MINOR.PATCH

v1.0.0 = First release
v1.1.0 = Minor improvements
v1.0.1 = Bug fixes
v2.0.0 = Major changes
```

### 3. **Feature Description**
```
Always define key features:
✅ Transaction amount
✅ Customer demographics
✅ Temporal features
✅ Behavioral features
```

### 4. **Baseline Metrics**
```
Set realistic values:
- Accuracy: 0.85-0.95
- Fairness: 0.80-0.95
- Avoid 1.0 (too perfect)
- Avoid 0.5 (too low)
```

---

## 📊 Status Transitions

```
Draft (Initial)
  ↓ (After governance)
Staging (Testing)
  ↓ (After approval)
Production (Live)
  ↓ (If issues)
At Risk (Alert)
  ↓ (If failed)
Blocked (Error)
```

---

## 🔐 Permission Requirements

| Role | Can Register | Can Deploy | Can Review |
|------|--------------|-----------|-----------|
| Admin | ✅ Yes | ✅ Yes | ✅ Yes |
| ML Engineer | ✅ Yes | ✅ Yes | ✅ Yes |
| Analyst | ❌ No | ❌ No | ✅ Yes |
| Viewer | ❌ No | ❌ No | ❌ No |

---

## 💡 Pro Tips

### Tip 1: Test with Demo First
```
1. Register with demo template
2. Test entire workflow
3. Then register real model
```

### Tip 2: Version Your Models
```
Keep old versions:
- v1.0.0 (Original)
- v1.1.0 (Improvements)
- v2.0.0 (Major update)
```

### Tip 3: Document Features
```
Always fill schema_definition:
- Helps with monitoring
- Enables drift detection
- Required for compliance
```

### Tip 4: Set Realistic Baselines
```
❌ Don't: 99% accuracy baseline
✅ Do:   85-92% accuracy baseline
```

### Tip 5: Monitor Immediately
```
After registering:
1. Run simulation
2. Check drift metrics
3. Set up alerts
4. Schedule reviews
```

---

## 🆘 Need Help?

### Error: "Not authenticated"
→ Re-login to DriftGuardAI

### Error: "Permission denied"
→ Ask admin for ML Engineer role

### Error: "Invalid JSON schema"
→ Check schema brackets and syntax

### Model not showing up
→ Refresh dashboard (F5)

### Simulation won't run
→ Ensure model is registered first

---

## 📚 Full Documentation

For complete details, see: `MODEL_REGISTRATION_FLOW.md`

---

**Version**: 1.0  
**Last Updated**: February 27, 2024  
**Status**: Active ✅

