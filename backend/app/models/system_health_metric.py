from sqlalchemy import Column, Integer, Float, DateTime, String
from datetime import datetime
from app.database.session import Base


class SystemHealthMetric(Base):
    """
    System Health Metrics
    
    Tracks real-time system performance metrics including:
    - Prediction throughput (predictions per second)
    - API latency
    - Database connection pool usage
    - Active WebSocket connections
    - Memory and CPU usage
    """
    __tablename__ = "system_health_metrics"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Throughput metrics
    predictions_per_second = Column(Float, nullable=False, default=0.0)
    total_predictions_last_interval = Column(Integer, nullable=False, default=0)
    
    # Latency metrics (in milliseconds)
    avg_prediction_latency_ms = Column(Float, nullable=True)
    avg_drift_calc_latency_ms = Column(Float, nullable=True)
    avg_api_latency_ms = Column(Float, nullable=True)
    
    # Database metrics
    db_connection_pool_size = Column(Integer, nullable=True)
    db_active_connections = Column(Integer, nullable=True)
    db_query_time_avg_ms = Column(Float, nullable=True)
    
    # WebSocket metrics
    active_websocket_connections = Column(Integer, nullable=False, default=0)
    websocket_messages_sent = Column(Integer, nullable=False, default=0)
    
    # Resource usage
    memory_usage_mb = Column(Float, nullable=True)
    cpu_usage_percent = Column(Float, nullable=True)
    
    # Event bus metrics
    event_bus_queue_size = Column(Integer, nullable=True)
    events_processed_last_interval = Column(Integer, nullable=True)
    
    # Error tracking
    errors_last_interval = Column(Integer, nullable=False, default=0)
    last_error_message = Column(String, nullable=True)
    
    # Overall health status
    health_status = Column(String, default="healthy", nullable=False)  # healthy, degraded, unhealthy
