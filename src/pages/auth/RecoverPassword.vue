<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useForm, useToast } from 'vuestic-ui'
import { validators } from '../../services/utils'

const email = ref('')
const router = useRouter()
const { validate } = useForm('form')
const { init } = useToast()

const submit = () => {
  if (!validate()) return
  init({ message: 'E-posta gönderim işlemi demo modunda tamamlandı.', color: 'success' })
  router.push({ name: 'recover-password-email' })
}
</script>

<template>
  <div class="mx-auto flex min-h-[75vh] max-w-lg items-center justify-center">
    <div class="w-full rounded-2xl bg-backgroundSecondary p-6 shadow-lg sm:p-10">
      <div class="mb-8 text-center">
        <div class="mx-auto flex h-14 w-14 items-center justify-center rounded-xl bg-primary text-white">
          <VaIcon name="mso-lock-reset" size="30px" />
        </div>
        <h1 class="mt-5 text-3xl font-bold">Şifrenizi mi unuttunuz?</h1>
        <p class="mt-3 text-sm leading-6 text-secondary">
          Hesabınıza bağlı e-posta adresini girin. Şifre yenileme süreci hakkında bilgilendirme ekranına
          yönlendirileceksiniz.
        </p>
      </div>

      <VaForm ref="form" class="space-y-5" @submit.prevent="submit">
        <VaInput
          v-model="email"
          label="E-posta adresi"
          placeholder="ornek@sirket.com"
          type="email"
          :rules="[validators.required, validators.email]"
        />
        <VaButton type="submit" block size="large">Devam Et</VaButton>
      </VaForm>

      <RouterLink
        :to="{ name: 'login' }"
        class="mt-6 flex items-center justify-center gap-2 text-sm font-semibold text-primary"
      >
        <VaIcon name="mso-arrow-back" />
        Giriş ekranına dön
      </RouterLink>
    </div>
  </div>
</template>
