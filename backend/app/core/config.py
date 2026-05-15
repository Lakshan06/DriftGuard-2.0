from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Phase 2: Drift Detection & Risk Scoring
    DRIFT_WINDOW_SIZE: int = 100
    PSI_THRESHOLD: float = 0.25
    KS_THRESHOLD: float = 0.2
    
    # Phase 3: Fairness Monitoring
    FAIRNESS_THRESHOLD: float = 0.1
    
    # Real-Time Monitoring & Synthetic Models
    ENABLE_REALTIME: bool = True
    WEBSOCKET_HEARTBEAT_INTERVAL: int = 30  # seconds
    MAX_WEBSOCKET_CONNECTIONS: int = 1000
    EVENT_BUS_BATCH_SIZE: int = 100
    EVENT_BUS_BATCH_INTERVAL: float = 0.1  # seconds
    
    # Synthetic Model Engine
    SYNTHETIC_MAX_RATE_PER_SECOND: int = 1000
    SYNTHETIC_DEFAULT_BATCH_SIZE: int = 100
    
    # System Health Monitoring
    HEALTH_CHECK_INTERVAL: int = 5  # seconds
    HEALTH_METRICS_RETENTION_HOURS: int = 24
    
    # Alert System
    ALERT_DEBOUNCE_SECONDS: int = 300  # 5 minutes
    MAX_ALERTS_PER_HOUR: int = 100

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
