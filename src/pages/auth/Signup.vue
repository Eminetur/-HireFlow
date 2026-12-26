<script setup lang="ts">
import { reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useForm, useToast } from 'vuestic-ui'
import { validators } from '../../services/utils'

const router = useRouter()
const { validate } = useForm('form')
const { init } = useToast()

const form = reactive({
  name: '',
  email: '',
  password: '',
  confirmPassword: '',
})

const submit = () => {
  if (!validate()) return

  if (form.password !== form.confirmPassword) {
    init({ message: 'Şifreler birbiriyle eşleşmiyor.', color: 'danger' })
    return
  }

  init({ message: 'Demo kayıt işlemi tamamlandı.', color: 'success' })
  router.push({ name: 'dashboard' })
}
</script>

<template>
  <div class="mx-auto flex min-h-[75vh] max-w-xl items-center justify-center">
    <div class="w-full rounded-2xl bg-backgroundSecondary p-6 shadow-lg sm:p-10">
      <div class="mb-8 text-center">
        <div
          class="mx-auto flex h-14 w-14 items-center justify-center rounded-xl bg-primary text-2xl font-bold text-white"
        >
          H
        </div>
        <h1 class="mt-5 text-3xl font-bold">HireFlow'a Katılın</h1>
        <p class="mt-2 text-sm text-secondary">Hesabınızı oluşturun ve işe alım süreçlerinizi yönetin.</p>
      </div>

      <VaForm ref="form" class="space-y-4" @submit.prevent="submit">
        <VaInput v-model="form.name" label="Ad Soyad" placeholder="Adınız Soyadınız" :rules="[validators.required]" />
        <VaInput
          v-model="form.email"
          label="E-posta"
          placeholder="ornek@sirket.com"
          type="email"
          :rules="[validators.required, validators.email]"
        />
        <VaInput
          v-model="form.password"
          label="Şifre"
          type="password"
          placeholder="Şifrenizi oluşturun"
          :rules="[validators.required]"
        />
        <VaInput
          v-model="form.confirmPassword"
          label="Şifre Tekrarı"
          type="password"
          placeholder="Şifrenizi tekrar girin"
          :rules="[validators.required]"
        />

        <VaButton type="submit" block size="large">Hesap Oluştur</VaButton>
      </VaForm>

      <p class="mt-6 text-center text-sm text-secondary">
        Zaten hesabınız var mı?
        <RouterLink :to="{ name: 'login' }" class="font-semibold text-primary">Giriş Yap</RouterLink>
      </p>
    </div>
  </div>
</template>
