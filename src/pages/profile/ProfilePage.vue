<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '../../stores/user-store'

const { t } = useI18n()
const userStore = useUserStore()

const initials = computed(() =>
  userStore.userName
    .split(' ')
    .map((part) => part[0])
    .join('')
    .slice(0, 2)
    .toUpperCase(),
)
</script>

<template>
  <div class="space-y-6">
    <div>
      <h1 class="page-title">{{ t('profilePage.title') }}</h1>
      <p class="text-secondary">{{ t('profilePage.description') }}</p>
    </div>

    <div class="rounded-xl bg-backgroundSecondary p-6">
      <div class="flex flex-col items-center gap-4 sm:flex-row">
        <div class="flex h-20 w-20 items-center justify-center rounded-full bg-primary text-2xl font-bold text-white">
          {{ initials }}
        </div>
        <div class="text-center sm:text-left">
          <h2 class="text-xl font-semibold">{{ userStore.userName }}</h2>
          <p class="text-secondary">{{ userStore.email }}</p>
          <span class="mt-2 inline-block rounded-full bg-primary/10 px-3 py-1 text-xs font-semibold text-primary">
            {{ t('profilePage.administrator') }}
          </span>
        </div>
      </div>

      <div class="mt-8 grid gap-5 border-t border-gray-200 pt-6 sm:grid-cols-2">
        <div>
          <p class="text-sm text-secondary">{{ t('profilePage.fullName') }}</p>
          <p class="mt-1 font-semibold">{{ userStore.userName }}</p>
        </div>
        <div>
          <p class="text-sm text-secondary">{{ t('profilePage.email') }}</p>
          <p class="mt-1 font-semibold">{{ userStore.email }}</p>
        </div>
        <div>
          <p class="text-sm text-secondary">{{ t('profilePage.memberSince') }}</p>
          <p class="mt-1 font-semibold">{{ userStore.memberSince }}</p>
        </div>
        <div>
          <p class="text-sm text-secondary">{{ t('profilePage.twoFactor') }}</p>
          <p class="mt-1 font-semibold">
            {{ userStore.is2FAEnabled ? t('profilePage.enabled') : t('profilePage.disabled') }}
          </p>
        </div>
      </div>
    </div>
  </div>
</template>
