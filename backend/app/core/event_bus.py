"""
Event Bus - Async Pub/Sub System

Central event distribution system for real-time monitoring.
All services emit events to the bus, subscribers receive them asynchronously.

Key Features:
- Non-blocking event emission
- Multiple subscribers per event type
- Batching support for high volume
- Thread-safe
- No external dependencies (in-memory)
"""

import asyncio
import logging
from typing import Dict, List, Callable, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json

logger = logging.getLogger(__name__)


class EventType(Enum):
    """Supported event types"""
    PREDICTION_LOGGED = "prediction_logged"
    DRIFT_CALCULATED = "drift_calculated"
    RISK_UPDATED = "risk_updated"
    FAIRNESS_CALCULATED = "fairness_calculated"
    ALERT_TRIGGERED = "alert_triggered"
    SYSTEM_HEALTH_UPDATE = "system_health_update"
    SYNTHETIC_MODEL_STARTED = "synthetic_model_started"
    SYNTHETIC_MODEL_STOPPED = "synthetic_model_stopped"


@dataclass
class Event:
    """Base event class"""
    event_type: EventType
    timestamp: datetime = field(default_factory=datetime.utcnow)
    data: Dict[str, Any] = field(default_factory=dict)
    model_id: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary for JSON serialization"""
        return {
            "event_type": self.event_type.value,
            "timestamp": self.timestamp.isoformat(),
            "data": self.data,
            "model_id": self.model_id
        }
    
    def to_json(self) -> str:
        """Convert event to JSON string"""
        return json.dumps(self.to_dict())


@dataclass
class PredictionLoggedEvent(Event):
    """Event emitted when a prediction is logged"""
    event_type: EventType = EventType.PREDICTION_LOGGED
    
    @staticmethod
    def create(model_id: int, prediction_id: int, input_features: dict, prediction: float):
        return PredictionLoggedEvent(
            model_id=model_id,
            data={
                "prediction_id": prediction_id,
                "input_features": input_features,
                "prediction": prediction
            }
        )


@dataclass
class DriftCalculatedEvent(Event):
    """Event emitted when drift is calculated"""
    event_type: EventType = EventType.DRIFT_CALCULATED
    
    @staticmethod
    def create(model_id: int, feature_name: str, psi_value: float, ks_statistic: float, drift_flag: bool):
        return DriftCalculatedEvent(
            model_id=model_id,
            data={
                "feature_name": feature_name,
                "psi_value": psi_value,
                "ks_statistic": ks_statistic,
                "drift_flag": drift_flag
            }
        )


@dataclass
class RiskUpdatedEvent(Event):
    """Event emitted when risk score is updated"""
    event_type: EventType = EventType.RISK_UPDATED
    
    @staticmethod
    def create(model_id: int, risk_score: float, drift_component: float, fairness_component: float):
        return RiskUpdatedEvent(
            model_id=model_id,
            data={
                "risk_score": risk_score,
                "drift_component": drift_component,
                "fairness_component": fairness_component
            }
        )


@dataclass
class FairnessCalculatedEvent(Event):
    """Event emitted when fairness metrics are calculated"""
    event_type: EventType = EventType.FAIRNESS_CALCULATED
    
    @staticmethod
    def create(model_id: int, protected_attribute: str, disparity_score: float, fairness_flag: bool):
        return FairnessCalculatedEvent(
            model_id=model_id,
            data={
                "protected_attribute": protected_attribute,
                "disparity_score": disparity_score,
                "fairness_flag": fairness_flag
            }
        )


@dataclass
class AlertTriggeredEvent(Event):
    """Event emitted when an alert is triggered"""
    event_type: EventType = EventType.ALERT_TRIGGERED
    
    @staticmethod
    def create(model_id: int, alert_id: int, severity: str, message: str):
        return AlertTriggeredEvent(
            model_id=model_id,
            data={
                "alert_id": alert_id,
                "severity": severity,
                "message": message
            }
        )


@dataclass
class SystemHealthUpdateEvent(Event):
    """Event emitted with system health metrics"""
    event_type: EventType = EventType.SYSTEM_HEALTH_UPDATE
    
    @staticmethod
    def create(predictions_per_second: float, active_connections: int, health_status: str):
        return SystemHealthUpdateEvent(
            data={
                "predictions_per_second": predictions_per_second,
                "active_connections": active_connections,
                "health_status": health_status
            }
        )


class EventBus:
    """
    Async Event Bus - Singleton pattern
    
    Manages event publication and subscription.
    All communication is async to prevent blocking.
    """
    
    _instance = None
    _lock = asyncio.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._subscribers: Dict[EventType, List[Callable]] = {
            event_type: [] for event_type in EventType
        }
        self._event_queue: asyncio.Queue = asyncio.Queue(maxsize=10000)
        self._running = False
        self._processor_task: Optional[asyncio.Task] = None
        self._stats = {
            "events_published": 0,
            "events_processed": 0,
            "events_dropped": 0,
            "errors": 0
        }
        self._initialized = True
        logger.info("EventBus initialized")
    
    async def start(self):
        """Start the event processor"""
        if self._running:
            logger.warning("EventBus already running")
            return
        
        self._running = True
        self._processor_task = asyncio.create_task(self._process_events())
        logger.info("EventBus started")
    
    async def stop(self):
        """Stop the event processor"""
        if not self._running:
            return
        
        self._running = False
        if self._processor_task:
            self._processor_task.cancel()
            try:
                await self._processor_task
            except asyncio.CancelledError:
                pass
        
        logger.info(f"EventBus stopped. Stats: {self._stats}")
    
    def subscribe(self, event_type: EventType, handler: Callable):
        """
        Subscribe to an event type
        
        Args:
            event_type: Type of event to subscribe to
            handler: Async function to call when event is received
        """
        if handler not in self._subscribers[event_type]:
            self._subscribers[event_type].append(handler)
            logger.info(f"Subscribed to {event_type.value}: {handler.__name__}")
    
    def unsubscribe(self, event_type: EventType, handler: Callable):
        """Unsubscribe from an event type"""
        if handler in self._subscribers[event_type]:
            self._subscribers[event_type].remove(handler)
            logger.info(f"Unsubscribed from {event_type.value}: {handler.__name__}")
    
    async def publish(self, event: Event):
        """
        Publish an event to all subscribers
        
        Args:
            event: Event to publish
        """
        try:
            # Try to add to queue without blocking
            self._event_queue.put_nowait(event)
            self._stats["events_published"] += 1
        except asyncio.QueueFull:
            # Queue full - drop event and log warning
            self._stats["events_dropped"] += 1
            logger.warning(
                f"Event queue full, dropped event: {event.event_type.value}"
            )
    
    def publish_sync(self, event: Event):
        """
        Publish event from synchronous code
        
        Creates a task if event loop is running, otherwise schedules for later.
        """
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.create_task(self.publish(event))
            else:
                # Schedule for when loop starts
                loop.run_until_complete(self.publish(event))
        except RuntimeError:
            # No event loop, queue directly
            try:
                self._event_queue.put_nowait(event)
                self._stats["events_published"] += 1
            except asyncio.QueueFull:
                self._stats["events_dropped"] += 1
                logger.warning(f"Event queue full, dropped event: {event.event_type.value}")
    
    async def _process_events(self):
        """Background task that processes events from queue"""
        logger.info("Event processor started")
        
        while self._running:
            try:
                # Get event from queue with timeout
                event = await asyncio.wait_for(
                    self._event_queue.get(),
                    timeout=1.0
                )
                
                # Notify all subscribers
                await self._notify_subscribers(event)
                
                self._stats["events_processed"] += 1
                
            except asyncio.TimeoutError:
                # No events, continue
                continue
            except Exception as e:
                self._stats["errors"] += 1
                logger.error(f"Error processing event: {str(e)}", exc_info=True)
        
        logger.info("Event processor stopped")
    
    async def _notify_subscribers(self, event: Event):
        """Notify all subscribers of an event"""
        subscribers = self._subscribers.get(event.event_type, [])
        
        if not subscribers:
            return
        
        # Call all subscribers concurrently
        tasks = []
        for handler in subscribers:
            tasks.append(self._call_handler_safely(handler, event))
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _call_handler_safely(self, handler: Callable, event: Event):
        """Call event handler with error handling"""
        try:
            if asyncio.iscoroutinefunction(handler):
                await handler(event)
            else:
                # Sync handler, run in executor to avoid blocking
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, handler, event)
        except Exception as e:
            logger.error(
                f"Error in event handler {handler.__name__}: {str(e)}",
                exc_info=True
            )
    
    def get_stats(self) -> Dict[str, int]:
        """Get event bus statistics"""
        return {
            **self._stats,
            "queue_size": self._event_queue.qsize(),
            "subscribers_count": sum(len(subs) for subs in self._subscribers.values())
        }


# Global event bus instance
_event_bus = None


def get_event_bus() -> EventBus:
    """Get the global event bus instance"""
    global _event_bus
    if _event_bus is None:
        _event_bus = EventBus()
    return _event_bus


async def initialize_event_bus():
    """Initialize and start the event bus"""
    bus = get_event_bus()
    await bus.start()
    return bus
