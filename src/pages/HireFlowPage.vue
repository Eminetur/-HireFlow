<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const title = computed(() => String(route.meta.title || 'HireFlow'))

const descriptions: Record<string, string> = {
  jobs: 'Açık pozisyonları oluşturun, düzenleyin ve işe alım süreçlerini takip edin.',
  candidates: 'Aday havuzunu yönetin ve aday profillerini inceleyin.',
  applications: 'Tüm başvuruları işe alım aşamalarına göre takip edin.',
  interviews: 'Mülakatları planlayın ve yaklaşan görüşmeleri görüntüleyin.',
  evaluations: 'Aday değerlendirmelerini ve görüşme notlarını yönetin.',
  departments: 'Şirket departmanlarını ve departman sorumlularını yönetin.',
  reports: 'İşe alım performansını ve süreç metriklerini analiz edin.',
  team: 'Ekip üyelerini, rollerini ve erişim yetkilerini yönetin.',
}

const description = computed(() => descriptions[String(route.name)] || 'Bu modül üzerinde çalışmalar devam ediyor.')
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-4">
      <div>
        <p class="text-sm text-gray-500">HireFlow / Yönetim</p>
        <h1 class="mt-1 text-2xl font-bold text-gray-900">{{ title }}</h1>
        <p class="mt-2 text-sm text-gray-500">{{ description }}</p>
      </div>
      <VaButton color="primary" disabled>
        <VaIcon name="add" class="mr-1" />
        Yeni kayıt
      </VaButton>
    </div>

    <div class="rounded-xl border border-gray-200 bg-white p-8 shadow-sm">
      <div class="mx-auto max-w-lg py-10 text-center">
        <div class="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-primary/10">
          <VaIcon name="construction" color="primary" size="2rem" />
        </div>
        <h2 class="text-lg font-semibold text-gray-900">{{ title }} modülü hazırlanıyor</h2>
        <p class="mt-2 text-sm leading-6 text-gray-500">
          Bu alanın tablo, filtreleme ve detay ekranları bir sonraki geliştirme aşamasında eklenecek.
        </p>
      </div>
    </div>
  </div>
</template>
