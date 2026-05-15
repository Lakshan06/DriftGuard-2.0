from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base


class AlertRule(Base):
    """
    Alert Rule Configuration
    
    Defines configurable rules for triggering alerts based on:
    - Metric thresholds (drift, risk, fairness)
    - Conditions and operators
    - Severity levels
    - Notification channels
    """
    __tablename__ = "alert_rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    description = Column(String, nullable=True)
    
    # Target: applies to specific model or all models
    model_id = Column(Integer, ForeignKey("model_registry.id"), nullable=True, index=True)
    applies_to_all_models = Column(Boolean, default=False, nullable=False)
    
    # Condition configuration stored as JSON
    condition = Column(JSON, nullable=False)
    # Example:
    # {
    #   "metric": "psi",  # psi, ks_statistic, risk_score, disparity_score, predictions_per_second
    #   "operator": ">",  # >, <, >=, <=, ==, !=
    #   "threshold": 0.4,
    #   "window": "last_100_predictions"  # or "last_1_hour", "last_24_hours"
    # }
    
    # Severity
    severity = Column(String, default="warning", nullable=False)  # info, warning, critical
    
    # Notification channels (JSON array)
    channels = Column(JSON, nullable=False)
    # Example: ["websocket", "email", "webhook"]
    
    # Debouncing: prevent alert spam
    debounce_seconds = Column(Integer, default=300, nullable=False)  # 5 minutes default
    last_triggered_at = Column(DateTime, nullable=True)
    
    # Status
    active = Column(Boolean, default=True, nullable=False)
    
    # Metadata
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Statistics
    total_triggers = Column(Integer, default=0, nullable=False)
    
    # Relationships
    model = relationship("ModelRegistry", backref="alert_rules")
    creator = relationship("User")
    history = relationship("AlertHistory", back_populates="rule", cascade="all, delete-orphan")


class AlertHistory(Base):
    """
    Alert History
    
    Tracks all triggered alerts with:
    - When alert was triggered
    - What caused it (metric value, threshold)
    - Acknowledgment status
    - Resolution notes
    """
    __tablename__ = "alert_history"

    id = Column(Integer, primary_key=True, index=True)
    rule_id = Column(Integer, ForeignKey("alert_rules.id"), nullable=False, index=True)
    model_id = Column(Integer, ForeignKey("model_registry.id"), nullable=True, index=True)
    
    # Alert details
    triggered_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    severity = Column(String, nullable=False)
    message = Column(String, nullable=False)
    
    # Metric snapshot at time of alert
    metric_name = Column(String, nullable=False)
    metric_value = Column(Float, nullable=False)
    threshold = Column(Float, nullable=False)
    
    # Additional context (JSON)
    context = Column(JSON, nullable=True)
    # Example:
    # {
    #   "feature_name": "transaction_amount",
    #   "recent_predictions": 150,
    #   "model_name": "FraudGuard Pro"
    # }
    
    # Acknowledgment
    acknowledged = Column(Boolean, default=False, nullable=False)
    acknowledged_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    acknowledged_at = Column(DateTime, nullable=True)
    resolution_notes = Column(String, nullable=True)
    
    # Notification status
    notification_sent = Column(Boolean, default=False, nullable=False)
    notification_channels_used = Column(JSON, nullable=True)
    notification_error = Column(String, nullable=True)
    
    # Relationships
    rule = relationship("AlertRule", back_populates="history")
    model = relationship("ModelRegistry")
    acknowledger = relationship("User", foreign_keys=[acknowledged_by])
