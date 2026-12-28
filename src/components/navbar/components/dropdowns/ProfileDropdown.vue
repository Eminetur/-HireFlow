<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '../../../../stores/user-store'
import { logout as clearAuthSession } from '../../../../services/auth'

const router = useRouter()
const userStore = useUserStore()
const { t } = useI18n()

const initials = userStore.userName
  .split(' ')
  .map((part) => part[0])
  .join('')
  .slice(0, 2)
  .toUpperCase()

const navigate = (name: string) => {
  router.push({ name })
}

const handleLogout = async () => {
  clearAuthSession()
  await router.replace({ name: 'login' })
}
</script>

<template>
  <VaDropdown placement="bottom-end" :offset="[0, 8]">
    <template #anchor>
      <button
        class="flex h-10 w-10 items-center justify-center rounded-full bg-primary text-sm font-bold text-white transition hover:opacity-80"
        :aria-label="t('profileMenu.open')"
      >
        {{ initials }}
      </button>
    </template>

    <VaDropdownContent class="w-60 p-2">
      <div class="border-b border-gray-200 px-3 py-3">
        <p class="font-semibold">{{ userStore.userName }}</p>
        <p class="mt-1 text-xs text-secondary">{{ userStore.email }}</p>
      </div>

      <button
        class="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm hover:bg-backgroundSecondary"
        @click="navigate('profile')"
      >
        <VaIcon name="mso-person" />
        {{ t('profileMenu.profile') }}
      </button>

      <button
        class="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm hover:bg-backgroundSecondary"
        @click="navigate('about')"
      >
        <VaIcon name="mso-info" />
        {{ t('profileMenu.about') }}
      </button>

      <button
        class="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm hover:bg-backgroundSecondary"
        @click="navigate('settings')"
      >
        <VaIcon name="mso-settings" />
        {{ t('profileMenu.settings') }}
      </button>

      <div class="my-1 border-t border-gray-200"></div>

      <button
        class="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm text-danger hover:bg-backgroundSecondary"
        @click="handleLogout"
      >
        <VaIcon name="mso-logout" />
        {{ t('profileMenu.logout') }}
      </button>
    </VaDropdownContent>
  </VaDropdown>
</template>
