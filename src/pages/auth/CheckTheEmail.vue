<script setup lang="ts">
import { useRouter } from 'vue-router'
const router = useRouter()
</script>

<template>
  <div class="mx-auto flex min-h-[75vh] max-w-lg items-center justify-center">
    <div class="w-full rounded-2xl bg-backgroundSecondary p-8 text-center shadow-lg sm:p-10">
      <div class="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-success/10">
        <VaIcon name="mso-mark-email-read" color="success" size="36px" />
      </div>

      <h1 class="mt-6 text-3xl font-bold">E-postanızı kontrol edin</h1>
      <p class="mt-4 leading-7 text-secondary">
        Şifre yenileme talebiniz alındı. Gerçek e-posta gönderimi henüz etkin değil. Backend entegrasyonunda bu adım
        tamamlanacaktır.
      </p>

      <VaButton class="mt-8 w-full" @click="router.push({ name: 'login' })"> Giriş Ekranına Dön </VaButton>
    </div>
  </div>
</template>
