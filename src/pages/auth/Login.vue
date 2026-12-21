cd ~/Desktop/projelerim/HireFlow

cat > src/pages/auth/Login.vue <<'EOF'
<script lang="ts" setup>
import { reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useForm, useToast } from 'vuestic-ui'
import { validators } from '../../services/utils'

const { validate } = useForm('form')
const router = useRouter()
const { init } = useToast()

const formData = reactive({
  email: '',
  password: '',
  keepLoggedIn: true,
})

const submit = () => {
  if (!validate()) return

  init({
    message: 'HireFlow hesabınıza hoş geldiniz!',
    color: 'success',
  })

  router.push({ name: 'dashboard' })
}
</script>

<template>
  <div class="mx-auto flex min-h-[75vh] w-full max-w-5xl items-center justify-center">
    <div class="grid w-full overflow-hidden rounded-2xl bg-backgroundSecondary shadow-lg md:grid-cols-2">

      <div class="hidden flex-col justify-between bg-primary p-10 text-white md:flex">
        <div>
          <div class="flex items-center gap-3">
            <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-white/20 text-2xl font-bold">
              H
            </div>
            <span class="text-2xl font-bold">HireFlow</span>
          </div>

          <div class="mt-20">
            <h1 class="text-4xl font-bold leading-tight">
              Doğru yeteneği,<br />
              doğru fırsatla<br />
              buluşturun.
            </h1>
            <p class="mt-6 max-w-sm leading-7 text-white/80">
              İşe alım süreçlerinizi tek platformdan yönetin.
              Adayları takip edin, mülakatları planlayın ve
              ekibinizle birlikte daha iyi kararlar alın.
            </p>
          </div>
        </div>

        <div class="text-sm text-white/70">
          Smart Recruitment & Applicant Tracking System
          <p class="mt-2">© 2026 HireFlow</p>
        </div>
      </div>

      <div class="flex flex-col justify-center p-6 sm:p-10">
        <div class="mb-8 md:hidden">
          <div class="flex items-center gap-3">
            <div class="flex h-11 w-11 items-center justify-center rounded-xl bg-primary text-xl font-bold text-white">
              H
            </div>
            <span class="text-2xl font-bold">HireFlow</span>
          </div>
        </div>

        <div class="mb-8">
          <p class="text-sm font-semibold uppercase tracking-wider text-primary">
            Hoş geldiniz
          </p>
          <h2 class="mt-2 text-3xl font-bold">Hesabınıza giriş yapın</h2>
          <p class="mt-3 text-sm leading-6 text-secondary">
            Devam etmek için hesap bilgilerinizi girin.
          </p>
        </div>

        <VaForm ref="form" class="space-y-5" @submit.prevent="submit">
          <VaInput
            v-model="formData.email"
            :rules="[validators.required, validators.email]"
            label="E-posta adresi"
            placeholder="ornek@sirket.com"
            type="email"
            class="w-full"
          >
            <template #prependInner>
              <VaIcon name="mso-mail" color="secondary" />
            </template>
          </VaInput>

          <VaValue v-slot="isPasswordVisible" :default-value="false">
            <VaInput
              v-model="formData.password"
              :rules="[validators.required]"
              :type="isPasswordVisible.value ? 'text' : 'password'"
              label="Şifre"
              placeholder="Şifrenizi girin"
              class="w-full"
            >
              <template #prependInner>
                <VaIcon name="mso-lock" color="secondary" />
              </template>
              <template #appendInner>
                <VaIcon
                  :name="isPasswordVisible.value ? 'mso-visibility-off' : 'mso-visibility'"
                  class="cursor-pointer"
                  color="secondary"
                  @click="isPasswordVisible.value = !isPasswordVisible.value"
                />
              </template>
            </VaInput>
          </VaValue>

          <div class="flex flex-wrap items-center justify-between gap-3">
            <VaCheckbox v-model="formData.keepLoggedIn" label="Beni hatırla" />
            <RouterLink
              :to="{ name: 'recover-password' }"
              class="text-sm font-semibold text-primary hover:underline"
            >
              Şifremi unuttum
            </RouterLink>
          </div>

          <VaButton type="submit" class="w-full" size="large">
            Giriş Yap
            <VaIcon name="mso-arrow-forward" class="ml-2" />
          </VaButton>
        </VaForm>

        <p class="mt-8 text-center text-xs text-secondary">
          HireFlow · İşe alım süreçlerinizin yeni merkezi
        </p>
      </div>
    </div>
  </div>
</template>
EOF

corepack yarn build:ci