<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useUserStore } from '../../../../stores/user-store'

const router = useRouter()
const userStore = useUserStore()

const initials = userStore.userName
  .split(' ')
  .map((part) => part[0])
  .join('')
  .slice(0, 2)
  .toUpperCase()

const navigate = (name: string) => {
  router.push({ name })
}

const logout = () => {
  router.push({ name: 'login' })
}
</script>

<template>
  <VaDropdown placement="bottom-end" :offset="[0, 8]">
    <template #anchor>
      <button
        class="flex h-10 w-10 items-center justify-center rounded-full bg-primary text-sm font-bold text-white transition hover:opacity-80"
        aria-label="Kullanıcı menüsünü aç"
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
        Profilim
      </button>

      <button
        class="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm hover:bg-backgroundSecondary"
        @click="navigate('about')"
      >
        <VaIcon name="mso-info" />
        HireFlow Hakkında
      </button>

      <button
        class="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm hover:bg-backgroundSecondary"
        @click="navigate('settings')"
      >
        <VaIcon name="mso-settings" />
        Ayarlar
      </button>

      <div class="my-1 border-t border-gray-200"></div>

      <button
        class="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm text-danger hover:bg-backgroundSecondary"
        @click="logout"
      >
        <VaIcon name="mso-logout" />
        Çıkış Yap
      </button>
    </VaDropdownContent>
  </VaDropdown>
</template>
