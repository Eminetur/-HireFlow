<template>
  <div class="flex flex-col rounded-lg bg-backgroundSecondary p-4">
    <h3 class="h3 mb-6">{{ t('notificationSettings.title') }}</h3>
    <div v-for="(notification, key) in notifications" :key="key" class="group">
      <div class="flex items-center justify-between overflow-x-hidden">
        <p class="text-regularLarge">
          {{ t(`notificationSettings.types.${key}`) }}
        </p>
        <VaSwitch v-model="notification.isEnabled" size="small" />
      </div>
      <VaDivider class="py-4 group-last:hidden" />
    </div>
  </div>
</template>

<script lang="ts" setup>
import { useI18n } from 'vue-i18n'
import { useNotificationsStore } from '../../../stores/notifications'

const { t } = useI18n()
const { notifications } = useNotificationsStore()
</script>
