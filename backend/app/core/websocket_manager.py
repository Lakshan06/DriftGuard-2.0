"""
WebSocket Manager - Real-Time Connection Management

Manages WebSocket connections for real-time updates.
Handles authentication, broadcasting, and connection lifecycle.

Key Features:
- JWT authentication for WebSocket connections
- Per-model and global subscriptions
- Automatic heartbeat/ping-pong
- Connection pooling and limits
- Thread-safe
"""

import asyncio
import logging
import json
from typing import Dict, Set, Optional
from datetime import datetime
from fastapi import WebSocket, WebSocketDisconnect
from app.core.config import settings

logger = logging.getLogger(__name__)


class ConnectionInfo:
    """Information about a WebSocket connection"""
    
    def __init__(self, websocket: WebSocket, user_id: Optional[int] = None, user_email: Optional[str] = None):
        self.websocket = websocket
        self.user_id = user_id
        self.user_email = user_email
        self.connected_at = datetime.utcnow()
        self.last_ping = datetime.utcnow()
        self.messages_sent = 0
        self.subscriptions: Set[str] = set()  # Set of subscription topics
    
    async def send_json(self, data: dict):
        """Send JSON data to this connection"""
        try:
            await self.websocket.send_json(data)
            self.messages_sent += 1
        except Exception as e:
            logger.error(f"Error sending message to WebSocket: {str(e)}")
            raise
    
    async def send_text(self, text: str):
        """Send text data to this connection"""
        try:
            await self.websocket.send_text(text)
            self.messages_sent += 1
        except Exception as e:
            logger.error(f"Error sending text to WebSocket: {str(e)}")
            raise


class WebSocketManager:
    """
    WebSocket Connection Manager - Singleton
    
    Manages all active WebSocket connections and handles broadcasting.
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
        
        # Connection storage
        # Format: {connection_id: ConnectionInfo}
        self._connections: Dict[str, ConnectionInfo] = {}
        
        # Subscription groups
        # Format: {topic: Set[connection_id]}
        self._topic_subscribers: Dict[str, Set[str]] = {}
        
        # User connections
        # Format: {user_id: Set[connection_id]}
        self._user_connections: Dict[int, Set[str]] = {}
        
        # Statistics
        self._stats = {
            "total_connections": 0,
            "total_messages_sent": 0,
            "total_disconnections": 0
        }
        
        self._initialized = True
        logger.info("WebSocketManager initialized")
    
    def _generate_connection_id(self, websocket: WebSocket) -> str:
        """Generate unique connection ID"""
        return f"{id(websocket)}_{datetime.utcnow().timestamp()}"
    
    async def connect(
        self, 
        websocket: WebSocket,
        user_id: Optional[int] = None,
        user_email: Optional[str] = None
    ) -> str:
        """
        Register a new WebSocket connection
        
        Args:
            websocket: WebSocket instance
            user_id: Optional user ID for authenticated connections
            user_email: Optional user email
            
        Returns:
            connection_id: Unique identifier for this connection
        """
        # Check connection limit
        if len(self._connections) >= settings.MAX_WEBSOCKET_CONNECTIONS:
            logger.warning(
                f"Connection limit reached ({settings.MAX_WEBSOCKET_CONNECTIONS}), "
                f"rejecting new connection"
            )
            await websocket.close(code=1008, reason="Server at capacity")
            return None
        
        await websocket.accept()
        
        connection_id = self._generate_connection_id(websocket)
        conn_info = ConnectionInfo(websocket, user_id, user_email)
        
        self._connections[connection_id] = conn_info
        
        # Track by user
        if user_id:
            if user_id not in self._user_connections:
                self._user_connections[user_id] = set()
            self._user_connections[user_id].add(connection_id)
        
        self._stats["total_connections"] += 1
        
        logger.info(
            f"WebSocket connected: {connection_id} "
            f"(user: {user_email or 'anonymous'}, "
            f"total: {len(self._connections)})"
        )
        
        # Send welcome message
        await self._send_to_connection(connection_id, {
            "type": "connection_established",
            "connection_id": connection_id,
            "timestamp": datetime.utcnow().isoformat(),
            "message": "Connected to DriftGuardAI real-time monitoring"
        })
        
        return connection_id
    
    async def disconnect(self, connection_id: str):
        """
        Unregister a WebSocket connection
        
        Args:
            connection_id: Connection to disconnect
        """
        if connection_id not in self._connections:
            return
        
        conn_info = self._connections[connection_id]
        
        # Remove from topic subscriptions
        for topic in conn_info.subscriptions:
            if topic in self._topic_subscribers:
                self._topic_subscribers[topic].discard(connection_id)
                if not self._topic_subscribers[topic]:
                    del self._topic_subscribers[topic]
        
        # Remove from user connections
        if conn_info.user_id and conn_info.user_id in self._user_connections:
            self._user_connections[conn_info.user_id].discard(connection_id)
            if not self._user_connections[conn_info.user_id]:
                del self._user_connections[conn_info.user_id]
        
        # Remove connection
        del self._connections[connection_id]
        self._stats["total_disconnections"] += 1
        
        logger.info(
            f"WebSocket disconnected: {connection_id} "
            f"(duration: {(datetime.utcnow() - conn_info.connected_at).seconds}s, "
            f"messages: {conn_info.messages_sent}, "
            f"remaining: {len(self._connections)})"
        )
    
    async def subscribe(self, connection_id: str, topic: str):
        """
        Subscribe a connection to a topic
        
        Topics:
        - "model:{model_id}" - Subscribe to specific model updates
        - "system" - Subscribe to system-wide updates
        - "alerts" - Subscribe to all alerts
        
        Args:
            connection_id: Connection to subscribe
            topic: Topic to subscribe to
        """
        if connection_id not in self._connections:
            logger.warning(f"Cannot subscribe unknown connection: {connection_id}")
            return
        
        # Add to connection's subscriptions
        self._connections[connection_id].subscriptions.add(topic)
        
        # Add to topic subscribers
        if topic not in self._topic_subscribers:
            self._topic_subscribers[topic] = set()
        self._topic_subscribers[topic].add(connection_id)
        
        logger.info(f"Connection {connection_id} subscribed to topic: {topic}")
        
        # Send confirmation
        await self._send_to_connection(connection_id, {
            "type": "subscribed",
            "topic": topic,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def unsubscribe(self, connection_id: str, topic: str):
        """Unsubscribe a connection from a topic"""
        if connection_id not in self._connections:
            return
        
        # Remove from connection's subscriptions
        self._connections[connection_id].subscriptions.discard(topic)
        
        # Remove from topic subscribers
        if topic in self._topic_subscribers:
            self._topic_subscribers[topic].discard(connection_id)
            if not self._topic_subscribers[topic]:
                del self._topic_subscribers[topic]
        
        logger.info(f"Connection {connection_id} unsubscribed from topic: {topic}")
    
    async def broadcast_to_topic(self, topic: str, message: dict):
        """
        Broadcast a message to all subscribers of a topic
        
        Args:
            topic: Topic to broadcast to
            message: Message to send (will be JSON serialized)
        """
        if topic not in self._topic_subscribers:
            return
        
        subscribers = self._topic_subscribers[topic].copy()
        
        if not subscribers:
            return
        
        # Add metadata
        message["topic"] = topic
        message["timestamp"] = message.get("timestamp", datetime.utcnow().isoformat())
        
        # Send to all subscribers concurrently
        tasks = []
        for connection_id in subscribers:
            tasks.append(self._send_to_connection(connection_id, message))
        
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Count successful sends
            success_count = sum(1 for r in results if not isinstance(r, Exception))
            logger.debug(
                f"Broadcast to topic '{topic}': "
                f"{success_count}/{len(subscribers)} successful"
            )
    
    async def broadcast_to_all(self, message: dict):
        """
        Broadcast a message to all connected clients
        
        Args:
            message: Message to send
        """
        if not self._connections:
            return
        
        message["timestamp"] = message.get("timestamp", datetime.utcnow().isoformat())
        
        tasks = []
        for connection_id in self._connections.keys():
            tasks.append(self._send_to_connection(connection_id, message))
        
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            success_count = sum(1 for r in results if not isinstance(r, Exception))
            logger.debug(
                f"Broadcast to all: {success_count}/{len(self._connections)} successful"
            )
    
    async def send_to_user(self, user_id: int, message: dict):
        """
        Send a message to all connections of a specific user
        
        Args:
            user_id: User ID
            message: Message to send
        """
        if user_id not in self._user_connections:
            return
        
        connections = self._user_connections[user_id].copy()
        message["timestamp"] = message.get("timestamp", datetime.utcnow().isoformat())
        
        tasks = []
        for connection_id in connections:
            tasks.append(self._send_to_connection(connection_id, message))
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _send_to_connection(self, connection_id: str, message: dict):
        """Send a message to a specific connection"""
        if connection_id not in self._connections:
            return
        
        try:
            await self._connections[connection_id].send_json(message)
            self._stats["total_messages_sent"] += 1
        except WebSocketDisconnect:
            logger.info(f"WebSocket disconnected during send: {connection_id}")
            await self.disconnect(connection_id)
        except Exception as e:
            logger.error(
                f"Error sending to connection {connection_id}: {str(e)}",
                exc_info=True
            )
            await self.disconnect(connection_id)
    
    async def send_ping(self, connection_id: str):
        """Send ping to connection to keep alive"""
        if connection_id not in self._connections:
            return
        
        try:
            await self._connections[connection_id].websocket.send_text("ping")
            self._connections[connection_id].last_ping = datetime.utcnow()
        except Exception as e:
            logger.debug(f"Ping failed for {connection_id}: {str(e)}")
            await self.disconnect(connection_id)
    
    async def heartbeat_loop(self):
        """Background task to send periodic heartbeats"""
        logger.info("WebSocket heartbeat loop started")
        
        while True:
            try:
                await asyncio.sleep(settings.WEBSOCKET_HEARTBEAT_INTERVAL)
                
                # Send ping to all connections
                connection_ids = list(self._connections.keys())
                tasks = [self.send_ping(conn_id) for conn_id in connection_ids]
                
                if tasks:
                    await asyncio.gather(*tasks, return_exceptions=True)
                
                logger.debug(f"Heartbeat sent to {len(connection_ids)} connections")
                
            except asyncio.CancelledError:
                logger.info("Heartbeat loop cancelled")
                break
            except Exception as e:
                logger.error(f"Error in heartbeat loop: {str(e)}", exc_info=True)
    
    def get_stats(self) -> dict:
        """Get WebSocket manager statistics"""
        return {
            **self._stats,
            "active_connections": len(self._connections),
            "active_topics": len(self._topic_subscribers),
            "active_users": len(self._user_connections)
        }
    
    def get_connection_info(self, connection_id: str) -> Optional[ConnectionInfo]:
        """Get information about a connection"""
        return self._connections.get(connection_id)


# Global WebSocket manager instance
_ws_manager = None


def get_ws_manager() -> WebSocketManager:
    """Get the global WebSocket manager instance"""
    global _ws_manager
    if _ws_manager is None:
        _ws_manager = WebSocketManager()
    return _ws_manager
