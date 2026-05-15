import requests
import json
import time
import random
import numpy as np
from datetime import datetime

# Optional: if you have scikit-learn installed, you could use a real model here.
# For this script, we'll simulate a "production" ML service sending REAL REST API requests
# to the DriftGuard backend instead of relying on the backend's internal simulator.

API_BASE_URL = "http://127.0.0.1:8000/api"

# We'll use the hardcoded demo credentials
DEMO_EMAIL = "demo@driftguardai.com"
DEMO_PASSWORD = "password123"

def authenticate():
    """Login and get JWT token"""
    print("1. Authenticating as Demo User...")
    response = requests.post(f"{API_BASE_URL}/auth/login", json={
        "email": DEMO_EMAIL,
        "password": DEMO_PASSWORD
    })
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print("   [OK] Authentication successful!")
        return token
    else:
        print(f"   [FAIL] Auth failed: {response.text}")
        return None

def register_model(token):
    """Register a new machine learning model to be monitored"""
    print("\n2. Registering 'Real-World Credit Predictor' model...")
    headers = {"Authorization": f"Bearer {token}"}
    
    payload = {
        "model_name": f"Credit-Risk-Production-{int(time.time())}",
        "version": "1.0.0",
        "description": "Production model predicting credit default risk. This model is receiving real API traffic.",
        "training_accuracy": 0.94,
        "fairness_baseline": 0.98,
        "deployment_status": "deployed",
        "schema_definition": {
            "features": [
                {"name": "income", "type": "float"},
                {"name": "age", "type": "int"},
                {"name": "credit_score", "type": "int"}
            ]
        }
    }
    
    response = requests.post(f"{API_BASE_URL}/models/", json=payload, headers=headers)
    
    if response.status_code in [200, 201]:
        model_id = response.json()["id"]
        print(f"   [OK] Model registered successfully! Model ID: {model_id}")
        return model_id
    else:
        print(f"   [FAIL] Registration failed (Status {response.status_code}): {response.text}")
        return None

def send_prediction_logs(token, model_id, num_logs, drift=False):
    """Send prediction logs to DriftGuard via API"""
    headers = {"Authorization": f"Bearer {token}"}
    
    status = "DRIFTED" if drift else "NORMAL"
    print(f"\n3. Sending {num_logs} {status} prediction logs...")
    
    success_count = 0
    for i in range(num_logs):
        # Generate data
        if drift:
            # Introduce data drift: Lower income, younger age, lower credit score
            income = max(20000, np.random.normal(35000, 10000))
            age = max(18, int(np.random.normal(24, 4)))
            credit_score = max(300, int(np.random.normal(550, 80)))
            # Higher chance of default (prediction = 1)
            prediction = 1 if random.random() > 0.3 else 0
        else:
            # Normal baseline data
            income = max(20000, np.random.normal(70000, 20000))
            age = max(18, int(np.random.normal(40, 12)))
            credit_score = max(300, int(np.random.normal(700, 100)))
            # Lower chance of default (prediction = 1)
            prediction = 1 if random.random() > 0.8 else 0
            
        payload = {
            "model_id": model_id,
            "input_features": {
                "income": round(income, 2),
                "age": age,
                "credit_score": credit_score
            },
            "prediction": prediction,
            # We don't always know actual_label immediately in production, but let's provide it here
            "actual_label": prediction if random.random() > 0.1 else (1 - prediction)
        }
        
        response = requests.post(f"{API_BASE_URL}/logs/prediction", json=payload, headers=headers)
        if response.status_code == 201:
            success_count += 1
            if (i+1) % 10 == 0:
                print(f"   ... Sent {i+1}/{num_logs} logs")
        else:
            print(f"   [FAIL] Failed to log prediction: {response.text}")
            
    print(f"   [OK] Successfully sent {success_count} {status} predictions!")

def evaluate_governance(token, model_id):
    """Trigger the governance engine to evaluate the model's risk"""
    print("\n4. Triggering AI Governance Evaluation...")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.post(f"{API_BASE_URL}/governance/models/{model_id}/evaluate/", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"   [OK] Governance evaluation complete!")
        print(f"      - Status: {data.get('status')}")
        print(f"      - AI Recommendation: {data.get('ai_recommendations')}")
        print(f"      - MRI Score: {data.get('metrics', {}).get('mri_score')}")
    else:
        print(f"   [FAIL] Governance evaluation failed: {response.text}")

if __name__ == "__main__":
    print("==================================================")
    print(" DRIFTGUARD AI: REAL-WORLD PRODUCTION INTEGRATION")
    print("==================================================")
    print("This script simulates a real backend API connecting ")
    print("to DriftGuard to log actual production data traffic.")
    print("==================================================\n")
    
    token = authenticate()
    if token:
        model_id = register_model(token)
        if model_id:
            # Send 30 normal baseline logs
            send_prediction_logs(token, model_id, 30, drift=False)
            
            # Wait a few seconds to let backend process
            print("   Waiting 3 seconds for processing...")
            time.sleep(3)
            
            # Send 50 DRIFTED logs (simulating market shift)
            send_prediction_logs(token, model_id, 50, drift=True)
            
            # Evaluate Governance
            print("   Waiting 3 seconds for drift calculations...")
            time.sleep(3)
            evaluate_governance(token, model_id)
            
            print("\n==================================================")
            print(" INTEGRATION TEST COMPLETE!")
            print(f" You can now view Model ID {model_id} in your Dashboard")
            print("==================================================")
