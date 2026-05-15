"""
Synthetic Model Engine - Main Orchestrator

Coordinates all components to generate realistic synthetic predictions:
- Distribution generators for features
- Time-series patterns
- Drift injection
- Prediction calculation
- Rate limiting and batching

This engine calls the existing prediction logging API internally.
"""

import asyncio
import logging
import requests
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import numpy as np

from app.core.config import settings
from app.models.synthetic_model import SyntheticModel
from app.models.model_registry import ModelRegistry
from app.services.synthetic.distribution_generators import DistributionFactory, BaseDistribution
from app.services.synthetic.time_series_generator import TimeSeriesGenerator, TimeSeriesState
from app.services.synthetic.drift_injector import DriftInjector, DriftState

logger = logging.getLogger(__name__)


class SyntheticModelEngine:
    """
    Main Synthetic Model Engine
    
    Generates synthetic predictions based on configuration.
    Maintains state for continuity.
    """
    
    def __init__(
        self,
        synthetic_model_id: int,
        config: Dict[str, Any],
        db: Session
    ):
        """
        Initialize synthetic model engine
        
        Args:
            synthetic_model_id: ID of SyntheticModel record
            config: Complete configuration dict
            db: Database session
        """
        self.synthetic_model_id = synthetic_model_id
        self.config = config
        self.db = db
        
        # Get model_id from config
        self.model_id = config.get("model_id")
        if not self.model_id:
            raise ValueError("Config must include 'model_id'")
        
        # Verify model exists
        self.model = db.query(ModelRegistry).filter(
            ModelRegistry.id == self.model_id
        ).first()
        if not self.model:
            raise ValueError(f"Model {self.model_id} not found")
        
        # Generation parameters
        gen_config = config.get("generation", {})
        self.rate_per_second = gen_config.get("rate_per_second", 10)
        self.batch_size = gen_config.get("batch_size", 100)
        
        # Validate rate limits
        if self.rate_per_second > settings.SYNTHETIC_MAX_RATE_PER_SECOND:
            raise ValueError(
                f"rate_per_second ({self.rate_per_second}) exceeds maximum "
                f"({settings.SYNTHETIC_MAX_RATE_PER_SECOND})"
            )
        
        # Initialize components
        self._initialize_feature_generators()
        self._initialize_prediction_function()
        self._initialize_time_series()
        self._initialize_drift_injector()
        
        # State
        self.running = False
        self.total_generated = 0
        self.start_time = None
        self.generation_task = None
        
        logger.info(
            f"SyntheticModelEngine initialized for model {self.model_id}: "
            f"rate={self.rate_per_second}/s, batch={self.batch_size}"
        )
    
    def _initialize_feature_generators(self):
        """Initialize distribution generators for each feature"""
        features_config = self.config.get("features", {})
        self.feature_generators: Dict[str, BaseDistribution] = {}
        
        for feature_name, feature_config in features_config.items():
            try:
                dist_config = feature_config.get("distribution", {})
                generator = DistributionFactory.create_from_config(dist_config)
                self.feature_generators[feature_name] = generator
                logger.debug(f"Initialized generator for feature: {feature_name}")
            except Exception as e:
                logger.error(f"Failed to initialize generator for {feature_name}: {e}")
                raise
        
        if not self.feature_generators:
            raise ValueError("No valid feature generators configured")
    
    def _initialize_prediction_function(self):
        """Initialize prediction calculation function"""
        pred_config = self.config.get("prediction", {})
        self.prediction_type = pred_config.get("type", "logistic")
        
        if self.prediction_type == "logistic":
            # Logistic function: sigmoid(weights @ features + bias + noise)
            self.weights = pred_config.get("weights", {})
            self.bias = pred_config.get("bias", 0.0)
            self.noise_std = pred_config.get("noise_std", 0.1)
        elif self.prediction_type == "linear":
            self.weights = pred_config.get("weights", {})
            self.bias = pred_config.get("bias", 0.0)
            self.noise_std = pred_config.get("noise_std", 0.1)
        else:
            logger.warning(f"Unknown prediction type: {self.prediction_type}, using logistic")
            self.prediction_type = "logistic"
            self.weights = {}
            self.bias = 0.0
            self.noise_std = 0.1
    
    def _initialize_time_series(self):
        """Initialize time-series generator"""
        ts_config = self.config.get("time_series", {})
        
        # Try to restore state from database
        synthetic_model = self.db.query(SyntheticModel).filter(
            SyntheticModel.id == self.synthetic_model_id
        ).first()
        
        ts_state = None
        if synthetic_model and synthetic_model.state:
            state_data = synthetic_model.state
            if "time_series" in state_data:
                ts_state = TimeSeriesState.from_dict(state_data["time_series"])
        
        self.time_series_gen = TimeSeriesGenerator(ts_config, ts_state)
    
    def _initialize_drift_injector(self):
        """Initialize drift injector"""
        drift_config = self.config.get("drift", {})
        
        if not drift_config.get("enabled", False):
            self.drift_injector = None
            logger.info("Drift injection disabled")
            return
        
        # Try to restore state
        synthetic_model = self.db.query(SyntheticModel).filter(
            SyntheticModel.id == self.synthetic_model_id
        ).first()
        
        drift_state = None
        if synthetic_model and synthetic_model.state:
            state_data = synthetic_model.state
            if "drift" in state_data:
                drift_state = DriftState.from_dict(state_data["drift"])
        
        drift_schedule = drift_config.get("schedule", [])
        self.drift_injector = DriftInjector(drift_schedule, drift_state)
        logger.info(f"Drift injection enabled with {len(drift_schedule)} drifts")
    
    def generate_features(self, size: int) -> Dict[str, np.ndarray]:
        """
        Generate feature values
        
        Args:
            size: Number of samples to generate
            
        Returns:
            Dict of feature_name -> array of values
        """
        features = {}
        
        for feature_name, generator in self.feature_generators.items():
            values = generator.generate(size)
            features[feature_name] = values
        
        return features
    
    def calculate_predictions(
        self,
        features: Dict[str, np.ndarray]
    ) -> np.ndarray:
        """
        Calculate predictions from features
        
        Args:
            features: Dict of feature_name -> array
            
        Returns:
            Array of predictions
        """
        batch_size = len(next(iter(features.values())))
        
        # Calculate weighted sum
        weighted_sum = np.zeros(batch_size) + self.bias
        
        for feature_name, weight in self.weights.items():
            if feature_name in features:
                weighted_sum += weight * features[feature_name]
        
        # Add noise
        if self.noise_std > 0:
            noise = np.random.normal(0, self.noise_std, batch_size)
            weighted_sum += noise
        
        # Apply activation function
        if self.prediction_type == "logistic":
            # Sigmoid
            predictions = 1.0 / (1.0 + np.exp(-weighted_sum))
        else:  # linear
            predictions = weighted_sum
            # Clip to [0, 1] for probability
            predictions = np.clip(predictions, 0.0, 1.0)
        
        return predictions
    
    def generate_batch(self) -> List[Dict[str, Any]]:
        """
        Generate a batch of predictions
        
        Returns:
            List of prediction dicts ready for logging
        """
        # Generate base features
        features = self.generate_features(self.batch_size)
        
        # Apply time-series if enabled
        if self.time_series_gen and self.time_series_gen.enabled:
            # Time-series returns adjustments, apply to features
            for feature_name in features.keys():
                ts_adjustments = self.time_series_gen.generate(
                    self.batch_size,
                    features[feature_name]
                )
                features[feature_name] = ts_adjustments
        
        # Apply drift if enabled
        if self.drift_injector:
            features = self.drift_injector.inject_batch(
                features,
                self.total_generated
            )
        
        # Calculate predictions
        predictions = self.calculate_predictions(features)
        
        # Format for API
        batch = []
        for i in range(self.batch_size):
            sample = {
                "model_id": self.model_id,
                "input_features": {
                    k: float(v[i]) for k, v in features.items()
                },
                "prediction": float(predictions[i]),
                "timestamp": datetime.utcnow().isoformat()
            }
            batch.append(sample)
        
        return batch
    
    async def log_predictions_batch(self, predictions: List[Dict[str, Any]]):
        """
        Log predictions via existing API
        
        Args:
            predictions: List of prediction dicts
        """
        # In production, this should use async HTTP client (aiohttp)
        # For now, using synchronous requests in executor
        
        loop = asyncio.get_event_loop()
        
        for pred in predictions:
            try:
                # Run in executor to avoid blocking
                await loop.run_in_executor(
                    None,
                    self._log_prediction_sync,
                    pred
                )
                self.total_generated += 1
            except Exception as e:
                logger.error(f"Failed to log prediction: {e}", exc_info=True)
    
    def _log_prediction_sync(self, prediction: Dict[str, Any]):
        """Synchronous prediction logging"""
        # This calls the internal prediction logging
        # In real implementation, this would be a direct DB call or internal API
        from app.schemas.prediction_log import PredictionLogCreate
        from app.models.prediction_log import PredictionLog
        from app.services import drift_service, risk_service
        
        try:
            # Create prediction log
            log_entry = PredictionLog(
                model_id=prediction["model_id"],
                input_features=prediction["input_features"],
                prediction=prediction["prediction"],
                timestamp=datetime.fromisoformat(prediction["timestamp"])
            )
            
            self.db.add(log_entry)
            self.db.commit()
            self.db.refresh(log_entry)
            
            # Trigger drift/risk calculation periodically (every 100 predictions)
            if self.total_generated % 100 == 0:
                try:
                    drift_service.calculate_drift_for_model(self.db, prediction["model_id"])
                    risk_service.create_risk_history_entry(self.db, prediction["model_id"])
                except Exception as e:
                    logger.error(f"Error in drift/risk calculation: {e}")
            
        except Exception as e:
            self.db.rollback()
            raise
    
    async def run(self):
        """
        Run continuous generation loop
        
        Generates predictions at specified rate until stopped.
        """
        self.running = True
        self.start_time = datetime.utcnow()
        
        logger.info(
            f"Starting synthetic generation for model {self.model_id} "
            f"at {self.rate_per_second} predictions/second"
        )
        
        # Calculate sleep time between batches
        sleep_time = self.batch_size / self.rate_per_second
        
        try:
            while self.running:
                batch_start = datetime.utcnow()
                
                # Generate batch
                predictions = self.generate_batch()
                
                # Log predictions
                await self.log_predictions_batch(predictions)
                
                # Update state in database periodically
                if self.total_generated % 1000 == 0:
                    self._save_state()
                
                # Sleep to maintain rate
                elapsed = (datetime.utcnow() - batch_start).total_seconds()
                sleep_duration = max(0, sleep_time - elapsed)
                
                if sleep_duration > 0:
                    await asyncio.sleep(sleep_duration)
                
                # Log progress periodically
                if self.total_generated % 1000 == 0:
                    elapsed_total = (datetime.utcnow() - self.start_time).total_seconds()
                    actual_rate = self.total_generated / elapsed_total if elapsed_total > 0 else 0
                    logger.info(
                        f"Generated {self.total_generated} predictions "
                        f"(rate: {actual_rate:.1f}/s)"
                    )
        
        except asyncio.CancelledError:
            logger.info("Generation cancelled")
        except Exception as e:
            logger.error(f"Error in generation loop: {e}", exc_info=True)
            raise
        finally:
            self.running = False
            self._save_state()
            logger.info(f"Stopped generation. Total generated: {self.total_generated}")
    
    async def start(self):
        """Start generation in background task"""
        if self.running:
            logger.warning("Already running")
            return
        
        self.generation_task = asyncio.create_task(self.run())
        
        # Update database status
        synthetic_model = self.db.query(SyntheticModel).filter(
            SyntheticModel.id == self.synthetic_model_id
        ).first()
        
        if synthetic_model:
            synthetic_model.status = "running"
            synthetic_model.active = True
            synthetic_model.started_at = datetime.utcnow()
            self.db.commit()
    
    async def stop(self):
        """Stop generation"""
        if not self.running:
            logger.warning("Not running")
            return
        
        self.running = False
        
        if self.generation_task:
            self.generation_task.cancel()
            try:
                await self.generation_task
            except asyncio.CancelledError:
                pass
        
        # Update database status
        synthetic_model = self.db.query(SyntheticModel).filter(
            SyntheticModel.id == self.synthetic_model_id
        ).first()
        
        if synthetic_model:
            synthetic_model.status = "stopped"
            synthetic_model.active = False
            synthetic_model.stopped_at = datetime.utcnow()
            synthetic_model.total_predictions_generated = self.total_generated
            self.db.commit()
        
        logger.info("Generation stopped")
    
    def _save_state(self):
        """Save current state to database"""
        try:
            synthetic_model = self.db.query(SyntheticModel).filter(
                SyntheticModel.id == self.synthetic_model_id
            ).first()
            
            if not synthetic_model:
                return
            
            # Collect state from all components
            state = {}
            
            if self.time_series_gen and self.time_series_gen.state:
                state["time_series"] = self.time_series_gen.state.to_dict()
            
            if self.drift_injector:
                state["drift"] = self.drift_injector.get_state().to_dict()
            
            synthetic_model.state = state
            synthetic_model.total_predictions_generated = self.total_generated
            
            self.db.commit()
            
        except Exception as e:
            logger.error(f"Failed to save state: {e}", exc_info=True)
            self.db.rollback()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get generation statistics"""
        stats = {
            "running": self.running,
            "total_generated": self.total_generated,
            "model_id": self.model_id,
            "rate_per_second": self.rate_per_second,
        }
        
        if self.start_time and self.running:
            elapsed = (datetime.utcnow() - self.start_time).total_seconds()
            stats["elapsed_seconds"] = elapsed
            stats["actual_rate"] = self.total_generated / elapsed if elapsed > 0 else 0
        
        if self.drift_injector:
            stats["active_drifts"] = self.drift_injector.get_active_drifts()
        
        return stats
