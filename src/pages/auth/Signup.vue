<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useToast } from 'vuestic-ui'
import { register } from '../../services/auth'

const { t } = useI18n()
const router = useRouter()
const { init } = useToast()
const loading = ref(false)

const form = reactive({
  company_name: '',
  full_name: '',
  email: '',
  password: '',
  confirmPassword: '',
})

const submit = async () => {
  if (loading.value) return

  if (!form.company_name.trim() || !form.full_name.trim() || !form.email.trim() || !form.password) {
    init({ message: t('signupPage.completeFields'), color: 'danger' })
    return
  }

  if (form.password.length < 8) {
    init({
      message: t('signupPage.passwordLength', { count: form.password.length }),
      color: 'danger',
    })
    return
  }

  if (form.password !== form.confirmPassword) {
    init({ message: t('signupPage.passwordMismatch'), color: 'danger' })
    return
  }

  loading.value = true
  try {
    await register({
      company_name: form.company_name.trim(),
      full_name: form.full_name.trim(),
      email: form.email.trim(),
      password: form.password,
    })
    init({ message: t('signupPage.success'), color: 'success' })
    await router.push({ name: 'dashboard' })
  } catch (error) {
    init({
      message: error instanceof Error ? error.message : t('signupPage.error'),
      color: 'danger',
    })
  } finally {
    loading.value = false
  }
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
        <h1 class="mt-5 text-3xl font-bold">{{ t('signupPage.title') }}</h1>
        <p class="mt-2 text-sm text-secondary">{{ t('signupPage.description') }}</p>
      </div>

      <form class="space-y-4" @submit.prevent="submit">
        <div>
          <label class="mb-1 block text-sm font-medium">{{ t('signupPage.company') }}</label>
          <input
            v-model="form.company_name"
            type="text"
            required
            class="w-full rounded-lg border border-backgroundBorder bg-backgroundPrimary px-4 py-3"
            :placeholder="t('signupPage.companyPlaceholder')"
          />
        </div>
        <div>
          <label class="mb-1 block text-sm font-medium">{{ t('signupPage.fullName') }}</label>
          <input
            v-model="form.full_name"
            type="text"
            required
            class="w-full rounded-lg border border-backgroundBorder bg-backgroundPrimary px-4 py-3"
            :placeholder="t('signupPage.namePlaceholder')"
          />
        </div>
        <div>
          <label class="mb-1 block text-sm font-medium">{{ t('signupPage.email') }}</label>
          <input
            v-model="form.email"
            type="email"
            required
            class="w-full rounded-lg border border-backgroundBorder bg-backgroundPrimary px-4 py-3"
            placeholder="you@company.com"
          />
        </div>
        <div>
          <label class="mb-1 block text-sm font-medium">{{ t('signupPage.password') }}</label>
          <input
            v-model="form.password"
            type="password"
            required
            minlength="8"
            autocomplete="new-password"
            class="w-full rounded-lg border border-backgroundBorder bg-backgroundPrimary px-4 py-3"
            :placeholder="t('signupPage.passwordPlaceholder')"
          />
          <p class="mt-1 text-xs text-secondary">
            {{ t('signupPage.passwordCount', { count: form.password.length }) }}
          </p>
        </div>
        <div>
          <label class="mb-1 block text-sm font-medium">{{ t('signupPage.confirmPassword') }}</label>
          <input
            v-model="form.confirmPassword"
            type="password"
            required
            autocomplete="new-password"
            class="w-full rounded-lg border border-backgroundBorder bg-backgroundPrimary px-4 py-3"
            :placeholder="t('signupPage.confirmPlaceholder')"
          />
        </div>
        <VaButton type="submit" block size="large" :loading="loading" :disabled="loading">
          {{ t('signupPage.submit') }}
        </VaButton>
      </form>

      <p class="mt-6 text-center text-sm text-secondary">
        {{ t('signupPage.hasAccount') }}
        <RouterLink :to="{ name: 'login' }" class="font-semibold text-primary hover:underline">
          {{ t('signupPage.signIn') }}
        </RouterLink>
      </p>
    </div>
  </div>
</template>
