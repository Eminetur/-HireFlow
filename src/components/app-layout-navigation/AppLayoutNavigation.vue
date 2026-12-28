<template>
  <div class="flex min-h-10 items-center gap-3">
    <VaIconMenuCollapsed
      class="shrink-0 cursor-pointer"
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
import { useI18n } from 'vue-i18n'
import { storeToRefs } from 'pinia'
import VaIconMenuCollapsed from '../icons/VaIconMenuCollapsed.vue'
import { useGlobalStore } from '../../stores/global-store'

const { isSidebarMinimized } = storeToRefs(useGlobalStore())
const route = useRoute()
const { getColor } = useColors()
const { t } = useI18n()

const collapseIconColor = computed(() => getColor('secondary'))

const pageTitle = computed(() => {
  const title = route.meta.title
  return typeof title === 'string' ? t(title) : 'HireFlow'
})
</script>

<style lang="scss" scoped>
.x-flip {
  transform: scaleX(-100%);
}
</style>
