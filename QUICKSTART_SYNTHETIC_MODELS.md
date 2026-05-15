# Quick Start Guide - Synthetic Models & Real-Time Monitoring

## Prerequisites

- Python 3.8+
- Node.js 16+ (for frontend)
- PostgreSQL (or SQLite for testing)

## Step 1: Setup Backend

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Run migrations to create new tables
python -m scripts.migrate_realtime_tables

# Start the server
uvicorn app.main:app --reload --port 8000
```

Expected output:
```
✓ Event Bus initialized
✓ Created demo user: demo@driftguardai.com
✓ Created test user: testuser@example.com
✓ Active governance policy already exists
INFO:     Application startup complete.
```

## Step 2: Test API Endpoints

### 1. Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo@driftguardai.com",
    "password": "password123"
  }'
```

Save the `access_token` from the response.

### 2. Create a Synthetic Model

```bash
curl -X POST http://localhost:8000/api/synthetic/models \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{
    "name": "Test Fraud Detector",
    "config": {
      "model_id": 1,
      "features": {
        "transaction_amount": {
          "distribution": {
            "type": "normal",
            "mean": 250.0,
            "std": 100.0,
            "min": 10.0,
            "max": 10000.0
          }
        },
        "customer_age": {
          "distribution": {
            "type": "normal",
            "mean": 35,
            "std": 12,
            "min": 18,
            "max": 80
          }
        },
        "gender": {
          "distribution": {
            "type": "categorical",
            "categories": ["Male", "Female"],
            "weights": [0.5, 0.5]
          }
        }
      },
      "prediction": {
        "type": "logistic",
        "weights": {
          "transaction_amount": 0.00002,
          "customer_age": -0.05
        },
        "bias": 0.0,
        "noise_std": 0.1
      },
      "time_series": {
        "enabled": true,
        "components": [
          {
            "type": "trend",
            "function": "linear",
            "slope": 0.0001
          }
        ],
        "noise": {
          "type": "gaussian",
          "std": 0.05
        }
      },
      "drift": {
        "enabled": false,
        "schedule": []
      },
      "generation": {
        "rate_per_second": 10,
        "batch_size": 100
      }
    }
  }'
```

Note the `id` in the response (e.g., `synthetic_model_id: 1`).

### 3. Start Generation

```bash
curl -X POST http://localhost:8000/api/synthetic/models/1/start \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

Expected response:
```json
{
  "id": 1,
  "name": "Test Fraud Detector",
  "model_id": 1,
  "active": true,
  "status": "running",
  "total_predictions_generated": 0,
  "started_at": "2026-02-27T10:30:00Z",
  "stopped_at": null,
  "stats": {
    "running": true,
    "total_generated": 0,
    "model_id": 1,
    "rate_per_second": 10
  }
}
```

### 4. Check Status

```bash
curl http://localhost:8000/api/synthetic/models/1/status \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

You should see `total_generated` increasing over time.

### 5. Check Predictions in Database

```bash
curl http://localhost:8000/api/logs/prediction/1?limit=10 \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

You should see synthetic predictions being logged.

### 6. Check Drift Detection

After 100+ predictions are generated, drift metrics will be calculated automatically:

```bash
curl http://localhost:8000/api/drift/1 \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 7. Stop Generation

```bash
curl -X POST http://localhost:8000/api/synthetic/models/1/stop \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## Step 3: Test With Drift Injection

Create a model with gradual drift:

```json
{
  "name": "Drift Test Model",
  "config": {
    "model_id": 1,
    "features": { ... },
    "prediction": { ... },
    "drift": {
      "enabled": true,
      "schedule": [
        {
          "type": "gradual",
          "feature": "transaction_amount",
          "start_after_samples": 500,
          "shift_additive": 200.0,
          "duration_samples": 1000
        }
      ]
    },
    "generation": {
      "rate_per_second": 50,
      "batch_size": 100
    }
  }
}
```

Start generation and watch drift metrics increase over time!

## Troubleshooting

### Issue: "Model not found"
**Solution**: Make sure you have at least one model registered via `/api/models/`

### Issue: "Cannot create tables"
**Solution**: Run migration script:
```bash
python -m backend.scripts.migrate_realtime_tables
```

### Issue: "Event Bus failed to initialize"
**Solution**: This is optional for now. The system will work without it (Phase 3 feature).

### Issue: Generation rate is slower than expected
**Solution**: 
- Check database performance
- Reduce batch size
- Use PostgreSQL instead of SQLite for high volume

## Expected Performance

- **SQLite**: ~100-500 predictions/second
- **PostgreSQL**: ~1000-5000 predictions/second (with optimization)
- **Memory usage**: ~100-200MB per active synthetic model

## Monitoring Generation

Watch the server logs to see:
```
INFO: Generated 1000 predictions (rate: 10.2/s)
INFO: Generated 2000 predictions (rate: 10.1/s)
```

Check system health:
```bash
curl http://localhost:8000/system/health
```

## Next Steps

Once synthetic models are working:
1. Test with different distribution types
2. Experiment with time-series patterns
3. Try different drift injection strategies
4. Monitor how existing drift detection catches synthetic drift
5. Test high-volume generation (1000+ predictions/sec with PostgreSQL)

## API Documentation

Full API documentation available at:
```
http://localhost:8000/docs
```

Look for the "synthetic-models" tag to see all synthetic model endpoints.
