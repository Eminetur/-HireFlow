<template>
  <VaModal
    max-width="530px"
    :mobile-fullscreen="false"
    hide-default-actions
    model-value
    close-button
    @update:modelValue="emits('cancel')"
  >
    <h1 class="va-h5 mb-4">{{ t('resetPasswordPage.title') }}</h1>
    <VaForm ref="form" class="space-y-6" @submit.prevent="submit">
      <div class="grid grid-cols-1 gap-6 md:grid-cols-2">
        <VaInput
          v-model="oldPassowrd"
          :rules="oldPasswordRules"
          :label="t('resetPasswordPage.oldPassword')"
          :placeholder="t('resetPasswordPage.oldPassword')"
          required-mark
          type="password"
        />
        <div class="hidden md:block" />
        <VaInput
          v-model="newPassword"
          :rules="newPasswordRules"
          :label="t('resetPasswordPage.newPassword')"
          :placeholder="t('resetPasswordPage.newPassword')"
          required-mark
          type="password"
        />
        <VaInput
          v-model="repeatNewPassword"
          :rules="repeatNewPasswordRules"
          :label="t('resetPasswordPage.repeatPassword')"
          :placeholder="t('resetPasswordPage.repeatPassword')"
          required-mark
          type="password"
        />
      </div>

      <div class="flex flex-col space-y-2">
        <div class="flex items-center space-x-2">
          <VaIcon :name="newPassword?.length! >= 8 ? 'mso-check' : 'mso-close'" color="secondary" size="20px" />
          <p>{{ t('resetPasswordPage.minLength') }}</p>
        </div>
        <div class="flex items-center space-x-2">
          <VaIcon :name="new Set(newPassword).size >= 6 ? 'mso-check' : 'mso-close'" color="secondary" size="20px" />
          <p>{{ t('resetPasswordPage.unique') }}</p>
        </div>
      </div>

      <div class="flex flex-col-reverse space-y-2 md:flex-row md:justify-end md:space-x-4 md:space-y-0">
        <VaButton :style="buttonStyles" preset="secondary" color="secondary" @click="emits('cancel')">
          {{ t('resetPasswordPage.cancel') }}
        </VaButton>
        <VaButton :style="buttonStyles" class="mb-4 md:mb-0" type="submit">
          {{ t('resetPasswordPage.submit') }}
        </VaButton>
      </div>
    </VaForm>
  </VaModal>
</template>

<script lang="ts" setup>
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useForm, useToast } from 'vuestic-ui'
import { buttonStyles } from '../styles'

const { t } = useI18n()
const oldPassowrd = ref<string>()
const newPassword = ref<string>()
const repeatNewPassword = ref<string>()

const { validate } = useForm('form')
const { init } = useToast()
const emits = defineEmits(['cancel'])

const submit = () => {
  if (validate()) {
    init({ message: t('resetPasswordPage.success'), color: 'success' })
    emits('cancel')
  }
}

const oldPasswordRules = [(v: string) => !!v || t('resetPasswordPage.oldRequired')]

const newPasswordRules = [
  (v: string) => !!v || t('resetPasswordPage.newRequired'),
  (v: string) => v?.length >= 8 || t('resetPasswordPage.minLength'),
  (v: string) => new Set(v).size >= 6 || t('resetPasswordPage.unique'),
  (v: string) => v !== oldPassowrd.value || t('resetPasswordPage.samePassword'),
]

const repeatNewPasswordRules = [
  (v: string) => !!v || t('resetPasswordPage.repeatRequired'),
  (v: string) => v === newPassword.value || t('resetPasswordPage.mismatch'),
]
</script>

<style lang="scss">
.va-modal__inner {
  min-width: 326px;
}
</style>
