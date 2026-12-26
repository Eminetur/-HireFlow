<template>
  <div class="space-y-6">
    <div>
      <h1 class="page-title">HireFlow Hakkında</h1>
      <p class="text-secondary">Modern işe alım ve aday takip platformu.</p>
    </div>

    <div class="rounded-xl bg-backgroundSecondary p-6">
      <div class="mb-5 flex h-14 w-14 items-center justify-center rounded-xl bg-primary text-2xl font-bold text-white">
        H
      </div>
      <h2 class="text-2xl font-bold">HireFlow</h2>
      <p class="mt-1 text-sm text-secondary">Smart Recruitment & Applicant Tracking System</p>

      <p class="mt-6 leading-7 text-secondary">
        HireFlow, şirketlerin işe alım süreçlerini tek bir platform üzerinden yönetmesini sağlayan akıllı aday takip
        sistemidir. İş ilanlarından aday değerlendirmelerine, mülakat planlamasından işe alım raporlarına kadar tüm
        süreci kolaylaştırmak için tasarlanmıştır.
      </p>
    </div>

    <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="item in [
          { icon: 'work', title: 'İş İlanları', text: 'Pozisyonları ve açık iş ilanlarını yönetin.' },
          { icon: 'groups', title: 'Aday Yönetimi', text: 'Aday profillerini ve başvuruları takip edin.' },
          { icon: 'event', title: 'Mülakat Planlama', text: 'Mülakatları ve görüşme takvimini düzenleyin.' },
          { icon: 'analytics', title: 'Raporlama', text: 'İşe alım performansını analiz edin.' },
          { icon: 'fact_check', title: 'Değerlendirme', text: 'Adayları ölçütlere göre değerlendirin.' },
          { icon: 'security', title: 'Erişim Yönetimi', text: 'Ekip ve yetki süreçlerini yönetin.' },
        ]"
        :key="item.title"
        class="rounded-xl bg-backgroundSecondary p-5"
      >
        <VaIcon :name="`mso-${item.icon}`" size="28px" color="primary" />
        <h3 class="mt-3 font-semibold">{{ item.title }}</h3>
        <p class="mt-2 text-sm text-secondary">{{ item.text }}</p>
      </div>
    </div>

    <p class="text-sm text-secondary">HireFlow · Portfolio Project · Version 1.0.0</p>
  </div>
</template>
