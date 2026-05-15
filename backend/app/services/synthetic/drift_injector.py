"""
Drift Injector for Synthetic Data

Injects various types of distribution drift into features:
- Gradual drift (slow shift over time)
- Sudden drift (abrupt change)
- Incremental drift (step-wise changes)
- Cyclic drift (recurring patterns)
- Feature-specific drift

Maintains state for controlled drift injection.
"""

import numpy as np
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


@dataclass
class DriftState:
    """State of drift injection"""
    active_drifts: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    # Format: {feature_name: {progress: 0.5, started_at: samples, ...}}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {"active_drifts": self.active_drifts}
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DriftState':
        """Restore from dictionary"""
        return cls(active_drifts=data.get("active_drifts", {}))


class BaseDriftInjector:
    """Base class for drift injection strategies"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.feature_name = config.get("feature")
        self.validate()
    
    def validate(self):
        """Validate configuration"""
        if "feature" not in self.config:
            raise ValueError("Drift config must specify 'feature'")
    
    def should_activate(self, current_sample: int) -> bool:
        """Check if drift should start at current sample"""
        start_after_samples = self.config.get("start_after_samples", 0)
        return current_sample >= start_after_samples
    
    def get_adjustment(
        self, 
        original_value: float,
        current_sample: int,
        drift_started_at: int,
        state: Dict[str, Any]
    ) -> float:
        """
        Calculate drift adjustment for a value
        
        Args:
            original_value: Original value before drift
            current_sample: Current sample number
            drift_started_at: Sample where drift started
            state: Drift-specific state dict
            
        Returns:
            Adjusted value
        """
        raise NotImplementedError
    
    def is_complete(self, state: Dict[str, Any]) -> bool:
        """Check if drift injection is complete"""
        return state.get("progress", 0.0) >= 1.0


class GradualDrift(BaseDriftInjector):
    """
    Gradual drift - linear shift from original to target
    
    Parameters:
    - feature: Feature name
    - target_mean: Target mean value (if shifting mean)
    - target_std: Target std dev (if shifting std)
    - shift_additive: Additive shift amount
    - shift_multiplicative: Multiplicative shift factor
    - duration_samples: Number of samples for transition
    - start_after_samples: When to start drift
    """
    
    def validate(self):
        super().validate()
        
        has_target = any(k in self.config for k in ["target_mean", "target_std", 
                                                      "shift_additive", "shift_multiplicative"])
        if not has_target:
            raise ValueError(
                "GradualDrift requires one of: target_mean, target_std, "
                "shift_additive, shift_multiplicative"
            )
        
        if "duration_samples" not in self.config:
            raise ValueError("GradualDrift requires 'duration_samples'")
    
    def get_adjustment(
        self,
        original_value: float,
        current_sample: int,
        drift_started_at: int,
        state: Dict[str, Any]
    ) -> float:
        duration = self.config["duration_samples"]
        samples_into_drift = current_sample - drift_started_at
        
        # Calculate progress (0 to 1)
        progress = min(1.0, samples_into_drift / duration)
        state["progress"] = progress
        
        adjusted_value = original_value
        
        # Apply additive shift
        if "shift_additive" in self.config:
            shift = self.config["shift_additive"]
            adjusted_value += progress * shift
        
        # Apply multiplicative shift
        if "shift_multiplicative" in self.config:
            factor = self.config["shift_multiplicative"]
            # Interpolate from 1.0 to factor
            current_factor = 1.0 + progress * (factor - 1.0)
            adjusted_value *= current_factor
        
        return adjusted_value


class SuddenDrift(BaseDriftInjector):
    """
    Sudden drift - abrupt change at specific point
    
    Parameters:
    - feature: Feature name
    - shift_additive: Additive shift amount
    - shift_multiplicative: Multiplicative shift factor
    - start_after_samples: When to apply drift
    """
    
    def validate(self):
        super().validate()
        
        has_shift = any(k in self.config for k in ["shift_additive", "shift_multiplicative"])
        if not has_shift:
            raise ValueError("SuddenDrift requires shift_additive or shift_multiplicative")
    
    def get_adjustment(
        self,
        original_value: float,
        current_sample: int,
        drift_started_at: int,
        state: Dict[str, Any]
    ) -> float:
        # Drift is instant
        state["progress"] = 1.0
        
        adjusted_value = original_value
        
        if "shift_additive" in self.config:
            adjusted_value += self.config["shift_additive"]
        
        if "shift_multiplicative" in self.config:
            adjusted_value *= self.config["shift_multiplicative"]
        
        return adjusted_value


class IncrementalDrift(BaseDriftInjector):
    """
    Incremental drift - step-wise changes at intervals
    
    Parameters:
    - feature: Feature name
    - shift_per_step: Shift amount per step
    - step_interval_samples: Samples between steps
    - num_steps: Total number of steps
    - start_after_samples: When to start
    """
    
    def validate(self):
        super().validate()
        
        required = ["shift_per_step", "step_interval_samples", "num_steps"]
        for param in required:
            if param not in self.config:
                raise ValueError(f"IncrementalDrift requires '{param}'")
    
    def get_adjustment(
        self,
        original_value: float,
        current_sample: int,
        drift_started_at: int,
        state: Dict[str, Any]
    ) -> float:
        samples_into_drift = current_sample - drift_started_at
        step_interval = self.config["step_interval_samples"]
        num_steps = self.config["num_steps"]
        
        # Calculate current step
        current_step = min(num_steps, samples_into_drift // step_interval)
        state["progress"] = current_step / num_steps
        state["current_step"] = current_step
        
        # Apply cumulative shift
        shift_per_step = self.config["shift_per_step"]
        total_shift = shift_per_step * current_step
        
        return original_value + total_shift


class CyclicDrift(BaseDriftInjector):
    """
    Cyclic drift - periodic drift pattern
    
    Parameters:
    - feature: Feature name
    - amplitude: Amplitude of drift oscillation
    - period_samples: Period of cycle
    - start_after_samples: When to start
    """
    
    def validate(self):
        super().validate()
        
        required = ["amplitude", "period_samples"]
        for param in required:
            if param not in self.config:
                raise ValueError(f"CyclicDrift requires '{param}'")
    
    def get_adjustment(
        self,
        original_value: float,
        current_sample: int,
        drift_started_at: int,
        state: Dict[str, Any]
    ) -> float:
        samples_into_drift = current_sample - drift_started_at
        amplitude = self.config["amplitude"]
        period = self.config["period_samples"]
        
        # Sinusoidal drift
        drift_value = amplitude * np.sin(2 * np.pi * samples_into_drift / period)
        
        # Cyclic drift never completes
        state["progress"] = 0.5  # Always active
        
        return original_value + drift_value
    
    def is_complete(self, state: Dict[str, Any]) -> bool:
        """Cyclic drift never completes"""
        return False


class DriftInjector:
    """
    Main drift injection manager
    
    Manages multiple drift injections across features.
    Maintains state and coordinates drift schedules.
    """
    
    DRIFT_TYPES = {
        "gradual": GradualDrift,
        "sudden": SuddenDrift,
        "incremental": IncrementalDrift,
        "cyclic": CyclicDrift,
    }
    
    def __init__(
        self, 
        drift_configs: List[Dict[str, Any]],
        state: Optional[DriftState] = None
    ):
        """
        Initialize drift injector
        
        Args:
            drift_configs: List of drift configuration dicts
            state: Optional existing state for continuity
        """
        self.drift_configs = drift_configs
        self.state = state or DriftState()
        
        # Parse and create drift injectors
        self.drift_injectors: List[BaseDriftInjector] = []
        
        for config in drift_configs:
            drift_type = config.get("type", "gradual")
            if drift_type in self.DRIFT_TYPES:
                injector = self.DRIFT_TYPES[drift_type](config)
                self.drift_injectors.append(injector)
            else:
                logger.warning(f"Unknown drift type: {drift_type}")
        
        logger.info(f"DriftInjector initialized with {len(self.drift_injectors)} drifts")
    
    def inject(
        self, 
        features: Dict[str, float],
        current_sample: int
    ) -> Dict[str, float]:
        """
        Inject drift into feature values
        
        Args:
            features: Dict of feature_name -> value
            current_sample: Current sample number (global)
            
        Returns:
            Dict of feature_name -> adjusted_value
        """
        adjusted_features = features.copy()
        
        for injector in self.drift_injectors:
            feature_name = injector.feature_name
            
            if feature_name not in features:
                continue
            
            # Check if this drift should be active
            if feature_name not in self.state.active_drifts:
                if injector.should_activate(current_sample):
                    # Activate drift
                    self.state.active_drifts[feature_name] = {
                        "started_at": current_sample,
                        "progress": 0.0,
                        "type": injector.config.get("type", "gradual")
                    }
                    logger.info(
                        f"Drift activated for feature '{feature_name}' "
                        f"at sample {current_sample}"
                    )
                else:
                    continue
            
            # Get drift state
            drift_state = self.state.active_drifts[feature_name]
            
            # Check if drift is complete
            if injector.is_complete(drift_state):
                continue
            
            # Apply drift
            original_value = adjusted_features[feature_name]
            adjusted_value = injector.get_adjustment(
                original_value,
                current_sample,
                drift_state["started_at"],
                drift_state
            )
            
            adjusted_features[feature_name] = adjusted_value
        
        return adjusted_features
    
    def inject_batch(
        self,
        features_batch: Dict[str, np.ndarray],
        start_sample: int
    ) -> Dict[str, np.ndarray]:
        """
        Inject drift into a batch of features
        
        Args:
            features_batch: Dict of feature_name -> array of values
            start_sample: Starting sample number for this batch
            
        Returns:
            Dict of feature_name -> adjusted array
        """
        # Get batch size
        batch_size = len(next(iter(features_batch.values())))
        
        adjusted_batch = {k: v.copy() for k, v in features_batch.items()}
        
        # Apply drift to each sample in batch
        for i in range(batch_size):
            current_sample = start_sample + i
            
            # Extract single sample
            sample = {k: v[i] for k, v in features_batch.items()}
            
            # Inject drift
            adjusted_sample = self.inject(sample, current_sample)
            
            # Update batch
            for k, v in adjusted_sample.items():
                adjusted_batch[k][i] = v
        
        return adjusted_batch
    
    def get_state(self) -> DriftState:
        """Get current drift state"""
        return self.state
    
    def reset(self):
        """Reset all drift state"""
        self.state = DriftState()
        logger.info("DriftInjector state reset")
    
    def get_active_drifts(self) -> List[str]:
        """Get list of features with active drift"""
        return list(self.state.active_drifts.keys())
    
    def get_drift_progress(self, feature_name: str) -> Optional[float]:
        """Get drift progress for a feature (0.0 to 1.0)"""
        if feature_name in self.state.active_drifts:
            return self.state.active_drifts[feature_name].get("progress", 0.0)
        return None
