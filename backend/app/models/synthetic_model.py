from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base


class SyntheticModel(Base):
    """
    Synthetic Model Configuration
    
    Stores configuration for synthetic data generation including:
    - Feature distributions
    - Time-series parameters
    - Drift injection settings
    - Generation rate controls
    """
    __tablename__ = "synthetic_models"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    model_id = Column(Integer, ForeignKey("model_registry.id"), nullable=False, index=True)
    
    # Configuration stored as JSON
    config = Column(JSON, nullable=False)
    # {
    #   "features": {...},
    #   "prediction": {...},
    #   "time_series": {...},
    #   "drift": {...},
    #   "generation": {"rate_per_second": 10, "batch_size": 100}
    # }
    
    # Runtime state stored as JSON (for continuity across restarts)
    state = Column(JSON, nullable=True)
    # {
    #   "current_timestamp": "2026-02-27T10:30:00Z",
    #   "predictions_generated": 1000,
    #   "drift_active": false,
    #   "drift_progress": 0.0
    # }
    
    # Status tracking
    active = Column(Boolean, default=False, nullable=False)
    status = Column(String, default="stopped", nullable=False)  # stopped, running, paused, error
    
    # Metadata
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    started_at = Column(DateTime, nullable=True)
    stopped_at = Column(DateTime, nullable=True)
    
    # Statistics
    total_predictions_generated = Column(Integer, default=0, nullable=False)
    last_error = Column(String, nullable=True)
    
    # Relationships
    model = relationship("ModelRegistry", backref="synthetic_configs")
    creator = relationship("User")
