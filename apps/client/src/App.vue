<script setup lang="ts">
import EventStream from './components/EventStream.vue'
import { useWebSocket } from './composables/useWebSocket'

const { events, isConnected, error } = useWebSocket()
</script>

<template>
  <div class="h-screen w-screen bg-gray-900 flex flex-col">
    <!-- Error banner -->
    <div
      v-if="error"
      class="bg-red-500 text-white px-4 py-2 text-center text-sm"
    >
      ⚠️ {{ error }}
    </div>

    <!-- Main content -->
    <div class="flex-1 overflow-hidden">
      <EventStream :events="events" :is-connected="isConnected" />
    </div>
  </div>
</template>

<style>
#app {
  width: 100%;
  height: 100%;
}
</style>
