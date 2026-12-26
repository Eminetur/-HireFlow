<script setup lang="ts">
withDefaults(
  defineProps<{
    height?: number
    start?: string
    end?: string
  }>(),
  {
    height: 36,
    start: '#6B7AFE',
    end: '#083CC6',
  },
)
</script>

<template>
  <div class="flex items-center gap-2.5" :style="{ height: `${height}px` }">
    <svg :height="height" :width="height" viewBox="0 0 48 48" fill="none">
      <defs>
        <linearGradient id="hireflow-gradient" x1="0" y1="0" x2="48" y2="48">
          <stop :stop-color="start" />
          <stop offset="1" :stop-color="end" />
        </linearGradient>
      </defs>
      <rect width="48" height="48" rx="14" fill="url(#hireflow-gradient)" />
      <path
        d="M13 12V36M13 24H27M27 12V36M27 24H35V36"
        stroke="white"
        stroke-width="4"
        stroke-linecap="round"
        stroke-linejoin="round"
      />
    </svg>
    <span class="text-xl font-bold tracking-tight text-primary">HireFlow</span>
  </div>
</template>
