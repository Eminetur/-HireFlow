<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useForm, useToast } from 'vuestic-ui'
import { validators } from '../../services/utils'
import { login } from '../../services/auth'

const { t } = useI18n()
const router = useRouter()
const { validate } = useForm('form')
const { init } = useToast()

const loading = ref(false)
const formData = reactive({
  email: '',
  password: '',
  keepLoggedIn: true,
})

const submit = async () => {
  if (!validate() || loading.value) return
  loading.value = true

  try {
    await login(formData.email.trim(), formData.password)
    init({ message: t('loginPage.welcomeToast'), color: 'success' })
    await router.push({ name: 'dashboard' })
  } catch (error) {
    init({
      message: error instanceof Error ? error.message : t('loginPage.loginError'),
      color: 'danger',
    })
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="mx-auto flex min-h-[75vh] w-full max-w-5xl items-center justify-center">
    <div class="grid w-full overflow-hidden rounded-2xl bg-backgroundSecondary shadow-lg md:grid-cols-2">
      <div class="hidden flex-col justify-between bg-primary p-10 text-white md:flex">
        <div>
          <div class="flex items-center gap-3">
            <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-white/20 text-2xl font-bold">H</div>
            <span class="text-2xl font-bold">HireFlow</span>
          </div>
          <div class="mt-20">
            <h1 class="text-4xl font-bold leading-tight">{{ t('loginPage.heroTitle') }}</h1>
            <p class="mt-6 max-w-sm leading-7 text-white/80">{{ t('loginPage.heroDescription') }}</p>
          </div>
        </div>
        <div class="text-sm text-white/70">
          {{ t('loginPage.tagline') }}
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
          <p class="text-sm font-semibold uppercase tracking-wider text-primary">{{ t('loginPage.welcome') }}</p>
          <h2 class="mt-2 text-3xl font-bold">{{ t('loginPage.title') }}</h2>
          <p class="mt-3 text-sm leading-6 text-secondary">{{ t('loginPage.description') }}</p>
        </div>

        <VaForm ref="form" class="space-y-5" @submit.prevent="submit">
          <VaInput
            v-model="formData.email"
            :rules="[validators.required, validators.email]"
            :label="t('loginPage.email')"
            placeholder="you@company.com"
            type="email"
            class="w-full"
          >
            <template #prependInner><VaIcon name="mso-mail" color="secondary" /></template>
          </VaInput>

          <VaValue v-slot="isPasswordVisible" :default-value="false">
            <VaInput
              v-model="formData.password"
              :rules="[validators.required]"
              :type="isPasswordVisible.value ? 'text' : 'password'"
              :label="t('loginPage.password')"
              :placeholder="t('loginPage.passwordPlaceholder')"
              class="w-full"
            >
              <template #prependInner><VaIcon name="mso-lock" color="secondary" /></template>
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
            <VaCheckbox v-model="formData.keepLoggedIn" :label="t('loginPage.remember')" />
            <RouterLink :to="{ name: 'recover-password' }" class="text-sm font-semibold text-primary hover:underline">
              {{ t('loginPage.forgot') }}
            </RouterLink>
          </div>

          <VaButton type="submit" class="w-full" size="large" :loading="loading" :disabled="loading">
            {{ t('loginPage.submit') }}
            <VaIcon name="mso-arrow-forward" class="ml-2" />
          </VaButton>
        </VaForm>

        <p class="mt-6 text-center text-sm text-secondary">
          {{ t('loginPage.noAccount') }}
          <RouterLink :to="{ name: 'signup' }" class="font-semibold text-primary hover:underline">
            {{ t('loginPage.createAccount') }}
          </RouterLink>
        </p>
        <p class="mt-5 text-center text-xs text-secondary">HireFlow · Smart Recruitment Platform</p>
      </div>
    </div>
  </div>
</template>
