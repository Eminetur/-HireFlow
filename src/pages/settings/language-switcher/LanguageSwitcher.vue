<template>
  <div class="flex items-center justify-between gap-4">
    <div>
      <p class="font-medium">{{ t('user.language') }}</p>
      <p class="text-sm text-gray-500">
        {{ t('settingsPage.languageHelp') }}
      </p>
    </div>

    <select
      v-model="selectedLocale"
      class="rounded-md border border-gray-300 bg-backgroundPrimary px-3 py-2 text-sm dark:border-gray-700"
      :aria-label="t('settingsPage.languageAria')"
    >
      <option value="tr">Türkçe</option>
      <option value="gb">English</option>
    </select>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

const { locale, t } = useI18n()

const selectedLocale = computed({
  get: () => locale.value,
  set: (value: string) => {
    locale.value = value
    localStorage.setItem('hireflow_locale', value)
  },
})
</script>
