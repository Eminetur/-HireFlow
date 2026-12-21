<template>
  <div class="flex items-center gap-3 min-h-10">
    <VaIconMenuCollapsed
      class="cursor-pointer shrink-0"
      :class="{ 'x-flip': !isSidebarMinimized }"
      :color="collapseIconColor"
      @click="isSidebarMinimized = !isSidebarMinimized"
    />
    <h2 class="text-lg font-semibold text-gray-800 dark:text-white">
      {{ pageTitle }}
    </h2>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useColors } from 'vuestic-ui'
import { storeToRefs } from 'pinia'
import VaIconMenuCollapsed from '../icons/VaIconMenuCollapsed.vue'
import { useGlobalStore } from '../../stores/global-store'

const { isSidebarMinimized } = storeToRefs(useGlobalStore())
const route = useRoute()
const { getColor } = useColors()

const collapseIconColor = computed(() => getColor('secondary'))

const pageTitle = computed(() => {
  if (typeof route.meta.title === 'string') return route.meta.title

  const titles: Record<string, string> = {
    dashboard: 'Genel Bakış',
    profile: 'Profilim',
    about: 'HireFlow Hakkında',
    settings: 'Ayarlar',
  }

  return titles[String(route.name)] || 'HireFlow'
})
</script>

<style lang="scss" scoped>
.x-flip {
  transform: scaleX(-100%);
}
</style>
