<template>
  <div class="flex flex-col gap-6">
    <div>
      <h1 class="page-title">{{ t('settingsPage.title') }}</h1>
      <p class="text-sm text-gray-500 dark:text-gray-400">
        {{ t('settingsPage.description') }}
      </p>
    </div>

    <section class="flex flex-col gap-4 rounded-lg bg-backgroundSecondary p-5">
      <div>
        <h3 class="text-lg font-semibold">{{ t('settingsPage.appearance') }}</h3>
        <p class="mt-1 text-sm text-gray-500">{{ t('settingsPage.appearanceDescription') }}</p>
      </div>
      <ThemeSwitcher />
    </section>

    <section class="flex flex-col gap-4 rounded-lg bg-backgroundSecondary p-5">
      <div>
        <h3 class="text-lg font-semibold">{{ t('settingsPage.generalPreferences') }}</h3>
        <p class="mt-1 text-sm text-gray-500">{{ t('settingsPage.languageDescription') }}</p>
      </div>
      <LanguageSwitcher />
    </section>

    <section class="flex flex-col gap-4 rounded-lg bg-backgroundSecondary p-5">
      <div>
        <h3 class="text-lg font-semibold">{{ t('settingsPage.notifications') }}</h3>
        <p class="text-sm text-gray-500">{{ t('settingsPage.notificationsDescription') }}</p>
      </div>
      <Notifications />
    </section>
  </div>
</template>

<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import LanguageSwitcher from './language-switcher/LanguageSwitcher.vue'
import ThemeSwitcher from './theme-switcher/ThemeSwitcher.vue'
import Notifications from './notifications/Notifications.vue'

const { t } = useI18n()
</script>
