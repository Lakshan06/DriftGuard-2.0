"""
WebSocket API Endpoints - Real-Time Monitoring

Provides WebSocket endpoints for real-time updates:
- /ws/models/{model_id} - Model-specific updates (drift, risk, predictions)
- /ws/system - System health updates
- /ws/alerts - Real-time alert notifications
- /ws/predictions - All prediction stream

Authentication: JWT token via query parameter
"""

import asyncio
import logging
from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.security import decode_access_token
from app.core.websocket_manager import get_ws_manager
from app.services.auth_service import get_user_by_email

logger = logging.getLogger(__name__)

router = APIRouter()


async def authenticate_websocket(token: str, db: Session) -> Optional[dict]:
    """
    Authenticate WebSocket connection via JWT token
    
    Args:
        token: JWT access token
        db: Database session
        
    Returns:
        User info dict with id and email, or None if authentication fails
    """
    if not token:
        return None
    
    try:
        # Decode JWT token
        payload = decode_access_token(token)
        if payload is None:
            logger.warning("Invalid JWT token in WebSocket connection")
            return None
        
        email = payload.get("sub")
        if not email:
            logger.warning("JWT token missing 'sub' claim")
            return None
        
        # Look up user
        user = get_user_by_email(db, email)
        if not user:
            logger.warning(f"User not found for email: {email}")
            return None
        
        if not user.is_active:
            logger.warning(f"Inactive user attempted WebSocket connection: {email}")
            return None
        
        return {
            "id": user.id,
            "email": user.email,
            "role": user.role
        }
        
    except Exception as e:
        logger.error(f"WebSocket authentication error: {e}")
        return None


async def handle_websocket_connection(
    websocket: WebSocket,
    topic: str,
    token: Optional[str] = None
):
    """
    Generic WebSocket connection handler
    
    Args:
        websocket: WebSocket connection
        topic: Subscription topic (e.g., "model:123", "system", "alerts")
        token: Optional JWT token for authentication
    """
    ws_manager = get_ws_manager()
    connection_id = None
    
    try:
        # Authenticate user
        user_info = None
        if token:
            db = next(get_db())
            user_info = await authenticate_websocket(token, db)
            db.close()
            
            if not user_info:
                logger.warning(f"WebSocket authentication failed for topic: {topic}")
                await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Authentication failed")
                return
        
        # Connect to WebSocket manager
        connection_id = await ws_manager.connect(
            websocket,
            user_id=user_info["id"] if user_info else None,
            user_email=user_info["email"] if user_info else None
        )
        
        if not connection_id:
            logger.warning(f"WebSocket connection rejected (capacity limit) for topic: {topic}")
            return
        
        # Subscribe to topic
        await ws_manager.subscribe(connection_id, topic)
        logger.info(f"WebSocket subscribed to topic '{topic}': {connection_id}")
        
        # Keep connection alive and handle incoming messages
        while True:
            try:
                # Wait for messages from client (heartbeat, subscriptions, etc.)
                data = await websocket.receive_text()
                
                # Handle client messages
                if data == "ping":
                    await websocket.send_text("pong")
                    await ws_manager.update_last_ping(connection_id)
                    
                elif data.startswith("subscribe:"):
                    # Allow dynamic subscription to additional topics
                    new_topic = data.split(":", 1)[1]
                    await ws_manager.subscribe(connection_id, new_topic)
                    await websocket.send_json({
                        "type": "subscription_confirmed",
                        "topic": new_topic
                    })
                    
                elif data.startswith("unsubscribe:"):
                    # Allow unsubscribing from topics
                    old_topic = data.split(":", 1)[1]
                    await ws_manager.unsubscribe(connection_id, old_topic)
                    await websocket.send_json({
                        "type": "unsubscription_confirmed",
                        "topic": old_topic
                    })
                    
            except WebSocketDisconnect:
                logger.info(f"WebSocket disconnected: {connection_id}")
                break
            except Exception as e:
                logger.error(f"Error in WebSocket message loop: {e}")
                break
    
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected during setup: {connection_id}")
    
    except Exception as e:
        logger.error(f"WebSocket connection error: {e}")
    
    finally:
        # Clean up connection
        if connection_id:
            await ws_manager.disconnect(connection_id)


@router.websocket("/ws/models/{model_id}")
async def websocket_model_updates(
    websocket: WebSocket,
    model_id: int,
    token: Optional[str] = Query(None)
):
    """
    WebSocket endpoint for model-specific real-time updates
    
    Streams:
    - Prediction logs for this model
    - Drift calculations for this model
    - Risk score updates for this model
    - Fairness metrics for this model
    
    Authentication: JWT token via query parameter
    Example: ws://localhost:8000/api/ws/models/123?token=your_jwt_token
    """
    topic = f"model:{model_id}"
    await handle_websocket_connection(websocket, topic, token)


@router.websocket("/ws/system")
async def websocket_system_health(
    websocket: WebSocket,
    token: Optional[str] = Query(None)
):
    """
    WebSocket endpoint for system health updates
    
    Streams:
    - System health metrics (CPU, memory, predictions/sec)
    - Database performance
    - WebSocket connection count
    - Event bus queue size
    
    Authentication: Optional (public health data)
    Example: ws://localhost:8000/api/ws/system?token=your_jwt_token
    """
    topic = "system"
    await handle_websocket_connection(websocket, topic, token)


@router.websocket("/ws/alerts")
async def websocket_alerts(
    websocket: WebSocket,
    token: Optional[str] = Query(None)
):
    """
    WebSocket endpoint for real-time alert notifications
    
    Streams:
    - Alert triggers (drift, risk, fairness thresholds exceeded)
    - Alert severity levels (info, warning, critical)
    - Alert metadata (model, metric, threshold)
    
    Authentication: JWT token required
    Example: ws://localhost:8000/api/ws/alerts?token=your_jwt_token
    """
    topic = "alerts"
    await handle_websocket_connection(websocket, topic, token)


@router.websocket("/ws/predictions")
async def websocket_predictions(
    websocket: WebSocket,
    token: Optional[str] = Query(None)
):
    """
    WebSocket endpoint for all predictions stream
    
    Streams:
    - All prediction logs across all models
    - Real-time prediction feed
    - Prediction metadata (model, features, output)
    
    Authentication: JWT token required
    Example: ws://localhost:8000/api/ws/predictions?token=your_jwt_token
    """
    topic = "predictions"
    await handle_websocket_connection(websocket, topic, token)


@router.get("/ws/status")
async def websocket_status():
    """
    Get WebSocket server status
    
    Returns:
    - Active connections count
    - Total messages sent
    - Statistics
    """
    ws_manager = get_ws_manager()
    stats = ws_manager.get_stats()
    
    return {
        "status": "operational",
        "connections": {
            "active": stats["active_connections"],
            "total": stats["total_connections"],
            "max": stats["max_connections"]
        },
        "messages_sent": stats["total_messages_sent"],
        "topics": stats["active_topics"]
    }
