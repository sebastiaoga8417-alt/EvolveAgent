<script setup lang="ts">
import { computed } from 'vue'
import type { Event } from '../composables/useWebSocket'

const props = defineProps<{
  event: Event
}>()

// Generate a consistent color based on session_id
const sessionColor = computed(() => {
  let hash = 0
  for (let i = 0; i < props.event.session_id.length; i++) {
    hash = props.event.session_id.charCodeAt(i) + ((hash << 5) - hash)
  }

  const colors = [
    'rgb(0, 217, 255)',   // neon blue
    'rgb(176, 38, 255)',  // neon purple
    'rgb(57, 255, 20)',   // neon green
    'rgb(255, 16, 240)',  // neon pink
    'rgb(255, 195, 0)',   // neon yellow
    'rgb(255, 69, 0)',    // neon orange
  ]

  return colors[Math.abs(hash) % colors.length]
})

// Get badge color based on event type
const badgeColor = computed(() => {
  const type = props.event.hook_event_type.toLowerCase()

  if (type.includes('tool')) return 'bg-blue-500'
  if (type.includes('notification')) return 'bg-yellow-500'
  if (type.includes('stop') || type.includes('error')) return 'bg-red-500'
  if (type.includes('start') || type.includes('init')) return 'bg-green-500'

  return 'bg-gray-500'
})

// Format timestamp
const formattedTime = computed(() => {
  const date = new Date(props.event.timestamp)
  return date.toLocaleTimeString('en-US', {
    hour12: false,
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
})

// Truncate session ID for display
const shortSessionId = computed(() => {
  return props.event.session_id.substring(0, 8)
})
</script>

<template>
  <div
    class="border-l-4 bg-gray-800 p-4 mb-2 rounded-r-lg hover:bg-gray-750 transition-colors"
    :style="{ borderLeftColor: sessionColor }"
  >
    <div class="flex items-start justify-between gap-4">
      <!-- Left side: Main content -->
      <div class="flex-1 min-w-0">
        <!-- Header with source and session -->
        <div class="flex items-center gap-2 mb-2 flex-wrap">
          <span class="text-xs font-mono text-gray-400">
            {{ formattedTime }}
          </span>
          <span class="text-sm font-semibold text-white">
            {{ event.source_app }}
          </span>
          <span
            class="text-xs font-mono px-2 py-0.5 rounded"
            :style="{
              backgroundColor: sessionColor + '20',
              color: sessionColor
            }"
          >
            {{ shortSessionId }}
          </span>
        </div>

        <!-- Summary or event type -->
        <div class="text-gray-200 text-sm mb-2">
          {{ event.summary || 'No summary available' }}
        </div>
      </div>

      <!-- Right side: Event type badge -->
      <div>
        <span
          :class="[badgeColor, 'text-xs font-semibold px-3 py-1 rounded-full text-white whitespace-nowrap']"
        >
          {{ event.hook_event_type }}
        </span>
      </div>
    </div>
  </div>
</template>
