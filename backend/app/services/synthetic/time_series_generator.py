"""
Time-Series Generator for Synthetic Data

Generates time-series patterns including:
- Trends (linear, exponential, logarithmic)
- Seasonality (daily, weekly, monthly)
- Noise injection
- Autocorrelation

Maintains state for continuity across batches.
"""

import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, field
import math
import logging

logger = logging.getLogger(__name__)


@dataclass
class TimeSeriesState:
    """State maintained across time-series generation"""
    current_timestamp: datetime
    samples_generated: int = 0
    last_values: Dict[str, float] = field(default_factory=dict)
    seasonal_phase: Dict[str, float] = field(default_factory=dict)  # Track phase for each seasonality
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "current_timestamp": self.current_timestamp.isoformat(),
            "samples_generated": self.samples_generated,
            "last_values": self.last_values,
            "seasonal_phase": self.seasonal_phase
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TimeSeriesState':
        """Restore from dictionary"""
        return cls(
            current_timestamp=datetime.fromisoformat(data["current_timestamp"]),
            samples_generated=data["samples_generated"],
            last_values=data.get("last_values", {}),
            seasonal_phase=data.get("seasonal_phase", {})
        )


class TrendComponent:
    """Base class for trend components"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.validate()
    
    def validate(self):
        """Validate configuration"""
        pass
    
    def get_value(self, t: float) -> float:
        """Get trend value at time t (in samples)"""
        raise NotImplementedError


class LinearTrend(TrendComponent):
    """
    Linear trend: y = intercept + slope * t
    
    Parameters:
    - slope: Rate of change
    - intercept: Starting value (default: 0)
    """
    
    def validate(self):
        if "slope" not in self.config:
            raise ValueError("LinearTrend requires 'slope' parameter")
    
    def get_value(self, t: float) -> float:
        slope = self.config["slope"]
        intercept = self.config.get("intercept", 0.0)
        return intercept + slope * t


class ExponentialTrend(TrendComponent):
    """
    Exponential trend: y = initial * exp(rate * t)
    
    Parameters:
    - rate: Growth/decay rate
    - initial: Initial value (default: 1.0)
    """
    
    def validate(self):
        if "rate" not in self.config:
            raise ValueError("ExponentialTrend requires 'rate' parameter")
    
    def get_value(self, t: float) -> float:
        rate = self.config["rate"]
        initial = self.config.get("initial", 1.0)
        return initial * np.exp(rate * t)


class LogarithmicTrend(TrendComponent):
    """
    Logarithmic trend: y = scale * log(t + offset)
    
    Parameters:
    - scale: Scaling factor
    - offset: Offset to avoid log(0) (default: 1.0)
    """
    
    def validate(self):
        if "scale" not in self.config:
            raise ValueError("LogarithmicTrend requires 'scale' parameter")
    
    def get_value(self, t: float) -> float:
        scale = self.config["scale"]
        offset = self.config.get("offset", 1.0)
        return scale * np.log(t + offset)


class PolynomialTrend(TrendComponent):
    """
    Polynomial trend: y = c0 + c1*t + c2*t^2 + ...
    
    Parameters:
    - coefficients: List of polynomial coefficients [c0, c1, c2, ...]
    """
    
    def validate(self):
        if "coefficients" not in self.config:
            raise ValueError("PolynomialTrend requires 'coefficients' parameter")
        if not isinstance(self.config["coefficients"], list):
            raise ValueError("coefficients must be a list")
    
    def get_value(self, t: float) -> float:
        coefficients = self.config["coefficients"]
        return sum(c * (t ** i) for i, c in enumerate(coefficients))


class SeasonalityComponent:
    """Base class for seasonality components"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.validate()
    
    def validate(self):
        """Validate configuration"""
        pass
    
    def get_value(self, t: float, phase: float = 0.0) -> float:
        """Get seasonal value at time t with optional phase shift"""
        raise NotImplementedError


class SinusoidalSeasonality(SeasonalityComponent):
    """
    Sinusoidal seasonality: y = amplitude * sin(2π * t / period + phase)
    
    Parameters:
    - period: Period length (in samples or time units)
    - amplitude: Amplitude of oscillation
    - phase_shift: Phase shift (default: 0)
    """
    
    def validate(self):
        required = ["period", "amplitude"]
        for param in required:
            if param not in self.config:
                raise ValueError(f"SinusoidalSeasonality requires '{param}' parameter")
        
        if self.config["period"] <= 0:
            raise ValueError("period must be positive")
    
    def get_value(self, t: float, phase: float = 0.0) -> float:
        period = self.config["period"]
        amplitude = self.config["amplitude"]
        phase_shift = self.config.get("phase_shift", 0.0)
        
        return amplitude * np.sin(2 * np.pi * t / period + phase_shift + phase)


class DailySeasonality(SeasonalityComponent):
    """
    Daily seasonality with peak hour
    
    Parameters:
    - amplitude: Amplitude of oscillation
    - peak_hour: Hour of day for peak (0-23)
    """
    
    def validate(self):
        required = ["amplitude", "peak_hour"]
        for param in required:
            if param not in self.config:
                raise ValueError(f"DailySeasonality requires '{param}' parameter")
        
        peak_hour = self.config["peak_hour"]
        if not 0 <= peak_hour <= 23:
            raise ValueError("peak_hour must be between 0 and 23")
    
    def get_value(self, t: float, phase: float = 0.0) -> float:
        amplitude = self.config["amplitude"]
        peak_hour = self.config["peak_hour"]
        
        # Assuming t is in samples and we track actual time
        # Convert to hours within day
        hours_per_day = 24
        current_hour = (t % hours_per_day)
        
        # Create sinusoid with peak at specified hour
        phase_shift = (peak_hour / hours_per_day) * 2 * np.pi
        return amplitude * np.sin(2 * np.pi * current_hour / hours_per_day + phase_shift + phase)


class WeeklySeasonality(SeasonalityComponent):
    """
    Weekly seasonality with peak day
    
    Parameters:
    - amplitude: Amplitude of oscillation
    - peak_day: Day of week for peak (0=Monday, 6=Sunday)
    """
    
    def validate(self):
        required = ["amplitude", "peak_day"]
        for param in required:
            if param not in self.config:
                raise ValueError(f"WeeklySeasonality requires '{param}' parameter")
        
        peak_day = self.config["peak_day"]
        if not 0 <= peak_day <= 6:
            raise ValueError("peak_day must be between 0 (Monday) and 6 (Sunday)")
    
    def get_value(self, t: float, phase: float = 0.0) -> float:
        amplitude = self.config["amplitude"]
        peak_day = self.config["peak_day"]
        
        # Assuming t is in samples
        days_per_week = 7
        current_day = (t % days_per_week)
        
        phase_shift = (peak_day / days_per_week) * 2 * np.pi
        return amplitude * np.sin(2 * np.pi * current_day / days_per_week + phase_shift + phase)


class TimeSeriesGenerator:
    """
    Complete time-series generator
    
    Combines trend, seasonality, and noise components.
    Maintains state for continuity.
    """
    
    TREND_TYPES = {
        "linear": LinearTrend,
        "exponential": ExponentialTrend,
        "logarithmic": LogarithmicTrend,
        "polynomial": PolynomialTrend,
    }
    
    SEASONALITY_TYPES = {
        "sinusoidal": SinusoidalSeasonality,
        "daily": DailySeasonality,
        "weekly": WeeklySeasonality,
    }
    
    def __init__(self, config: Dict[str, Any], state: Optional[TimeSeriesState] = None):
        """
        Initialize time-series generator
        
        Args:
            config: Configuration dict with:
                - enabled: Whether time-series is enabled
                - start_time: Starting timestamp (optional)
                - components: List of components (trend, seasonality)
                - noise: Noise configuration
                - autocorrelation: Autocorrelation coefficient (0-1)
            state: Optional existing state for continuity
        """
        self.config = config
        self.enabled = config.get("enabled", True)
        
        if not self.enabled:
            self.state = None
            return
        
        # Initialize or restore state
        if state:
            self.state = state
        else:
            start_time = config.get("start_time")
            if start_time:
                if isinstance(start_time, str):
                    start_time = datetime.fromisoformat(start_time)
            else:
                start_time = datetime.utcnow()
            
            self.state = TimeSeriesState(current_timestamp=start_time)
        
        # Parse components
        self.trend_component = None
        self.seasonality_components = []
        
        components = config.get("components", [])
        for component in components:
            comp_type = component.get("type")
            
            if comp_type == "trend":
                trend_function = component.get("function")
                if trend_function in self.TREND_TYPES:
                    self.trend_component = self.TREND_TYPES[trend_function](component)
            
            elif comp_type in ["seasonality", "seasonal"]:
                seasonal_function = component.get("function")
                if seasonal_function in self.SEASONALITY_TYPES:
                    self.seasonality_components.append(
                        self.SEASONALITY_TYPES[seasonal_function](component)
                    )
        
        # Noise configuration
        self.noise_config = config.get("noise", {})
        self.noise_std = self.noise_config.get("std", 0.0)
        self.noise_type = self.noise_config.get("type", "gaussian")
        
        # Autocorrelation
        self.autocorr = config.get("autocorrelation", 0.0)
        if not 0 <= self.autocorr < 1:
            raise ValueError("autocorrelation must be in [0, 1)")
        
        logger.info(
            f"TimeSeriesGenerator initialized: "
            f"trend={'yes' if self.trend_component else 'no'}, "
            f"seasonality={len(self.seasonality_components)}, "
            f"noise_std={self.noise_std}, "
            f"autocorr={self.autocorr}"
        )
    
    def generate(self, size: int, base_values: Optional[np.ndarray] = None) -> np.ndarray:
        """
        Generate time-series values
        
        Args:
            size: Number of samples to generate
            base_values: Optional base values to modify (for applying to existing data)
            
        Returns:
            Array of modified values (additive adjustment)
        """
        if not self.enabled:
            return np.zeros(size) if base_values is None else base_values
        
        adjustments = np.zeros(size)
        
        # Generate time indices
        t_start = self.state.samples_generated
        t_indices = np.arange(t_start, t_start + size)
        
        # Add trend
        if self.trend_component:
            for i, t in enumerate(t_indices):
                adjustments[i] += self.trend_component.get_value(float(t))
        
        # Add seasonality
        for seasonal_comp in self.seasonality_components:
            comp_id = id(seasonal_comp)
            phase = self.state.seasonal_phase.get(comp_id, 0.0)
            
            for i, t in enumerate(t_indices):
                adjustments[i] += seasonal_comp.get_value(float(t), phase)
        
        # Add noise
        if self.noise_std > 0:
            if self.noise_type == "gaussian":
                noise = np.random.normal(0, self.noise_std, size)
            elif self.noise_type == "uniform":
                noise = np.random.uniform(-self.noise_std, self.noise_std, size)
            else:
                noise = np.zeros(size)
            
            # Apply autocorrelation if specified
            if self.autocorr > 0:
                noise = self._apply_autocorrelation(noise)
            
            adjustments += noise
        
        # Update state
        self.state.samples_generated += size
        
        # Apply adjustments to base values
        if base_values is not None:
            return base_values + adjustments
        else:
            return adjustments
    
    def _apply_autocorrelation(self, noise: np.ndarray) -> np.ndarray:
        """Apply AR(1) autocorrelation to noise"""
        if self.autocorr == 0:
            return noise
        
        # AR(1) process: y[t] = rho * y[t-1] + epsilon[t]
        correlated = np.zeros_like(noise)
        
        # Get last value from state or use 0
        prev_value = self.state.last_values.get("noise", 0.0)
        
        for i in range(len(noise)):
            correlated[i] = self.autocorr * prev_value + noise[i]
            prev_value = correlated[i]
        
        # Save last value to state
        self.state.last_values["noise"] = prev_value
        
        return correlated
    
    def get_state(self) -> Optional[TimeSeriesState]:
        """Get current state for persistence"""
        return self.state
    
    def advance_time(self, samples: int = 1):
        """Advance time by specified number of samples"""
        if self.state:
            self.state.samples_generated += samples
    
    def reset(self, start_time: Optional[datetime] = None):
        """Reset generator state"""
        if start_time is None:
            start_time = datetime.utcnow()
        
        self.state = TimeSeriesState(current_timestamp=start_time)
