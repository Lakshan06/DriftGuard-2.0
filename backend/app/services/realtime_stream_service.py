"""
Real-Time Stream Service

Subscribes to Event Bus events and broadcasts them to WebSocket clients.
Acts as the bridge between backend events and frontend real-time updates.
"""

import logging
from typing import Dict, Any
from app.core.event_bus import (
    get_event_bus,
    Event,
    EventType,
    PredictionLoggedEvent,
    DriftCalculatedEvent,
    RiskUpdatedEvent,
    FairnessCalculatedEvent,
    AlertTriggeredEvent
)
from app.core.websocket_manager import get_ws_manager

logger = logging.getLogger(__name__)


class RealTimeStreamService:
    """
    Real-Time Stream Service
    
    Coordinates event bus events and WebSocket broadcasting.
    """
    
    def __init__(self):
        self.event_bus = get_event_bus()
        self.ws_manager = get_ws_manager()
        self._subscribed = False
    
    async def initialize(self):
        """Initialize service and subscribe to events"""
        if self._subscribed:
            return
        
        # Subscribe to all event types
        self.event_bus.subscribe(EventType.PREDICTION_LOGGED, self.on_prediction_logged)
        self.event_bus.subscribe(EventType.DRIFT_CALCULATED, self.on_drift_calculated)
        self.event_bus.subscribe(EventType.RISK_UPDATED, self.on_risk_updated)
        self.event_bus.subscribe(EventType.FAIRNESS_CALCULATED, self.on_fairness_calculated)
        self.event_bus.subscribe(EventType.ALERT_TRIGGERED, self.on_alert_triggered)
        self.event_bus.subscribe(EventType.SYSTEM_HEALTH_UPDATE, self.on_system_health_update)
        
        self._subscribed = True
        logger.info("RealTimeStreamService initialized and subscribed to events")
    
    async def on_prediction_logged(self, event: PredictionLoggedEvent):
        """
        Handle prediction logged event
        
        Broadcast to:
        - Specific model subscribers
        - Global subscribers
        """
        try:
            message = {
                "type": "prediction_logged",
                "model_id": event.model_id,
                "prediction_id": event.data.get("prediction_id"),
                "prediction": event.data.get("prediction"),
                "timestamp": event.timestamp.isoformat()
            }
            
            # Broadcast to model-specific subscribers
            if event.model_id:
                topic = f"model:{event.model_id}"
                await self.ws_manager.broadcast_to_topic(topic, message)
            
            # Also broadcast to global "predictions" topic
            await self.ws_manager.broadcast_to_topic("predictions", message)
            
        except Exception as e:
            logger.error(f"Error handling prediction logged event: {e}", exc_info=True)
    
    async def on_drift_calculated(self, event: DriftCalculatedEvent):
        """
        Handle drift calculated event
        
        Broadcast drift alerts to model subscribers.
        """
        try:
            drift_flag = event.data.get("drift_flag", False)
            
            message = {
                "type": "drift_calculated",
                "model_id": event.model_id,
                "feature_name": event.data.get("feature_name"),
                "psi_value": event.data.get("psi_value"),
                "ks_statistic": event.data.get("ks_statistic"),
                "drift_flag": drift_flag,
                "timestamp": event.timestamp.isoformat()
            }
            
            # Broadcast to model-specific subscribers
            if event.model_id:
                topic = f"model:{event.model_id}"
                await self.ws_manager.broadcast_to_topic(topic, message)
            
            # If drift detected, also broadcast to alerts topic
            if drift_flag:
                await self.ws_manager.broadcast_to_topic("alerts", {
                    **message,
                    "severity": "warning",
                    "alert_type": "drift_detected"
                })
        
        except Exception as e:
            logger.error(f"Error handling drift calculated event: {e}", exc_info=True)
    
    async def on_risk_updated(self, event: RiskUpdatedEvent):
        """
        Handle risk updated event
        
        Broadcast risk score changes to model subscribers.
        """
        try:
            risk_score = event.data.get("risk_score", 0.0)
            
            message = {
                "type": "risk_updated",
                "model_id": event.model_id,
                "risk_score": risk_score,
                "drift_component": event.data.get("drift_component"),
                "fairness_component": event.data.get("fairness_component"),
                "timestamp": event.timestamp.isoformat()
            }
            
            # Broadcast to model-specific subscribers
            if event.model_id:
                topic = f"model:{event.model_id}"
                await self.ws_manager.broadcast_to_topic(topic, message)
            
            # If high risk, also broadcast to alerts topic
            if risk_score >= 70:
                severity = "critical" if risk_score >= 80 else "warning"
                await self.ws_manager.broadcast_to_topic("alerts", {
                    **message,
                    "severity": severity,
                    "alert_type": "high_risk"
                })
        
        except Exception as e:
            logger.error(f"Error handling risk updated event: {e}", exc_info=True)
    
    async def on_fairness_calculated(self, event: FairnessCalculatedEvent):
        """
        Handle fairness calculated event
        
        Broadcast fairness violations to model subscribers.
        """
        try:
            fairness_flag = event.data.get("fairness_flag", False)
            
            message = {
                "type": "fairness_calculated",
                "model_id": event.model_id,
                "protected_attribute": event.data.get("protected_attribute"),
                "disparity_score": event.data.get("disparity_score"),
                "fairness_flag": fairness_flag,
                "timestamp": event.timestamp.isoformat()
            }
            
            # Broadcast to model-specific subscribers
            if event.model_id:
                topic = f"model:{event.model_id}"
                await self.ws_manager.broadcast_to_topic(topic, message)
            
            # If fairness violation, also broadcast to alerts topic
            if fairness_flag:
                await self.ws_manager.broadcast_to_topic("alerts", {
                    **message,
                    "severity": "warning",
                    "alert_type": "fairness_violation"
                })
        
        except Exception as e:
            logger.error(f"Error handling fairness calculated event: {e}", exc_info=True)
    
    async def on_alert_triggered(self, event: AlertTriggeredEvent):
        """
        Handle alert triggered event
        
        Broadcast alerts to appropriate subscribers.
        """
        try:
            message = {
                "type": "alert_triggered",
                "model_id": event.model_id,
                "alert_id": event.data.get("alert_id"),
                "severity": event.data.get("severity"),
                "message": event.data.get("message"),
                "timestamp": event.timestamp.isoformat()
            }
            
            # Broadcast to alerts topic
            await self.ws_manager.broadcast_to_topic("alerts", message)
            
            # Also broadcast to model-specific subscribers if applicable
            if event.model_id:
                topic = f"model:{event.model_id}"
                await self.ws_manager.broadcast_to_topic(topic, message)
        
        except Exception as e:
            logger.error(f"Error handling alert triggered event: {e}", exc_info=True)
    
    async def on_system_health_update(self, event: Event):
        """
        Handle system health update event
        
        Broadcast system health metrics to all subscribers.
        """
        try:
            message = {
                "type": "system_health_update",
                "predictions_per_second": event.data.get("predictions_per_second"),
                "active_connections": event.data.get("active_connections"),
                "health_status": event.data.get("health_status"),
                "timestamp": event.timestamp.isoformat()
            }
            
            # Broadcast to system topic
            await self.ws_manager.broadcast_to_topic("system", message)
        
        except Exception as e:
            logger.error(f"Error handling system health update event: {e}", exc_info=True)


# Global service instance
_realtime_service = None


def get_realtime_service() -> RealTimeStreamService:
    """Get the global real-time stream service instance"""
    global _realtime_service
    if _realtime_service is None:
        _realtime_service = RealTimeStreamService()
    return _realtime_service


async def initialize_realtime_service():
    """Initialize the real-time stream service"""
    service = get_realtime_service()
    await service.initialize()
    return service
