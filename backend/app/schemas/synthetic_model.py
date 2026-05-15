"""
Pydantic Schemas for Synthetic Models

Validation schemas for API requests and responses.
"""

from pydantic import BaseModel, Field, validator
from typing import Dict, Any, List, Optional
from datetime import datetime


# Feature Distribution Schemas

class DistributionConfigSchema(BaseModel):
    """Base distribution configuration"""
    type: str = Field(..., description="Distribution type (normal, beta, uniform, etc.)")
    
    class Config:
        extra = "allow"  # Allow additional params


class FeatureConfigSchema(BaseModel):
    """Feature configuration"""
    distribution: DistributionConfigSchema = Field(..., description="Distribution configuration")
    
    class Config:
        schema_extra = {
            "example": {
                "distribution": {
                    "type": "normal",
                    "mean": 50000,
                    "std": 15000,
                    "min": 1000,
                    "max": 500000
                }
            }
        }


# Time-Series Schemas

class TrendComponentSchema(BaseModel):
    """Trend component configuration"""
    type: str = Field("trend", description="Component type")
    function: str = Field(..., description="Trend function (linear, exponential, logarithmic)")
    
    class Config:
        extra = "allow"


class SeasonalComponentSchema(BaseModel):
    """Seasonal component configuration"""
    type: str = Field("seasonality", description="Component type")
    function: str = Field(..., description="Seasonal function (sinusoidal, daily, weekly)")
    amplitude: float = Field(..., description="Amplitude of seasonality")
    
    class Config:
        extra = "allow"


class NoiseConfigSchema(BaseModel):
    """Noise configuration"""
    type: str = Field("gaussian", description="Noise type (gaussian, uniform)")
    std: float = Field(0.0, description="Standard deviation of noise")


class TimeSeriesConfigSchema(BaseModel):
    """Time-series configuration"""
    enabled: bool = Field(True, description="Enable time-series generation")
    components: List[Dict[str, Any]] = Field(default_factory=list, description="List of components")
    noise: NoiseConfigSchema = Field(default_factory=lambda: NoiseConfigSchema(), description="Noise configuration")
    autocorrelation: float = Field(0.0, ge=0.0, lt=1.0, description="Autocorrelation coefficient")
    
    class Config:
        schema_extra = {
            "example": {
                "enabled": True,
                "components": [
                    {
                        "type": "trend",
                        "function": "linear",
                        "slope": 0.0001
                    },
                    {
                        "type": "seasonality",
                        "function": "daily",
                        "amplitude": 0.15,
                        "peak_hour": 14
                    }
                ],
                "noise": {"type": "gaussian", "std": 0.05},
                "autocorrelation": 0.0
            }
        }


# Drift Schemas

class DriftConfigSchema(BaseModel):
    """Drift configuration"""
    type: str = Field("gradual", description="Drift type (gradual, sudden, incremental, cyclic)")
    feature: str = Field(..., description="Feature name to apply drift to")
    start_after_samples: int = Field(0, ge=0, description="Samples to wait before starting drift")
    
    class Config:
        extra = "allow"
        schema_extra = {
            "example": {
                "type": "gradual",
                "feature": "transaction_amount",
                "start_after_samples": 1000,
                "shift_additive": 100.0,
                "duration_samples": 500
            }
        }


class DriftScheduleSchema(BaseModel):
    """Drift schedule configuration"""
    enabled: bool = Field(False, description="Enable drift injection")
    schedule: List[DriftConfigSchema] = Field(default_factory=list, description="List of drift configurations")


# Prediction Schemas

class PredictionConfigSchema(BaseModel):
    """Prediction calculation configuration"""
    type: str = Field("logistic", description="Prediction type (logistic, linear)")
    weights: Dict[str, float] = Field(default_factory=dict, description="Feature weights")
    bias: float = Field(0.0, description="Bias term")
    noise_std: float = Field(0.1, ge=0.0, description="Noise standard deviation")
    
    class Config:
        schema_extra = {
            "example": {
                "type": "logistic",
                "weights": {
                    "transaction_amount": 0.00002,
                    "credit_score": -0.01,
                    "employment_years": -0.05
                },
                "bias": 5.0,
                "noise_std": 0.1
            }
        }


# Generation Schemas

class GenerationConfigSchema(BaseModel):
    """Generation rate configuration"""
    rate_per_second: int = Field(10, gt=0, le=1000, description="Predictions per second")
    batch_size: int = Field(100, gt=0, le=1000, description="Batch size for generation")
    duration_hours: Optional[int] = Field(None, description="Duration in hours (None = indefinite)")


# Complete Configuration Schema

class SyntheticModelConfigSchema(BaseModel):
    """Complete synthetic model configuration"""
    model_id: int = Field(..., description="ID of the model to generate predictions for")
    features: Dict[str, FeatureConfigSchema] = Field(..., description="Feature configurations")
    prediction: PredictionConfigSchema = Field(..., description="Prediction calculation config")
    time_series: TimeSeriesConfigSchema = Field(
        default_factory=lambda: TimeSeriesConfigSchema(),
        description="Time-series configuration"
    )
    drift: DriftScheduleSchema = Field(
        default_factory=lambda: DriftScheduleSchema(),
        description="Drift injection configuration"
    )
    generation: GenerationConfigSchema = Field(
        default_factory=lambda: GenerationConfigSchema(),
        description="Generation rate configuration"
    )
    
    @validator("model_id")
    def validate_model_id(cls, v):
        if v <= 0:
            raise ValueError("model_id must be positive")
        return v
    
    class Config:
        schema_extra = {
            "example": {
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
                    "enabled": True,
                    "components": [
                        {
                            "type": "trend",
                            "function": "linear",
                            "slope": 0.0001
                        }
                    ]
                },
                "drift": {
                    "enabled": False,
                    "schedule": []
                },
                "generation": {
                    "rate_per_second": 10,
                    "batch_size": 100
                }
            }
        }


# API Request/Response Schemas

class SyntheticModelCreateRequest(BaseModel):
    """Request to create a synthetic model"""
    name: str = Field(..., min_length=1, max_length=255, description="Synthetic model name")
    config: SyntheticModelConfigSchema = Field(..., description="Complete configuration")


class SyntheticModelUpdateRequest(BaseModel):
    """Request to update a synthetic model"""
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="Synthetic model name")
    config: Optional[SyntheticModelConfigSchema] = Field(None, description="Complete configuration")


class SyntheticModelResponse(BaseModel):
    """Synthetic model response"""
    id: int
    name: str
    model_id: int
    config: Dict[str, Any]
    state: Optional[Dict[str, Any]]
    active: bool
    status: str
    created_by: int
    created_at: datetime
    updated_at: datetime
    started_at: Optional[datetime]
    stopped_at: Optional[datetime]
    total_predictions_generated: int
    last_error: Optional[str]
    
    class Config:
        from_attributes = True


class SyntheticModelStatusResponse(BaseModel):
    """Synthetic model status response"""
    id: int
    name: str
    model_id: int
    active: bool
    status: str
    total_predictions_generated: int
    started_at: Optional[datetime]
    stopped_at: Optional[datetime]
    stats: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True


class SyntheticModelStatsResponse(BaseModel):
    """Synthetic model statistics"""
    running: bool
    total_generated: int
    model_id: int
    rate_per_second: float
    elapsed_seconds: Optional[float] = None
    actual_rate: Optional[float] = None
    active_drifts: Optional[List[str]] = None


class SyntheticModelStartRequest(BaseModel):
    """Request to start generation"""
    pass  # No additional parameters needed


class SyntheticModelStopRequest(BaseModel):
    """Request to stop generation"""
    pass  # No additional parameters needed
