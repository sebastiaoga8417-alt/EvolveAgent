<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import EventRow from './EventRow.vue'
import type { Event } from '../composables/useWebSocket'

const props = defineProps<{
  events: Event[]
  isConnected: boolean
}>()

const streamContainer = ref<HTMLElement | null>(null)
const autoScroll = ref(true)

// Auto-scroll to bottom when new events arrive
watch(() => props.events.length, async () => {
  if (autoScroll.value && streamContainer.value) {
    await nextTick()
    streamContainer.value.scrollTop = streamContainer.value.scrollHeight
  }
})

// Check if user is near bottom to enable/disable auto-scroll
const handleScroll = () => {
  if (!streamContainer.value) return

  const { scrollTop, scrollHeight, clientHeight } = streamContainer.value
  const isNearBottom = scrollHeight - scrollTop - clientHeight < 100

  autoScroll.value = isNearBottom
}
</script>

<template>
  <div class="flex flex-col h-full">
    <!-- Header -->
    <div class="bg-gray-800 border-b border-gray-700 p-4">
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-white mb-1">
            🔭 Agent Event Stream
          </h1>
          <p class="text-gray-400 text-sm">
            Real-time observability for Claude Code agents
          </p>
        </div>

        <!-- Connection status -->
        <div class="flex items-center gap-2">
          <div
            :class="[
              'w-3 h-3 rounded-full',
              isConnected ? 'bg-green-500 animate-pulse' : 'bg-red-500'
            ]"
          />
          <span :class="['text-sm font-medium', isConnected ? 'text-green-400' : 'text-red-400']">
            {{ isConnected ? 'Connected' : 'Disconnected' }}
          </span>
        </div>
      </div>
    </div>

    <!-- Event stream -->
    <div
      ref="streamContainer"
      class="flex-1 overflow-y-auto bg-gray-900 p-4"
      @scroll="handleScroll"
    >
      <div v-if="events.length === 0" class="text-center text-gray-500 mt-12">
        <div class="text-6xl mb-4">👋</div>
        <p class="text-xl mb-2">No events yet</p>
        <p class="text-sm">Waiting for agent activity...</p>
      </div>

      <div v-else class="max-w-6xl mx-auto">
        <EventRow
          v-for="event in events"
          :key="event.id"
          :event="event"
        />
      </div>
    </div>

    <!-- Footer with event count -->
    <div class="bg-gray-800 border-t border-gray-700 px-4 py-2">
      <div class="flex items-center justify-between text-sm text-gray-400">
        <span>{{ events.length }} events in buffer</span>
        <span v-if="!autoScroll" class="text-yellow-400">
          ⚠️ Auto-scroll paused (scroll to bottom to resume)
        </span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.animate-pulse {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}
</style>
