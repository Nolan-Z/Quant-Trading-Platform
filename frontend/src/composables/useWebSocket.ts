import { ref, onUnmounted } from "vue";

const WS_CONFIG = {
  heartbeatInterval: 30_000,
  heartbeatTimeout: 10_000,
  maxMissedPongs: 3,
  reconnectDelays: [1000, 2000, 5000, 10000, 30000],
};

export function useWebSocket(clientId?: string) {
  const data = ref<any>(null);
  const connected = ref(false);
  const reconnectCount = ref(0);
  const lastEvent = ref<any>(null);

  const id = clientId || `client_${Date.now()}`;
  let ws: WebSocket | null = null;
  let heartbeatTimer: ReturnType<typeof setInterval> | null = null;
  let missedPongs = 0;

  function connect() {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const url = `${protocol}//${window.location.host}/ws/${id}`;
    ws = new WebSocket(url);

    ws.onopen = () => {
      connected.value = true;
      reconnectCount.value = 0;
      missedPongs = 0;
      startHeartbeat();
    };

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        if (msg.type === "ping") {
          ws?.send(JSON.stringify({ type: "pong" }));
          missedPongs = 0;
          return;
        }
        data.value = msg;
        lastEvent.value = msg;
      } catch {
        data.value = event.data;
      }
    };

    ws.onclose = () => {
      connected.value = false;
      stopHeartbeat();
      scheduleReconnect();
    };

    ws.onerror = () => ws?.close();
  }

  function startHeartbeat() {
    heartbeatTimer = setInterval(() => {
      if (ws?.readyState === WebSocket.OPEN) {
        missedPongs++;
        if (missedPongs > WS_CONFIG.maxMissedPongs) {
          ws.close();
        }
      }
    }, WS_CONFIG.heartbeatInterval);
  }

  function stopHeartbeat() {
    if (heartbeatTimer) {
      clearInterval(heartbeatTimer);
      heartbeatTimer = null;
    }
  }

  function scheduleReconnect() {
    const delay = WS_CONFIG.reconnectDelays[
      Math.min(reconnectCount.value, WS_CONFIG.reconnectDelays.length - 1)
    ];
    reconnectCount.value++;
    setTimeout(connect, delay);
  }

  function disconnect() {
    stopHeartbeat();
    ws?.close();
  }

  connect();
  onUnmounted(disconnect);

  return { data, connected, reconnectCount, lastEvent, disconnect };
}
