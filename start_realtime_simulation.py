import requests
import time

API_BASE_URL = "http://127.0.0.1:8000/api"
DEMO_EMAIL = "demo@driftguardai.com"
DEMO_PASSWORD = "password123"

def start_simulation():
    print("1. Authenticating...")
    auth_resp = requests.post(f"{API_BASE_URL}/auth/login", json={"email": DEMO_EMAIL, "password": DEMO_PASSWORD})
    if auth_resp.status_code != 200:
        print("Auth failed!")
        return
    token = auth_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    print("\n2. Getting first available model...")
    models_resp = requests.get(f"{API_BASE_URL}/models/", headers=headers)
    models_data = models_resp.json()
    if not models_data.get("items"):
        print("No models found!")
        return
    model_id = models_data["items"][0]["id"]
    print(f"Targeting Model ID: {model_id}")

    print("\n3. Creating Synthetic Model Config...")
    config_payload = {
        "name": "Live Realtime Simulator",
        "config": {
            "model_id": model_id,
            "features": {
                "income": {
                    "distribution": {
                        "type": "normal",
                        "mean": 50000,
                        "std": 15000,
                        "min": 1000,
                        "max": 200000
                    }
                },
                "age": {
                    "distribution": {
                        "type": "normal",
                        "mean": 35,
                        "std": 10,
                        "min": 18,
                        "max": 80
                    }
                },
                "credit_score": {
                    "distribution": {
                        "type": "normal",
                        "mean": 650,
                        "std": 80,
                        "min": 300,
                        "max": 850
                    }
                }
            },
            "prediction": {
                "type": "logistic",
                "weights": {
                    "income": -0.00001,
                    "age": -0.02,
                    "credit_score": -0.01
                },
                "bias": 10.0,
                "noise_std": 0.1
            },
            "time_series": {
                "enabled": True,
                "components": [
                    {
                        "type": "trend",
                        "function": "linear",
                        "slope": 0.0001
                    }
                ],
                "noise": {"type": "gaussian", "std": 0.05},
                "autocorrelation": 0.0
            },
            "drift": {
                "enabled": True,
                "schedule": [
                    {
                        "type": "gradual",
                        "feature": "income",
                        "start_after_samples": 100,
                        "shift_additive": -15000.0,
                        "duration_samples": 500
                    }
                ]
            },
            "generation": {
                "rate_per_second": 5,
                "batch_size": 10
            }
        }
    }
    create_resp = requests.post(f"{API_BASE_URL}/synthetic/models", json=config_payload, headers=headers)
    if create_resp.status_code != 201:
        print(f"Create failed: {create_resp.text}")
        return
    synthetic_model_id = create_resp.json()["id"]
    print(f"Created Synthetic Model ID: {synthetic_model_id}")

    print("\n4. Starting Real-Time Simulation Engine...")
    start_resp = requests.post(f"{API_BASE_URL}/synthetic/models/{synthetic_model_id}/start", headers=headers)
    if start_resp.status_code == 200:
        print("✅ SUCCESS! Real-time simulation is now RUNNING in the background.")
        print("✅ Data is being actively pushed to the WebSocket and Database.")
        print("✅ Go view the Command Center in your UI!")
    else:
        print(f"Failed to start: {start_resp.text}")

if __name__ == "__main__":
    start_simulation()
