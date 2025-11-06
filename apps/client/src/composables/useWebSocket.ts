import { ref, onMounted, onUnmounted, type Ref } from 'vue'

export interface Event {
  id: number
  source_app: string
  session_id: string
  hook_event_type: string
  payload: string
  chat?: string
  summary?: string
  timestamp: number
}

const WS_URL = 'ws://localhost:4000/stream'
const MAX_EVENTS = 200 // Keep only last 200 events in memory

export function useWebSocket() {
  const events: Ref<Event[]> = ref([])
  const isConnected = ref(false)
  const error = ref<string | null>(null)

  let ws: WebSocket | null = null
  let reconnectTimeout: number | null = null

  const connect = () => {
    try {
      ws = new WebSocket(WS_URL)

      ws.onopen = () => {
        console.log('🔌 Connected to observability server')
        isConnected.value = true
        error.value = null
      }

      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data)

          if (message.type === 'initial') {
            // Initial load of recent events
            events.value = message.data.reverse() // Reverse to show oldest first
            console.log(`📦 Received ${message.data.length} initial events`)
          } else if (message.type === 'event') {
            // New event - add to the end (most recent)
            events.value.push(message.data)

            // Limit the array size to prevent memory issues
            if (events.value.length > MAX_EVENTS) {
              events.value = events.value.slice(-MAX_EVENTS)
            }
          }
        } catch (err) {
          console.error('Error parsing WebSocket message:', err)
        }
      }

      ws.onerror = (err) => {
        console.error('WebSocket error:', err)
        error.value = 'WebSocket connection error'
      }

      ws.onclose = () => {
        console.log('🔌 Disconnected from observability server')
        isConnected.value = false

        // Attempt to reconnect after 3 seconds
        reconnectTimeout = window.setTimeout(() => {
          console.log('🔄 Attempting to reconnect...')
          connect()
        }, 3000)
      }
    } catch (err) {
      console.error('Error creating WebSocket:', err)
      error.value = 'Failed to connect to server'
    }
  }

  const disconnect = () => {
    if (reconnectTimeout) {
      clearTimeout(reconnectTimeout)
      reconnectTimeout = null
    }

    if (ws) {
      ws.close()
      ws = null
    }
  }

  onMounted(() => {
    connect()
  })

  onUnmounted(() => {
    disconnect()
  })

  return {
    events,
    isConnected,
    error,
    reconnect: connect,
  }
}
