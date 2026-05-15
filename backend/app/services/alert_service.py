"""
Alert Service - Rule Evaluation and Alert Triggering

Background service that monitors events and evaluates alert rules.

Features:
- Subscribes to drift, risk, and fairness events
- Evaluates alert rules against metric thresholds
- Applies debouncing to prevent alert spam
- Creates alert history records
- Emits alert events to Event Bus
- Supports multiple severity levels (info, warning, critical)
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.alert_rule import AlertRule, AlertHistory
from app.models.model_registry import ModelRegistry
from app.core.event_bus import (
    get_event_bus,
    EventType,
    Event,
    DriftCalculatedEvent,
    RiskUpdatedEvent,
    FairnessCalculatedEvent,
    SystemHealthUpdateEvent,
    AlertTriggeredEvent
)

logger = logging.getLogger(__name__)


class AlertService:
    """
    Alert Service - Rule Evaluation and Triggering
    
    Monitors events and evaluates alert rules in real-time.
    """
    
    def __init__(self):
        self.event_bus = get_event_bus()
        self.running = False
        self.task = None
        
        # Cache for alert rules (refreshed periodically)
        self.rules_cache: Dict[int, AlertRule] = {}
        self.last_cache_refresh = None
        self.cache_ttl_seconds = 60  # Refresh cache every 60 seconds
    
    async def start(self):
        """Start the alert service"""
        if self.running:
            logger.warning("Alert service already running")
            return
        
        self.running = True
        logger.info("Starting Alert Service...")
        
        # Subscribe to relevant events
        await self.event_bus.subscribe(EventType.DRIFT_CALCULATED, self._handle_drift_event)
        await self.event_bus.subscribe(EventType.RISK_UPDATED, self._handle_risk_event)
        await self.event_bus.subscribe(EventType.FAIRNESS_CALCULATED, self._handle_fairness_event)
        await self.event_bus.subscribe(EventType.SYSTEM_HEALTH_UPDATE, self._handle_health_event)
        
        # Start background task to refresh rules cache
        self.task = asyncio.create_task(self._refresh_rules_task())
        
        logger.info("✓ Alert Service started")
    
    async def stop(self):
        """Stop the alert service"""
        self.running = False
        
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        
        logger.info("Alert Service stopped")
    
    async def _refresh_rules_task(self):
        """Background task to refresh alert rules cache"""
        while self.running:
            try:
                await self._refresh_rules_cache()
                await asyncio.sleep(self.cache_ttl_seconds)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error refreshing alert rules cache: {e}")
                await asyncio.sleep(10)
    
    async def _refresh_rules_cache(self):
        """Refresh alert rules from database"""
        try:
            db = SessionLocal()
            
            # Fetch all active alert rules
            rules = db.query(AlertRule).filter(AlertRule.active == True).all()
            
            # Update cache
            self.rules_cache = {rule.id: rule for rule in rules}
            self.last_cache_refresh = datetime.utcnow()
            
            logger.debug(f"Refreshed {len(rules)} alert rules")
            
            db.close()
            
        except Exception as e:
            logger.error(f"Failed to refresh alert rules cache: {e}")
    
    async def _handle_drift_event(self, event: DriftCalculatedEvent):
        """Handle drift calculated events"""
        try:
            model_id = event.model_id
            psi_value = event.data.get("psi_value", 0.0)
            ks_statistic = event.data.get("ks_statistic", 0.0)
            feature_name = event.data.get("feature_name", "unknown")
            
            # Evaluate rules for PSI metric
            await self._evaluate_rules(
                model_id=model_id,
                metric_name="psi",
                metric_value=psi_value,
                context={
                    "feature_name": feature_name,
                    "ks_statistic": ks_statistic
                }
            )
            
            # Evaluate rules for KS metric
            await self._evaluate_rules(
                model_id=model_id,
                metric_name="ks_statistic",
                metric_value=ks_statistic,
                context={
                    "feature_name": feature_name,
                    "psi_value": psi_value
                }
            )
            
        except Exception as e:
            logger.error(f"Error handling drift event: {e}")
    
    async def _handle_risk_event(self, event: RiskUpdatedEvent):
        """Handle risk updated events"""
        try:
            model_id = event.model_id
            risk_score = event.data.get("risk_score", 0.0)
            drift_component = event.data.get("drift_component", 0.0)
            fairness_component = event.data.get("fairness_component", 0.0)
            
            # Evaluate rules for risk score
            await self._evaluate_rules(
                model_id=model_id,
                metric_name="risk_score",
                metric_value=risk_score,
                context={
                    "drift_component": drift_component,
                    "fairness_component": fairness_component
                }
            )
            
        except Exception as e:
            logger.error(f"Error handling risk event: {e}")
    
    async def _handle_fairness_event(self, event: FairnessCalculatedEvent):
        """Handle fairness calculated events"""
        try:
            model_id = event.model_id
            disparity_score = event.data.get("disparity_score", 0.0)
            protected_attribute = event.data.get("protected_attribute", "unknown")
            
            # Evaluate rules for disparity score
            await self._evaluate_rules(
                model_id=model_id,
                metric_name="disparity_score",
                metric_value=disparity_score,
                context={
                    "protected_attribute": protected_attribute
                }
            )
            
        except Exception as e:
            logger.error(f"Error handling fairness event: {e}")
    
    async def _handle_health_event(self, event: SystemHealthUpdateEvent):
        """Handle system health update events"""
        try:
            predictions_per_second = event.data.get("predictions_per_second", 0.0)
            active_connections = event.data.get("active_connections", 0)
            health_status = event.data.get("health_status", "unknown")
            
            # Evaluate rules for predictions per second
            await self._evaluate_rules(
                model_id=None,  # System-wide metric
                metric_name="predictions_per_second",
                metric_value=predictions_per_second,
                context={
                    "active_connections": active_connections,
                    "health_status": health_status
                }
            )
            
        except Exception as e:
            logger.error(f"Error handling health event: {e}")
    
    async def _evaluate_rules(
        self,
        model_id: Optional[int],
        metric_name: str,
        metric_value: float,
        context: Dict[str, Any]
    ):
        """
        Evaluate all applicable alert rules for a metric
        
        Args:
            model_id: Model ID (None for system-wide metrics)
            metric_name: Name of the metric (e.g., "psi", "risk_score")
            metric_value: Current value of the metric
            context: Additional context for the alert
        """
        applicable_rules = []
        
        # Find applicable rules
        for rule in self.rules_cache.values():
            # Check if rule applies to this model
            if model_id is not None:
                if rule.model_id and rule.model_id != model_id:
                    continue
                if not rule.applies_to_all_models and rule.model_id is None:
                    continue
            else:
                # System-wide metric - only apply to rules with no model_id
                if rule.model_id is not None:
                    continue
            
            # Check if rule is for this metric
            condition = rule.condition
            if condition.get("metric") == metric_name:
                applicable_rules.append(rule)
        
        # Evaluate each applicable rule
        for rule in applicable_rules:
            await self._evaluate_single_rule(rule, model_id, metric_value, context)
    
    async def _evaluate_single_rule(
        self,
        rule: AlertRule,
        model_id: Optional[int],
        metric_value: float,
        context: Dict[str, Any]
    ):
        """
        Evaluate a single alert rule
        
        Args:
            rule: AlertRule to evaluate
            model_id: Model ID (None for system-wide)
            metric_value: Current metric value
            context: Additional context
        """
        try:
            condition = rule.condition
            threshold = condition.get("threshold", 0.0)
            operator = condition.get("operator", ">")
            
            # Check if condition is met
            triggered = False
            if operator == ">":
                triggered = metric_value > threshold
            elif operator == ">=":
                triggered = metric_value >= threshold
            elif operator == "<":
                triggered = metric_value < threshold
            elif operator == "<=":
                triggered = metric_value <= threshold
            elif operator == "==":
                triggered = abs(metric_value - threshold) < 0.0001
            elif operator == "!=":
                triggered = abs(metric_value - threshold) >= 0.0001
            
            if not triggered:
                return
            
            # Check debouncing
            if rule.last_triggered_at:
                time_since_last = (datetime.utcnow() - rule.last_triggered_at).total_seconds()
                if time_since_last < rule.debounce_seconds:
                    logger.debug(
                        f"Alert rule '{rule.name}' triggered but debounced "
                        f"({time_since_last:.0f}s < {rule.debounce_seconds}s)"
                    )
                    return
            
            # Trigger alert
            await self._trigger_alert(rule, model_id, condition.get("metric"), metric_value, threshold, context)
            
        except Exception as e:
            logger.error(f"Error evaluating alert rule {rule.id}: {e}")
    
    async def _trigger_alert(
        self,
        rule: AlertRule,
        model_id: Optional[int],
        metric_name: str,
        metric_value: float,
        threshold: float,
        context: Dict[str, Any]
    ):
        """
        Trigger an alert
        
        Creates alert history record and emits event.
        """
        try:
            db = SessionLocal()
            
            # Get model name if available
            model_name = "System"
            if model_id:
                model = db.query(ModelRegistry).filter(ModelRegistry.id == model_id).first()
                if model:
                    model_name = model.name
            
            # Create alert message
            message = (
                f"Alert: {rule.name} - {model_name} - "
                f"{metric_name} = {metric_value:.4f} (threshold: {threshold:.4f})"
            )
            
            # Add context to message
            if "feature_name" in context:
                message += f" [Feature: {context['feature_name']}]"
            if "protected_attribute" in context:
                message += f" [Attribute: {context['protected_attribute']}]"
            
            # Create alert history record
            alert_history = AlertHistory(
                rule_id=rule.id,
                model_id=model_id,
                triggered_at=datetime.utcnow(),
                severity=rule.severity,
                message=message,
                metric_name=metric_name,
                metric_value=metric_value,
                threshold=threshold,
                context=context,
                notification_sent=False
            )
            
            db.add(alert_history)
            
            # Update rule statistics
            rule.total_triggers += 1
            rule.last_triggered_at = datetime.utcnow()
            
            db.commit()
            
            alert_id = alert_history.id
            
            logger.info(f"Alert triggered: {message}")
            
            # Emit alert event to Event Bus
            alert_event = AlertTriggeredEvent.create(
                model_id=model_id if model_id else 0,
                alert_id=alert_id,
                severity=rule.severity,
                message=message
            )
            
            await self.event_bus.publish(alert_event)
            
            # Mark notification as sent (for WebSocket)
            if "websocket" in rule.channels:
                alert_history.notification_sent = True
                alert_history.notification_channels_used = ["websocket"]
                db.commit()
            
            db.close()
            
        except Exception as e:
            logger.error(f"Error triggering alert: {e}")


# Global service instance
_alert_service = None


def get_alert_service() -> AlertService:
    """Get the global alert service instance"""
    global _alert_service
    if _alert_service is None:
        _alert_service = AlertService()
    return _alert_service


async def initialize_alert_service():
    """Initialize and start the alert service"""
    service = get_alert_service()
    await service.start()
    return service
