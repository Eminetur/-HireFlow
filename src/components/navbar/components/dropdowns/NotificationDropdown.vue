<template>
  <VaDropdown :offset="[13, 0]" class="notification-dropdown" stick-to-edges :close-on-content-click="false">
    <template #anchor>
      <VaButton preset="secondary" color="textPrimary">
        <VaIconNotification class="notification-dropdown__icon" />
      </VaButton>
    </template>

    <VaDropdownContent class="h-full sm:max-w-[420px] sm:h-auto">
      <section class="p-6 text-center">
        <VaIconNotification class="notification-dropdown__empty-icon mb-3" />
        <p class="text-sm text-secondary">
          {{ t('notifications.empty') }}
        </p>
      </section>
    </VaDropdownContent>
  </VaDropdown>
</template>

<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import VaIconNotification from '../../../icons/VaIconNotification.vue'

const { t } = useI18n()
</script>

<style lang="scss" scoped>
.notification-dropdown {
  cursor: pointer;

  .notification-dropdown__icon {
    position: relative;
    display: flex;
    align-items: center;
  }

  .notification-dropdown__empty-icon {
    font-size: 1.8rem;
    opacity: 0.5;
  }

  .va-dropdown__anchor {
    display: inline-block;
  }
}
</style>
