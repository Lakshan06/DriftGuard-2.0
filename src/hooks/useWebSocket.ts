/**
 * WebSocket Hook for Real-Time Updates
 * 
 * Manages WebSocket connection lifecycle and message handling.
 * Features:
 * - Auto-reconnect with exponential backoff
 * - JWT authentication
 * - Heartbeat/ping-pong
 * - Topic subscription management
 */

import { useEffect, useRef, useState, useCallback } from 'react';

export interface WebSocketMessage {
  type: string;
  model_id?: number;
  timestamp: string;
  [key: string]: any;
}

export interface UseWebSocketOptions {
  url: string;
  enabled?: boolean;
  reconnect?: boolean;
  reconnectInterval?: number;
  maxReconnectAttempts?: number;
  onMessage?: (message: WebSocketMessage) => void;
  onConnect?: () => void;
  onDisconnect?: () => void;
  onError?: (error: Event) => void;
}

export interface WebSocketState {
  connected: boolean;
  connecting: boolean;
  error: string | null;
  reconnectAttempt: number;
}

/**
 * Custom hook for WebSocket connection
 */
export function useWebSocket(options: UseWebSocketOptions) {
  const {
    url,
    enabled = true,
    reconnect = true,
    reconnectInterval = 3000,
    maxReconnectAttempts = 10,
    onMessage,
    onConnect,
    onDisconnect,
    onError,
  } = options;

  const [state, setState] = useState<WebSocketState>({
    connected: false,
    connecting: false,
    error: null,
    reconnectAttempt: 0,
  });

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const heartbeatIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const mountedRef = useRef(true);

  const cleanup = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    if (heartbeatIntervalRef.current) {
      clearInterval(heartbeatIntervalRef.current);
      heartbeatIntervalRef.current = null;
    }
  }, []);

  const connect = useCallback(() => {
    if (!enabled || !mountedRef.current) return;

    cleanup();

    setState((prev) => ({ ...prev, connecting: true, error: null }));

    try {
      // Get auth token
      const token = localStorage.getItem('authToken');
      const wsUrl = token ? `${url}?token=${token}` : url;

      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        if (!mountedRef.current) return;

        console.log('WebSocket connected:', url);
        
        setState({
          connected: true,
          connecting: false,
          error: null,
          reconnectAttempt: 0,
        });

        // Start heartbeat
        heartbeatIntervalRef.current = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) {
            ws.send('ping');
          }
        }, 30000); // Every 30 seconds

        onConnect?.();
      };

      ws.onmessage = (event) => {
        if (!mountedRef.current) return;

        try {
          // Ignore ping/pong messages
          if (event.data === 'ping' || event.data === 'pong') {
            return;
          }

          const message: WebSocketMessage = JSON.parse(event.data);
          onMessage?.(message);
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error);
        }
      };

      ws.onerror = (error) => {
        if (!mountedRef.current) return;

        console.error('WebSocket error:', error);
        setState((prev) => ({
          ...prev,
          error: 'WebSocket connection error',
        }));
        onError?.(error);
      };

      ws.onclose = () => {
        if (!mountedRef.current) return;

        console.log('WebSocket disconnected');
        cleanup();

        setState((prev) => {
          const shouldReconnect =
            reconnect &&
            enabled &&
            prev.reconnectAttempt < maxReconnectAttempts;

          if (shouldReconnect) {
            const delay = Math.min(
              reconnectInterval * Math.pow(2, prev.reconnectAttempt),
              30000
            );

            console.log(
              `Reconnecting in ${delay}ms (attempt ${prev.reconnectAttempt + 1}/${maxReconnectAttempts})`
            );

            reconnectTimeoutRef.current = setTimeout(() => {
              connect();
            }, delay);
          }

          return {
            connected: false,
            connecting: shouldReconnect,
            error: shouldReconnect ? null : 'Connection closed',
            reconnectAttempt: shouldReconnect
              ? prev.reconnectAttempt + 1
              : prev.reconnectAttempt,
          };
        });

        onDisconnect?.();
      };
    } catch (error) {
      console.error('Failed to create WebSocket:', error);
      setState({
        connected: false,
        connecting: false,
        error: 'Failed to create WebSocket connection',
        reconnectAttempt: 0,
      });
    }
  }, [
    url,
    enabled,
    reconnect,
    reconnectInterval,
    maxReconnectAttempts,
    onMessage,
    onConnect,
    onDisconnect,
    onError,
    cleanup,
  ]);

  const disconnect = useCallback(() => {
    cleanup();
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    setState({
      connected: false,
      connecting: false,
      error: null,
      reconnectAttempt: 0,
    });
  }, [cleanup]);

  const send = useCallback((data: any) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(typeof data === 'string' ? data : JSON.stringify(data));
    } else {
      console.warn('WebSocket is not connected, cannot send message');
    }
  }, []);

  // Connect on mount if enabled
  useEffect(() => {
    mountedRef.current = true;
    
    if (enabled) {
      connect();
    }

    return () => {
      mountedRef.current = false;
      disconnect();
    };
  }, [enabled, connect, disconnect]);

  return {
    ...state,
    send,
    disconnect,
    reconnect: connect,
  };
}

/**
 * Hook for subscribing to specific model updates
 */
export function useModelWebSocket(modelId: number | null) {
  const [messages, setMessages] = useState<WebSocketMessage[]>([]);
  const [latestMessage, setLatestMessage] = useState<WebSocketMessage | null>(null);

  const handleMessage = useCallback((message: WebSocketMessage) => {
    setLatestMessage(message);
    setMessages((prev) => [message, ...prev].slice(0, 100)); // Keep last 100 messages
  }, []);

  const wsUrl = modelId
    ? `ws://localhost:8000/ws/models/${modelId}`
    : '';

  const ws = useWebSocket({
    url: wsUrl,
    enabled: !!modelId,
    onMessage: handleMessage,
  });

  const clearMessages = useCallback(() => {
    setMessages([]);
    setLatestMessage(null);
  }, []);

  return {
    ...ws,
    messages,
    latestMessage,
    clearMessages,
  };
}

/**
 * Hook for system-wide updates
 */
export function useSystemWebSocket() {
  const [systemHealth, setSystemHealth] = useState<any>(null);
  const [alerts, setAlerts] = useState<WebSocketMessage[]>([]);

  const handleMessage = useCallback((message: WebSocketMessage) => {
    if (message.type === 'system_health_update') {
      setSystemHealth(message);
    } else if (message.type === 'alert_triggered') {
      setAlerts((prev) => [message, ...prev].slice(0, 50));
    }
  }, []);

  const ws = useWebSocket({
    url: 'ws://localhost:8000/ws/system',
    enabled: true,
    onMessage: handleMessage,
  });

  const clearAlerts = useCallback(() => {
    setAlerts([]);
  }, []);

  return {
    ...ws,
    systemHealth,
    alerts,
    clearAlerts,
  };
}
