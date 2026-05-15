"""
Production Model Integration Service

This service provides a simple Python SDK for integrating external production models
with DriftGuardAI monitoring system.

Separate from synthetic/simulator models - this is for REAL production models.
"""

import requests
import threading
import queue
import time
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class DriftGuardConfig:
    """Configuration for DriftGuard connection"""
    base_url: str = "http://localhost:5000"
    model_id: int = None
    jwt_token: str = None
    timeout: int = 3
    async_logging: bool = True
    batch_size: int = 50
    batch_timeout: int = 10


class DriftGuardClient:
    """
    Production Model Integration Client
    
    Usage:
        client = DriftGuardClient(config)
        client.log_prediction(features, prediction)
        client.start()  # For async mode
        client.stop()   # Cleanup
    """
    
    def __init__(self, config: DriftGuardConfig):
        self.config = config
        self.log_queue = queue.Queue(maxsize=10000) if config.async_logging else None
        self.batch_buffer: List[Dict] = []
        self.last_batch_time = time.time()
        self.running = False
        self.worker_thread = None
        
        # Statistics
        self.stats = {
            "total_logged": 0,
            "successful": 0,
            "failed": 0,
            "queued": 0
        }
    
    def start(self):
        """Start async logging thread"""
        if self.config.async_logging and not self.running:
            self.running = True
            self.worker_thread = threading.Thread(
                target=self._background_worker,
                daemon=True,
                name="DriftGuard-Logger"
            )
            self.worker_thread.start()
            logger.info("✓ DriftGuard async logging started")
    
    def stop(self):
        """Stop async logging and flush remaining logs"""
        if self.running:
            self.running = False
            
            # Flush remaining logs
            if self.batch_buffer:
                self._flush_batch()
            
            # Wait for thread to finish
            if self.worker_thread:
                self.worker_thread.join(timeout=5)
            
            logger.info("✓ DriftGuard logging stopped")
    
    def log_prediction(
        self,
        input_features: Dict[str, Any],
        prediction: float,
        actual_label: Optional[float] = None,
        metadata: Optional[Dict] = None
    ) -> bool:
        """
        Log a prediction to DriftGuardAI
        
        Args:
            input_features: Dictionary of feature names and values
            prediction: Model prediction (float)
            actual_label: Ground truth (if available)
            metadata: Additional context
            
        Returns:
            True if logged successfully (or queued for async)
        """
        if not self.config.model_id:
            logger.warning("⚠ Model ID not configured, skipping log")
            return False
        
        payload = {
            "model_id": self.config.model_id,
            "input_features": input_features,
            "prediction": float(prediction),
            "actual_label": float(actual_label) if actual_label is not None else None,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        if metadata:
            payload["metadata"] = metadata
        
        # Async mode: queue the log
        if self.config.async_logging:
            try:
                self.log_queue.put(payload, block=False)
                self.stats["queued"] += 1
                return True
            except queue.Full:
                logger.warning("⚠ DriftGuard queue full, dropping log")
                self.stats["failed"] += 1
                return False
        
        # Sync mode: send immediately
        return self._send_log(payload)
    
    def _send_log(self, payload: Dict) -> bool:
        """Send single log to DriftGuard API"""
        try:
            response = requests.post(
                f"{self.config.base_url}/logs/prediction",
                json=payload,
                headers=self._get_headers(),
                timeout=self.config.timeout
            )
            
            if response.status_code == 201:
                self.stats["successful"] += 1
                self.stats["total_logged"] += 1
                logger.debug(f"✓ Logged prediction: {payload['prediction']:.4f}")
                return True
            else:
                logger.warning(f"✗ DriftGuard error: {response.status_code}")
                self.stats["failed"] += 1
                return False
                
        except requests.exceptions.Timeout:
            logger.debug("⚠ DriftGuard timeout (non-critical)")
            self.stats["failed"] += 1
            return False
        except Exception as e:
            logger.debug(f"⚠ DriftGuard error: {e}")
            self.stats["failed"] += 1
            return False
    
    def _send_batch(self, batch: List[Dict]) -> bool:
        """Send batch of logs to DriftGuard API"""
        if not batch:
            return True
        
        try:
            # Send logs individually for now (batch endpoint can be added later)
            success_count = 0
            for payload in batch:
                if self._send_log(payload):
                    success_count += 1
            
            logger.info(f"✓ Batch logged: {success_count}/{len(batch)} successful")
            return success_count > 0
            
        except Exception as e:
            logger.error(f"✗ Batch logging failed: {e}")
            return False
    
    def _flush_batch(self):
        """Flush buffered logs"""
        if self.batch_buffer:
            self._send_batch(self.batch_buffer)
            self.batch_buffer = []
            self.last_batch_time = time.time()
    
    def _background_worker(self):
        """Background thread for async logging"""
        logger.info("DriftGuard background worker started")
        
        while self.running:
            try:
                # Get log from queue with timeout
                try:
                    payload = self.log_queue.get(timeout=1)
                    self.batch_buffer.append(payload)
                    self.stats["queued"] -= 1
                except queue.Empty:
                    pass
                
                # Flush if batch is full or timeout reached
                should_flush = (
                    len(self.batch_buffer) >= self.config.batch_size or
                    (self.batch_buffer and 
                     time.time() - self.last_batch_time > self.config.batch_timeout)
                )
                
                if should_flush:
                    self._flush_batch()
                    
            except Exception as e:
                logger.error(f"Error in background worker: {e}")
                time.sleep(1)
        
        # Final flush on shutdown
        if self.batch_buffer:
            self._flush_batch()
        
        logger.info("DriftGuard background worker stopped")
    
    def _get_headers(self) -> Dict[str, str]:
        """Get HTTP headers with authentication"""
        headers = {"Content-Type": "application/json"}
        if self.config.jwt_token:
            headers["Authorization"] = f"Bearer {self.config.jwt_token}"
        return headers
    
    def get_stats(self) -> Dict[str, int]:
        """Get logging statistics"""
        return {
            **self.stats,
            "queue_size": self.log_queue.qsize() if self.log_queue else 0,
            "batch_buffer_size": len(self.batch_buffer)
        }
    
    def get_model_status(self) -> Optional[Dict]:
        """Get current model status from DriftGuard"""
        try:
            response = requests.get(
                f"{self.config.base_url}/models/{self.config.model_id}",
                headers=self._get_headers(),
                timeout=self.config.timeout
            )
            
            if response.status_code == 200:
                return response.json()
            return None
            
        except Exception as e:
            logger.error(f"Failed to get model status: {e}")
            return None
    
    def get_risk_score(self) -> Optional[float]:
        """Get latest risk score for the model"""
        try:
            response = requests.get(
                f"{self.config.base_url}/models/{self.config.model_id}/risk/latest",
                headers=self._get_headers(),
                timeout=self.config.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("risk_score")
            return None
            
        except Exception as e:
            logger.error(f"Failed to get risk score: {e}")
            return None
    
    def evaluate_governance(self) -> Optional[Dict]:
        """Evaluate model against governance policies"""
        try:
            response = requests.post(
                f"{self.config.base_url}/governance/models/{self.config.model_id}/evaluate",
                headers=self._get_headers(),
                timeout=self.config.timeout
            )
            
            if response.status_code == 200:
                return response.json()
            return None
            
        except Exception as e:
            logger.error(f"Failed to evaluate governance: {e}")
            return None


class DriftGuardHelper:
    """
    Helper class with utility functions for model integration
    """
    
    @staticmethod
    def login(base_url: str, email: str, password: str) -> Optional[str]:
        """
        Login to DriftGuardAI and get JWT token
        
        Returns:
            JWT token string or None if login failed
        """
        try:
            response = requests.post(
                f"{base_url}/auth/login",
                data={
                    "username": email,
                    "password": password
                },
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                token = data.get("access_token")
                logger.info(f"✓ Logged in as {email}")
                return token
            else:
                logger.error(f"✗ Login failed: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"✗ Login error: {e}")
            return None
    
    @staticmethod
    def register_model(
        base_url: str,
        token: str,
        name: str,
        version: str,
        description: str,
        owner: str,
        schema_definition: Dict
    ) -> Optional[int]:
        """
        Register a new model in DriftGuardAI
        
        Returns:
            Model ID or None if registration failed
        """
        try:
            response = requests.post(
                f"{base_url}/models",
                json={
                    "name": name,
                    "version": version,
                    "description": description,
                    "owner": owner,
                    "schema_definition": schema_definition
                },
                headers={"Authorization": f"Bearer {token}"},
                timeout=5
            )
            
            if response.status_code == 201:
                data = response.json()
                model_id = data.get("id")
                logger.info(f"✓ Model registered: ID={model_id}, name={name}")
                return model_id
            else:
                logger.error(f"✗ Model registration failed: {response.status_code}")
                logger.error(f"Response: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"✗ Model registration error: {e}")
            return None
