<template>
  <VaModal
    :mobile-fullscreen="false"
    size="small"
    hide-default-actions
    max-width="380px"
    model-value
    close-button
    @update:modelValue="emits('cancel')"
  >
    <h1 class="va-h5 mb-4">{{ t('preferences.name') }}</h1>
    <VaForm ref="form" @submit.prevent="submit">
      <VaInput
        v-model="Name"
        class="mb-4"
        :label="t('preferences.name')"
        :placeholder="t('preferences.namePlaceholder')"
      />
      <div class="flex flex-col-reverse md:flex-row md:items-center md:justify-end md:space-x-4">
        <VaButton :style="buttonStyles" preset="secondary" color="secondary" @click="emits('cancel')">
          {{ t('preferences.cancel') }}
        </VaButton>
        <VaButton :style="buttonStyles" class="mb-4 md:mb-0" type="submit" @click="submit">
          {{ t('preferences.save') }}
        </VaButton>
      </div>
    </VaForm>
  </VaModal>
</template>

<script lang="ts" setup>
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '../../../stores/user-store'
import { buttonStyles } from '../styles'
import { useToast } from 'vuestic-ui'

const store = useUserStore()
const { t } = useI18n()
const { init } = useToast()
const emits = defineEmits(['cancel'])

const Name = ref<string>(store.userName)

const submit = () => {
  const normalizedName = Name.value.trim()

  if (!normalizedName || normalizedName === store.userName) {
    return emits('cancel')
  }

  store.changeUserName(normalizedName)
  init({ message: t('preferences.nameUpdated'), color: 'success' })
  emits('cancel')
}
</script>

<style lang="scss">
// TODO temporary before https://github.com/epicmaxco/vuestic-ui/issues/4020 fix
.va-modal__inner {
  min-width: 326px;
}
</style>
