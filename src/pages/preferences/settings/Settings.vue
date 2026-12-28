<template>
  <div class="flex flex-col md:flex-row md:items-center space-y-2 md:space-y-0 md:space-x-6 min-h-[36px] leading-5">
    <p class="font-bold w-[200px]">{{ t('preferences.name') }}</p>
    <div class="flex-1">
      <div class="max-w-[748px]">{{ store.userName }}</div>
    </div>
    <VaButton :style="buttonStyles" class="w-fit h-fit" preset="primary" @click="emits('openNameModal')">
      {{ t('preferences.edit') }}
    </VaButton>
  </div>

  <VaDivider />

  <div class="flex flex-col md:flex-row space-y-2 md:space-y-0 md:space-x-6 min-h-[36px] leading-5">
    <p class="font-bold w-[200px]">{{ t('preferences.email') }}</p>
    <div class="flex-1">
      <div class="max-w-[748px]">{{ store.email }}</div>
    </div>
  </div>

  <div class="flex flex-col md:flex-row space-y-2 md:space-y-0 md:space-x-6 min-h-[36px] leading-5">
    <p class="font-bold w-[200px]">{{ t('preferences.password') }}</p>
    <div class="flex-1">
      <div class="max-w-[748px]">•••••••••••••</div>
    </div>
    <VaButton :style="buttonStyles" class="w-fit h-fit" preset="primary" @click="emits('openResetPasswordModal')">
      {{ t('preferences.resetPassword') }}
    </VaButton>
  </div>

  <VaDivider />

  <div class="flex flex-col md:flex-row space-y-2 md:space-y-0 md:space-x-6 min-h-[36px] leading-5">
    <p class="font-bold w-[200px]">{{ t('preferences.twoFactor') }}</p>
    <div class="flex-1">
      <div class="max-w-[748px]">{{ twoFA.content }}</div>
    </div>
    <VaButton :style="buttonStyles" class="w-fit h-fit" preset="primary" :color="twoFA.color" @click="toggle2FA">
      {{ twoFA.button }}
    </VaButton>
  </div>

  <VaDivider />

  <div class="flex flex-col md:flex-row space-y-2 md:space-y-0 md:space-x-6 min-h-[36px] leading-5">
    <p class="font-bold w-[200px]">{{ t('preferences.emailSubscriptions') }}</p>
    <div class="flex-1">
      <div class="max-w-[748px]">
        <p>{{ t('preferences.emailSubscriptionsDescription') }}</p>
        <div class="flex space-x-1 w-fit">
          <RouterLink :to="{ name: 'settings' }" class="font-semibold text-primary">
            {{ t('preferences.notificationSettings') }}
          </RouterLink>
        </div>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useToast } from 'vuestic-ui'
import { useUserStore } from '../../../stores/user-store'
import { buttonStyles } from '../styles'

const store = useUserStore()
const { t } = useI18n()
const { init } = useToast()

const toastMessage = computed(() =>
  store.is2FAEnabled ? t('preferences.twoFactorEnabledToast') : t('preferences.twoFactorDisabledToast'),
)

const twoFA = computed(() => {
  if (store.is2FAEnabled) {
    return {
      color: 'danger',
      button: t('preferences.disableTwoFactor'),
      content: t('preferences.twoFactorEnabled'),
    }
  }

  return {
    color: 'primary',
    button: t('preferences.enableTwoFactor'),
    content: t('preferences.twoFactorDisabled'),
  }
})

const toggle2FA = () => {
  store.toggle2FA()
  init({ message: toastMessage.value, color: 'success' })
}

const emits = defineEmits(['openNameModal', 'openResetPasswordModal'])
</script>
