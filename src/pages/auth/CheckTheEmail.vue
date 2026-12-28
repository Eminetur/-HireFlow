<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
const router = useRouter()
</script>

<template>
  <div class="mx-auto flex min-h-[75vh] max-w-lg items-center justify-center">
    <div class="w-full rounded-2xl bg-backgroundSecondary p-8 text-center shadow-lg sm:p-10">
      <div class="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-success/10">
        <VaIcon name="mso-mark-email-read" color="success" size="36px" />
      </div>
      <h1 class="mt-6 text-3xl font-bold">{{ t('checkEmailPage.title') }}</h1>
      <p class="mt-4 leading-7 text-secondary">{{ t('checkEmailPage.description') }}</p>
      <VaButton class="mt-8 w-full" @click="router.push({ name: 'login' })">
        {{ t('checkEmailPage.back') }}
      </VaButton>
    </div>
  </div>
</template>
