"""
System Health Monitoring Service

Background service that monitors system performance and emits health metrics.

Tracks:
- Predictions per second
- Active WebSocket connections
- Event bus queue size
- Database performance
- Memory usage
"""

import asyncio
import logging
import psutil
import time
from datetime import datetime, timedelta
from typing import Dict, Any
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.system_health_metric import SystemHealthMetric
from app.models.prediction_log import PredictionLog
from app.core.event_bus import get_event_bus, SystemHealthUpdateEvent
from app.core.websocket_manager import get_ws_manager
from app.core.config import settings

logger = logging.getLogger(__name__)


class SystemHealthService:
    """
    System Health Monitoring Service
    
    Runs as a background task, collecting and broadcasting system metrics.
    """
    
    def __init__(self):
        self.event_bus = get_event_bus()
        self.ws_manager = get_ws_manager()
        self.running = False
        self.task = None
        
        # Tracking state
        self.last_prediction_count = 0
        self.last_check_time = time.time()
        
    async def start(self):
        """Start the monitoring service"""
        if self.running:
            logger.warning("System health service already running")
            return
        
        self.running = True
        self.task = asyncio.create_task(self._monitoring_loop())
        logger.info("System health monitoring service started")
    
    async def stop(self):
        """Stop the monitoring service"""
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        logger.info("System health monitoring service stopped")
    
    async def _monitoring_loop(self):
        """Main monitoring loop"""
        interval = settings.HEALTH_CHECK_INTERVAL
        
        while self.running:
            try:
                await asyncio.sleep(interval)
                
                # Collect metrics
                metrics = await self._collect_metrics()
                
                # Store in database
                await self._store_metrics(metrics)
                
                # Emit event
                await self._emit_health_event(metrics)
                
                # Clean old metrics
                await self._cleanup_old_metrics()
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in health monitoring loop: {e}", exc_info=True)
    
    async def _collect_metrics(self) -> Dict[str, Any]:
        """Collect current system metrics"""
        current_time = time.time()
        
        # Predictions per second
        predictions_per_second = await self._calculate_prediction_rate()
        
        # WebSocket connections
        ws_stats = self.ws_manager.get_stats()
        active_connections = ws_stats.get('active_connections', 0)
        
        # Event bus stats
        event_stats = self.event_bus.get_stats()
        queue_size = event_stats.get('queue_size', 0)
        events_processed = event_stats.get('events_processed', 0)
        
        # System resources
        try:
            memory_mb = psutil.virtual_memory().used / (1024 * 1024)
            cpu_percent = psutil.cpu_percent(interval=0.1)
        except Exception as e:
            logger.warning(f"Failed to get system resources: {e}")
            memory_mb = None
            cpu_percent = None
        
        # Database metrics
        db_metrics = await self._get_db_metrics()
        
        # Determine health status
        health_status = self._determine_health_status(
            predictions_per_second,
            active_connections,
            queue_size,
            cpu_percent
        )
        
        return {
            'predictions_per_second': predictions_per_second,
            'active_websocket_connections': active_connections,
            'event_bus_queue_size': queue_size,
            'events_processed_last_interval': events_processed,
            'memory_usage_mb': memory_mb,
            'cpu_usage_percent': cpu_percent,
            'db_active_connections': db_metrics.get('active_connections'),
            'health_status': health_status,
        }
    
    async def _calculate_prediction_rate(self) -> float:
        """Calculate predictions per second since last check"""
        try:
            db = SessionLocal()
            
            # Get total prediction count
            from sqlalchemy import func
            total_count = db.query(func.count(PredictionLog.id)).scalar()
            
            # Calculate rate
            current_time = time.time()
            time_elapsed = current_time - self.last_check_time
            
            if time_elapsed > 0:
                predictions_since_last = total_count - self.last_prediction_count
                rate = predictions_since_last / time_elapsed
            else:
                rate = 0.0
            
            # Update tracking
            self.last_prediction_count = total_count
            self.last_check_time = current_time
            
            db.close()
            return round(rate, 2)
            
        except Exception as e:
            logger.error(f"Failed to calculate prediction rate: {e}")
            return 0.0
    
    async def _get_db_metrics(self) -> Dict[str, Any]:
        """Get database performance metrics"""
        try:
            db = SessionLocal()
            
            # For SQLAlchemy, get pool stats
            pool = db.bind.pool
            
            metrics = {
                'pool_size': pool.size(),
                'active_connections': pool.checkedout(),
            }
            
            db.close()
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to get DB metrics: {e}")
            return {}
    
    def _determine_health_status(
        self,
        predictions_per_second: float,
        active_connections: int,
        queue_size: int,
        cpu_percent: float
    ) -> str:
        """Determine overall health status"""
        
        # Check for critical issues
        if queue_size > 5000:
            return "unhealthy"
        
        if cpu_percent and cpu_percent > 90:
            return "unhealthy"
        
        if active_connections > settings.MAX_WEBSOCKET_CONNECTIONS * 0.9:
            return "degraded"
        
        if queue_size > 1000:
            return "degraded"
        
        if cpu_percent and cpu_percent > 75:
            return "degraded"
        
        return "healthy"
    
    async def _store_metrics(self, metrics: Dict[str, Any]):
        """Store metrics in database"""
        try:
            db = SessionLocal()
            
            health_metric = SystemHealthMetric(
                timestamp=datetime.utcnow(),
                predictions_per_second=metrics['predictions_per_second'],
                total_predictions_last_interval=int(
                    metrics['predictions_per_second'] * settings.HEALTH_CHECK_INTERVAL
                ),
                active_websocket_connections=metrics['active_websocket_connections'],
                event_bus_queue_size=metrics['event_bus_queue_size'],
                events_processed_last_interval=metrics['events_processed_last_interval'],
                memory_usage_mb=metrics['memory_usage_mb'],
                cpu_usage_percent=metrics['cpu_usage_percent'],
                db_active_connections=metrics['db_active_connections'],
                health_status=metrics['health_status'],
            )
            
            db.add(health_metric)
            db.commit()
            db.close()
            
        except Exception as e:
            logger.error(f"Failed to store health metrics: {e}", exc_info=True)
    
    async def _emit_health_event(self, metrics: Dict[str, Any]):
        """Emit system health update event"""
        try:
            event = SystemHealthUpdateEvent.create(
                predictions_per_second=metrics['predictions_per_second'],
                active_connections=metrics['active_websocket_connections'],
                health_status=metrics['health_status']
            )
            
            await self.event_bus.publish(event)
            
        except Exception as e:
            logger.error(f"Failed to emit health event: {e}")
    
    async def _cleanup_old_metrics(self):
        """Remove old health metrics from database"""
        try:
            db = SessionLocal()
            
            # Delete metrics older than retention period
            cutoff_time = datetime.utcnow() - timedelta(
                hours=settings.HEALTH_METRICS_RETENTION_HOURS
            )
            
            deleted = db.query(SystemHealthMetric).filter(
                SystemHealthMetric.timestamp < cutoff_time
            ).delete()
            
            if deleted > 0:
                db.commit()
                logger.debug(f"Cleaned up {deleted} old health metrics")
            
            db.close()
            
        except Exception as e:
            logger.error(f"Failed to cleanup old metrics: {e}")


# Global service instance
_health_service = None


def get_health_service() -> SystemHealthService:
    """Get the global system health service instance"""
    global _health_service
    if _health_service is None:
        _health_service = SystemHealthService()
    return _health_service


async def initialize_health_service():
    """Initialize and start the system health service"""
    service = get_health_service()
    await service.start()
    return service
